"""Stack samples of the s10 worker: a py-spy dump a minute (locals every 10th), with CPU seconds and RSS, until it
exits or `minutes` have passed."""
import subprocess, sys, time, os, datetime
pid, minutes = int(sys.argv[1]), float(sys.argv[2])
out = "/tmp/s10/dumps"
tck = os.sysconf("SC_CLK_TCK")
t_end = time.time() + minutes * 60
i = 0
with open(f"{out}/cpu.tsv", "a") as fh:
    while time.time() < t_end:
        try:
            st = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
            cpu = (int(st[11]) + int(st[12])) / tck
            rss = int(open(f"/proc/{pid}/statm").read().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 1e9
        except FileNotFoundError:
            fh.write(f"{datetime.datetime.utcnow():%H:%M:%S}\tgone\n"); break
        now = datetime.datetime.utcnow()
        args = ["sudo", "/tmp/pyspy/bin/py-spy", "dump", "--pid", str(pid)]
        if i % 10 == 0:
            args.append("--locals")
        r = subprocess.run(args, capture_output=True, text=True)
        name = f"{out}/dump_{i:03d}_{now:%H%M%S}{'_locals' if i % 10 == 0 else ''}.txt"
        with open(name, "w") as f:
            f.write(f"# {now:%Y-%m-%dT%H:%M:%SZ} cpu_s={cpu:.1f} rss_gb={rss:.2f}\n")
            f.write(r.stdout + r.stderr)
        fh.write(f"{now:%H:%M:%S}\t{cpu:.1f}\t{rss:.2f}\t{name}\n"); fh.flush()
        i += 1
        time.sleep(max(0.0, 60 - (datetime.datetime.utcnow() - now).total_seconds()))
