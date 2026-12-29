#!/usr/bin/env python3
"""Read-only progress of twin6 plans on ORC. Per plan: runs with rows, the last saved simulated day of each
unfinished run (from the "stopped at day N and saved" lines of every kept and current ids.log), days gained in each
run's last wave, allocated CPU-hours from sacct, and two expected finishes. Reads files, squeue and sacct; writes only
the JSON named by --json. Usage: progress.py --json out.json plan [plan ...]"""
import ast, glob, json, math, os, re, statistics as st, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "vcl_hpc" / "twin6"
NOW = time.time()
STOP = re.compile(r"^\s*\S+\s+(\S+): stopped at day (\d+(?:\.\d+)?) and saved")
STAMP = re.compile(r"^\d{8}T\d{6}Z$")


def tstamp(s):
    return datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp()


def iso(t):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t))


def horizon(rid):
    m = re.search(r"_d(\d+)(?![\w-])", rid) or re.search(r"_d(\d+)_", rid)
    return int(m.group(1)) if m else 1826


def queue():
    out = subprocess.run(["squeue", "--me", "-h", "-r", "-o", "%j|%K|%T|%S"], capture_output=True, text=True).stdout
    q = {}
    for ln in out.splitlines():
        j, k, s, start = ln.split("|")
        if j.startswith("twin6-") and k.isdigit():
            q[(j[6:], int(k))] = (s, start)
    return q


def sacct(name):
    out = subprocess.run(["sacct", "-X", "-n", "-P", "-S", "2026-10-01", "-E", "now", f"--name=twin6-{name}",
                          "--format=JobID,State,CPUTimeRAW,Start,End,AllocCPUS"], capture_output=True, text=True,
                         env=dict(os.environ, TZ="UTC")).stdout
    cpu, n, first, last_end, states = 0.0, 0, None, None, {}
    for ln in out.splitlines():
        f = ln.split("|")
        if len(f) < 6:
            continue
        n += 1
        cpu += float(f[2] or 0) / 3600.0
        s = f[1].split()[0]
        states[s] = states.get(s, 0) + 1
        if f[3] not in ("", "Unknown", "None"):
            first = min(first or f[3], f[3])
        if f[4] not in ("", "Unknown", "None") and s != "RUNNING":
            last_end = max(last_end or f[4], f[4])
    return dict(cpu_h=cpu, tasks=n, first_start=first, last_end=last_end, states=states)


RID = re.compile(r"^r6c_([a-z]+)_([a-z]+)_(.+)_([a-z]+)_s(\d+)(.*)$")


def err_keys(text):
    """Count errors-file entries by (lab, plan, policy, stock, seed, days, threshold) from each entry's cfg."""
    c = {}
    for ln in text.splitlines():
        try:
            e = json.loads(ln)
            cfg = e["cfg"] if isinstance(e["cfg"], dict) else ast.literal_eval(e["cfg"])
        except Exception:
            continue
        thr = None
        for kk, v in (cfg.get("opts") or {}).items():
            if "saas" in kk and isinstance(v, (int, float)) and not isinstance(v, bool):
                thr = float(v)
        key = (cfg.get("lab"), cfg.get("plan"), cfg.get("policy"), cfg.get("stock"), int(cfg.get("seed", -1)), int(cfg.get("days") or 0), thr)
        c[key] = c.get(key, 0) + 1
    return c


def n_err_for(rid, H, ec):
    m = RID.match(rid)
    if not m:
        return 0
    lab, plan, pol, stock, seed, suf = m.groups()
    t = re.search(r"saas_max_h-([0-9.]+)", suf)
    thr = float(t.group(1)) if t else None
    return sum(v for (l, pl, po, sk, sd, dd, th), v in ec.items()
               if (l, pl, po, sk, sd) == (lab, plan, pol, stock, int(seed)) and (dd in (0, H)) and (th == thr or thr is None and th is None))


def waves_needed(day, H, g, p):
    """Waves until day >= H with gain g at day (p = 0: constant; p > 0: gain falls as day**-p)."""
    n, d0 = 0, day
    while day < H and n < 400:
        day += g * (day / d0) ** (-p) if p else g
        n += 1
    return n if day >= H else None


def plan_progress(name, q):
    d = ROOT / name
    pj = json.load(open(sorted(glob.glob(str(d / "*.json")))[0]))
    hours = float(pj.get("hours") or 0)
    res = dict(plan=name, hours=hours, cpu_h_planned=pj.get("cpu_h"), jobs=[], runs=0, rows=0, unfinished=[])
    tsm = None
    for j in pj["jobs"]:
        k = int(j["job"])
        wt = d / "jobs" / f"job-{k}" / "vertical-lab"
        if tsm is None:
            sys.path.insert(0, str(wt / "ci"))
            import twin_slices as tsm
        done = tsm.done_ids(wt / "out" / "twin6" / "runs")
        kl = d / "keep" / "logs" / f"job-{k}"
        stamps = sorted(p.name for p in kl.glob("*") if STAMP.match(p.name)) if kl.exists() else []
        logs = [kl / s / "ids.log" for s in stamps]
        cur = wt / "out" / "twin6" / "slices" / name / f"job-{k}" / "ids.log"
        if cur.exists():
            logs.append(cur)
        saves = {}
        for f in logs:
            if not f.exists():
                continue
            for ln in f.read_text(errors="replace").splitlines():
                m = STOP.match(ln)
                if m:
                    L = saves.setdefault(m.group(1), [])
                    if not L or float(m.group(2)) > L[-1]:
                        L.append(float(m.group(2)))
        ts_ = [tstamp(s) for s in stamps]
        period = st.median([b - a for a, b in zip(ts_[-6:], ts_[-5:])]) if len(ts_) >= 2 else None
        errs = ""
        for f in glob.glob(str(wt / "out" / "twin6" / "runs" / f"*.slice-{name}-{k}.errors.jsonl")):
            errs += Path(f).read_text(errors="replace")
        ec = err_keys(errs)
        qs = q.get((name, k))
        jrec = dict(job=k, runs=len(j["runs"]), rows=sum(r in done for r in j["runs"]), queued=qs[0] if qs else None,
                    wave_period_h=period / 3600 if period else None, last_wave=stamps[-1] if stamps else None)
        res["jobs"].append(jrec)
        for r in j["runs"]:
            res["runs"] += 1
            if r in done:
                res["rows"] += 1
                continue
            H = horizon(r)
            ck = wt / "out" / "twin6" / "checkpoints" / f"{r}.ckpt.xz"
            L = saves.get(r, [])
            n_err = n_err_for(r, H, ec)
            u = dict(job=k, run=r, H=H, day=L[-1] if L else 0.0, saves=L[-6:], n_err=n_err,
                     ckpt_saved=iso(ck.stat().st_mtime) if ck.exists() else None,
                     ckpt_age_h=(NOW - ck.stat().st_mtime) / 3600 if ck.exists() else None)
            g = [b - a for a, b in zip(L[:-1], L[1:])]
            u["gain_last"] = g[-1] if g else None
            u["gains"] = g[-6:]
            # state
            if ck.exists() and period and u["ckpt_age_h"] > 2 * period / 3600 + 2:
                u["state"] = "no save for %.0f h" % u["ckpt_age_h"]
            elif not ck.exists() and n_err:
                u["state"] = "raises from day 0"
            elif not ck.exists() and not L:
                u["state"] = "not started"
            else:
                u["state"] = "advancing"
            if n_err and ck.exists() and u["state"] != "advancing":
                u["state"] += ", raises from its checkpoint"
            if u["state"] == "advancing" and g:
                # first wave: the current one if the job runs now and this run has not saved in it yet
                running = qs and qs[0] == "RUNNING"
                ck_t = ck.stat().st_mtime if ck.exists() else 0
                wave_start = ts_[-1] if ts_ else NOW
                first_end = wave_start + hours * 3600 if (running and ck_t < wave_start) else max(NOW, wave_start + (period or 86400)) + hours * 3600
                per = period or 86400
                gl = g[-1]
                n1 = waves_needed(u["day"], H, gl, 0)
                u["finish_last_pace"] = first_end + (n1 - 1) * per if n1 else None
                # trend: gain ~ day**-p fitted over the last waves (at least 3 gains)
                pts = [((a + b) / 2, b - a) for a, b in zip(L[:-1], L[1:])][-5:]
                p = 0.0
                if len(pts) >= 3 and all(x[1] > 0 for x in pts):
                    xs = [math.log(x[0]) for x in pts]; ys = [math.log(x[1]) for x in pts]
                    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
                    sxx = sum((x - mx) ** 2 for x in xs)
                    if sxx > 0:
                        p = max(0.0, -sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx)
                u["p"] = p if len(pts) >= 3 else None
                u["waves_last_pace"] = n1
                u["_first_end"], u["_per"] = first_end, per
            res["unfinished"].append(u)
    # trend: each run's last gain, falling as day**-p with p the median over this plan's runs (at least 3 gains each)
    ps = [u["p"] for u in res["unfinished"] if u.get("p") is not None]
    res["p_median"] = P = st.median(ps) if ps else 0.0
    for u in res["unfinished"]:
        if "_first_end" in u:
            n2 = waves_needed(u["day"], u["H"], u["gain_last"], P)
            u["waves_trend"] = n2
            u["finish_trend"] = u["_first_end"] + (n2 - 1) * u["_per"] if n2 else None
            del u["_first_end"], u["_per"]
    res["sacct"] = sacct(name)
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    out = None
    if a[:1] == ["--json"]:
        out, a = a[1], a[2:]
    q = queue()
    R = [plan_progress(n, q) for n in a]
    for r in R:
        U = r["unfinished"]
        days = sorted(u["day"] for u in U)
        adv = [u for u in U if u["state"] == "advancing"]
        print(f"== {r['plan']}: {r['rows']}/{r['runs']} rows; cpu_h {r['sacct']['cpu_h']:.0f} (planned {r['cpu_h_planned']}); "
              f"tasks {r['sacct']['tasks']} {r['sacct']['states']}; first {r['sacct']['first_start']}; last end {r['sacct']['last_end']}")
        if days:
            print(f"   unfinished days min/med/max {days[0]:.0f}/{st.median(days):.0f}/{days[-1]:.0f}; horizons {sorted(set(u['H'] for u in U))}")
            gl = [u["gain_last"] for u in adv if u["gain_last"]]
            if gl:
                print(f"   last-wave gain (advancing runs) min/med/max {min(gl):.0f}/{st.median(gl):.0f}/{max(gl):.0f}")
            fl = [u.get("finish_last_pace") for u in adv]
            ft = [u.get("finish_trend") for u in adv]
            print(f"   p median {r['p_median']:.2f}; states {dict((x, sum(1 for u in U if u['state'] == x)) for x in set(u['state'] for u in U))}")
            print(f"   finish (last run) at last pace: {iso(max(fl)) if fl and all(fl) else fl}; trend: {iso(max(ft)) if ft and all(ft) else 'some never (<400 waves)' if ft else None}")
        for jr in r["jobs"]:
            print(f"   job {jr['job']}: {jr['rows']}/{jr['runs']} rows, queue {jr['queued']}, wave period {jr['wave_period_h'] and round(jr['wave_period_h'],1)} h, last wave {jr['last_wave']}")
        for u in U:
            print(f"     {u['run']} (job {u['job']}): day {u['day']:.0f}/{u['H']}, {u['state']}, gains {[round(x) for x in u['gains']]}, p {round(u.get('p') or 0, 2)}, "
                  f"err {u['n_err']}, ckpt {u['ckpt_saved']}, finish last/trend {iso(u['finish_last_pace']) if u.get('finish_last_pace') else '-'} / {iso(u['finish_trend']) if u.get('finish_trend') else '-'}")
    if out:
        Path(out).write_text(json.dumps(dict(now=iso(NOW), plans=R), indent=1) + "\n")
