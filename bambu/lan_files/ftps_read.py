# Read-only FTPS client for a Bambu Lab printer's storage (implicit TLS, port 990).
#
# Runs ON A LAB PI (the printers are on the lab LAN, not the tailnet), started by
# read.sh, which sends the script over SSH and the secrets on stdin, so nothing is
# written on the Pi and no secret reaches argv. It only ever sends LIST, MDTM and
# RETR: it cannot delete, upload, rename or make directories, and it sends the
# printer no MQTT commands.
#
#   list [root] [maxdepth]   recursive LIST, one line per entry
#   mdtm PATH...             modification times
#   get PATH [bytes_per_s]   RETR to stdout (rate-capped, default 3 MB/s)
#
# Output replaces the printer's address, access code and serial with placeholders.
import sys, ssl, ftplib, time, socket
ip = sys.stdin.readline().strip()
code = sys.stdin.readline().strip()
serial = sys.stdin.readline().strip()
args = sys.argv[2:]
mode = args[0]

def red(s):
    if serial: s = s.replace(serial, "<serial>")
    if ip: s = s.replace(ip, "<ip>")
    if code: s = s.replace(code, "<code>")
    return s

class Implicit(ftplib.FTP_TLS):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self._sock = None
    @property
    def sock(self): return self._sock
    @sock.setter
    def sock(self, v):
        if v is not None and not isinstance(v, ssl.SSLSocket):
            v = self.context.wrap_socket(v)
        self._sock = v
    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
f = Implicit(context=ctx, timeout=30)
f.connect(ip, 990)
f.login("bblp", code)
f.prot_p()

def ls(path):
    lines = []
    try:
        f.retrlines("LIST " + path, lines.append)
    except Exception as e:
        print(red(f"!! LIST {path}: {type(e).__name__}: {e}"), flush=True)
    return lines

if mode == "list":
    root = args[1] if len(args) > 1 else "/"
    maxdepth = int(args[2]) if len(args) > 2 else 6
    seen = set()
    def walk(path, depth):
        if path in seen or depth > maxdepth: return
        seen.add(path)
        for ln in ls(path):
            parts = ln.split(None, 8)
            if len(parts) < 9: print(red(f"?? {path}: {ln}")); continue
            name = parts[8]
            if name in (".", ".."): continue
            full = (path.rstrip("/") + "/" + name)
            print(red(f"{parts[0][0]} {parts[4]:>12} {parts[5]} {parts[6]} {parts[7]}  {full}"), flush=True)
            if parts[0].startswith("d"):
                walk(full, depth + 1)
    walk(root, 0)
elif mode == "mdtm":
    for p in args[1:]:
        try: print(red(p + "  " + f.sendcmd("MDTM " + p)))
        except Exception as e: print(red(f"{p}  !! {e}"))
elif mode == "get":
    path = args[1]
    rate = float(args[2]) if len(args) > 2 else 3e6  # bytes/s cap
    out = sys.stdout.buffer
    t0 = time.time(); n = [0]
    def cb(b):
        out.write(b); n[0] += len(b)
        ahead = n[0] / rate - (time.time() - t0)
        if ahead > 0: time.sleep(ahead)
    f.retrbinary("RETR " + path, cb, blocksize=65536)
    out.flush()
    print(f"got {n[0]} bytes in {time.time()-t0:.1f}s", file=sys.stderr)
try: f.quit()
except Exception: pass
