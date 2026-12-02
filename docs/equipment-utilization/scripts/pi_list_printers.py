# Runs on the CubXL Pi. Expects a first line "CREDS=<json>" prepended on stdin by the runner.
# Read-only: logs in over implicit FTPS (port 990) and LISTs a few directories. Prints listings only.
import ftplib, ssl, json, sys
creds = json.loads(CREDS)
class ImplicitFTP_TLS(ftplib.FTP_TLS):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw); self._sock = None
    @property
    def sock(self): return self._sock
    @sock.setter
    def sock(self, value):
        if value is not None and not isinstance(value, ssl.SSLSocket):
            value = self.context.wrap_socket(value)
        self._sock = value
    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size
out = {}
for name, c in creds.items():
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    res = {}
    try:
        f = ImplicitFTP_TLS(context=ctx, timeout=20)
        f.connect(c["ip"], 990); f.login("bblp", c["code"]); f.prot_p()
        def walk(path, depth):
            lines = []
            try:
                f.retrlines("LIST " + path, lines.append)
            except Exception as e:
                res[path] = {"error": type(e).__name__ + ": " + str(e)[:80]}; return
            res[path] = lines
            if depth < 2:
                for ln in lines:
                    if ln.startswith("d"):
                        sub = ln.split(None, 8)[-1]
                        if sub not in (".", ".."): walk(path.rstrip("/") + "/" + sub, depth + 1)
        walk("/", 0)
        f.quit()
    except Exception as e:
        res["error"] = type(e).__name__ + ": " + str(e)[:120]
    out[name] = res
print(json.dumps(out))
