"""Wait for the instrumented copy to save the training data of a refit of at least 4,000 rows, then stop it (SIGKILL,
by PID) before its first evaluation: two copies inside the 4,000-row fit at once would not fit in the runner's 16 GB.
Usage: watch_kill.py PID INSTR.jsonl MAX_MINUTES"""
import json, os, signal, sys, time
pid, path, mx = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
t_end = time.time() + 60 * mx
pos = 0
last_day = None
while time.time() < t_end:
    with open(path) as fh:
        fh.seek(pos)
        chunk = fh.read()
        pos = fh.tell()
    for line in chunk.splitlines():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("ev") == "propose" and e.get("key") == "flaime_al":
            last_day = (round(e["g"] / 24, 2), e["nodes"].get("flaime_al:print[0]"))
        if e.get("ev") == "fit_data_saved" and "print" in e["file"]:
            n = int(e["file"].rsplit("_n", 1)[1].split(".")[0])
            if n >= 4000:
                os.kill(pid, signal.SIGKILL)
                print(time.strftime("%H:%M:%S", time.gmtime()), "saved", e["file"], "-> killed", pid, flush=True)
                sys.exit(0)
    print(time.strftime("%H:%M:%S", time.gmtime()), "day, print rows:", last_day, flush=True)
    time.sleep(20)
print("timed out")
