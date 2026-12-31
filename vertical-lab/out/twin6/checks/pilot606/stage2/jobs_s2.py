"""PR 606 stage 2 on GitHub-hosted runners: the job list, its packs, each run's arguments, the ledger that carries the
campaign from one dispatch to the next, the summary, and the stop rules. **Not started**: stage 2 waits for Sterling's
approval (PR 606). Everything it runs is simulated.

    cd vertical-lab
    S2=out/twin6/checks/pilot606/stage2
    python $S2/jobs_s2.py packs   [--version full|cheaper] [--groups a,b] [--only NAME,...] [--ledger L.json]
                                  [--fresh NAME,...|failed]     # runs to restart from day 0 (after a fix)
    python $S2/jobs_s2.py table   [same]                    # markdown: runs, packs, CPU-h at stage 2's prices
    python $S2/jobs_s2.py names   [same]                    # JSON list of the runs selected (not done, by the ledger)
    python $S2/jobs_s2.py spec NAME                         # LAB POLICY SEED DAYS MEM_KB OPT=VALUE ...
    python $S2/jobs_s2.py status DIR                        # each run directory: done, stopped (day), none
    python $S2/jobs_s2.py collect DIR OUT.json              # one record per finished run (jobs606.collect)
    python $S2/jobs_s2.py checks DIR OUT.json               # the stop rules' inputs, per run directory
    python $S2/jobs_s2.py ledger OLD.json|- REC_DIR RUN_ID PLANNED.json OUT.json [--version ...]
    python $S2/jobs_s2.py summary LEDGER.json               # markdown: finished, stopped, failed, refused, missing, ...
    python $S2/jobs_s2.py verdict LEDGER.json [--tests ok|failed|none] [--ack NAME,...]   # the stop rules; exit 1
                                                            # if any holds for a run a person hasn't acknowledged
    python $S2/jobs_s2.py progress OLD.json|- NEW.json      # exit 0 if the dispatch moved any run on, else 1

**The runs.** Stage 2 as the plan has it (plan/totals606.stages): year 1 (365 days) of every method in both labs. The
full version (``full``) runs the twin's 12 methods (all but the authors' pKGFN); the cheaper (``cheaper``) the 7 core
ones (both random searches, ``tiered``, ``expert``, ``gpbo7``, ``saasbo7``, ``bofn7``). Seeds: 0-15 of every method in
both labs (stage 2), 16-31 of every method in the conventional lab (2b), 16-31 of the four methods in the main
comparisons in the automated lab (2c: ``gpbo7``, ``bofn7``, ``expert``, ``random_filtered``). A run is ``pilot606.py
LAB POLICY SEED 365 DIR`` with the planners' new noise handling and part 2's rule (the defaults), named
``LAB_POLICY_sSEED``, so a seed's runs share their start, targets and keyed draws across methods (the pairing).

**Groups.** ``wave1``: seeds 0 and 1 of every method in both labs, the first wave, a cheap check for faults before the
rest (README.md, *The first wave*); ``stage2``: seeds 2-15; ``stage2b``; ``stage2c``; ``selftest`` (only when named):
two 20-day runs to try the machinery. Empty groups: all but ``selftest``.

**Options every run gets.** ``fast`` from the dispatch (``S2_FAST``, 1 by default: fast606's cut, which engages only
for fully Bayesian models since fault 5); ``models=30`` (the planners' fitted models every 30 simulated days and at
the end, ``NAME.models.dDDD.pt.xz``); ``keep=120,240,365`` for seeds 0 and 1 (resumable states at days 120 and 240
and the finished one, for checks on saved states), none for the rest; ``save_every=1`` (pilot606.py's default). The
pin comes from the environment (``TWIN_PIN``, ``off`` by default); run_pack_s2.sh records it with each run and won't
carry a run on under another.

**Packs.** Two runs a job, one per physical core of a hosted runner (4 vCPUs on 2 cores, 16 GB), as in stage 0: the
runs with the most CPU left first, two of the same lab and method together where they can be, so a pack's runs end
near together. At most 256 packs a dispatch (GitHub's limit on a matrix); the rest wait for the next dispatch.

**The ledger** (``stage2-ledger``, carried from dispatch to dispatch): each run's state (``done``, ``stopped`` at a day,
``failed``, ``refused``, ``missing``: planned but no record came back, as when GitHub loses a runner, or ``none``: not
yet planned), the dispatch whose artifact ``stage2-NAME`` holds its newest directory (``where``), its CPU so far, and
its history. A dispatch plans every selected run that is not done, failed or refused; ``missing`` runs carry on from
their last good artifact.
"""
import json
import lzma
import pickle
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
sys.path.insert(0, str(PILOT))                       # jobs606 (status, collect)
sys.path.insert(1, str(PILOT.parents[3]))            # vertical-lab, for twin (checks: a finished run's row)
import jobs606 as J6                                 # noqa: E402

LABS = ("vertical", "conventional")
TWIN12 = ("random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei",
          "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
CORE7 = ("random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "saasbo7", "bofn7")
MAIN4 = ("gpbo7", "bofn7", "expert", "random_filtered")
MODEL_BASED = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
# the arms with no old start: every design they test is their own, inside the mineral-burden cap since fault 2. The
# others first make the old planner's start (``OLD_START``; ``tiered`` and ``pkgfn3_ga`` its eight designs), which is
# not capped and is the same for all of them within a seed: in stage 0 every such arm of a lab and seed tested the same
# over-cap designs (e.g. conventional seed 1: designs 49, 54, 60 and 66), and the planners' own score gives them 0
NO_OLD_START = ("random_uniform", "random_filtered", "expert")
RESTARTS_MAX = 100                                   # stage 0's automated gpbo7 needed up to 30 memory restarts a year
DAYS = 365
MAP_KB, FB_KB = 3500000, 8000000                     # jobs606.MEM_KB: a run's address-space cap
BIG_KB = ("gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
SLOTS = 2
MAX_PACKS = 256
MODELS_EVERY = 30
GROUPS = ("wave1", "stage2", "stage2b", "stage2c", "selftest")
DEFAULT = GROUPS[:-1]
FAST = __import__("os").environ.get("S2_FAST", "1") != "0"

# stage 2's prices (plan/costs_s0.json, written by plan/reprice_s0.py): a run's year-1 CPU-h, mean and high end
_COSTS = json.loads((PILOT / "plan" / "costs_s0.json").read_text())["year1"]
PRICE = {tuple(k.split("|")): (v["h"], v["run_hi"]) for k, v in _COSTS.items()}
# the share of a year's CPU spent by each day, from the full-year check (stage0/results/runs/vertical_*_s0, the code
# stage 2 runs): the slow automated planners' curve, to project a stopped run's year (stop rule 7)
CURVE = {
    "gpbo7_cal": {30: 0.0064, 60: 0.0129, 90: 0.0194, 120: 0.0259, 150: 0.0382, 180: 0.0635, 210: 0.0899,
                  240: 0.1502, 270: 0.2451, 300: 0.3741, 330: 0.6179, 365: 1.0},
    "bofn7": {30: 0.0013, 60: 0.0027, 90: 0.004, 120: 0.0054, 150: 0.0081, 180: 0.0139, 210: 0.0214, 240: 0.0583,
              270: 0.0858, 300: 0.2035, 330: 0.4838, 365: 1.0},
}
DECIDE_BY = {"vertical": 200, "conventional": 365}  # stop rule 2: a model-based planner's first aluminum decision
CURVE_OF = {"gpbo7_cal": "gpbo7_cal", "saasbo7": "gpbo7_cal", "bofn7": "bofn7", "bofn7_noreuse": "bofn7",
            "pkgfn3_ga": "bofn7"}


def arms(version):
    if version not in ("full", "cheaper"):
        raise SystemExit(f"unknown version {version}: full or cheaper")
    return TWIN12 if version == "full" else CORE7


def _job(group, lab, pol, seed, days=DAYS, extra=None):
    name = f"{lab}_{pol}_s{seed}" + (f"_d{days}" if days != DAYS else "")
    opts = {"name": name, "fast": "1" if FAST else "0", "models": str(MODELS_EVERY if days >= 60 else 10)}
    if seed <= 1 and days == DAYS:
        opts["keep"] = "120,240,365"
    opts.update(extra or {})
    h, hi = PRICE.get((lab, pol), (0.05, 0.1)) if days == DAYS else (0.02, 0.05)
    return dict(name=name, group=group, lab=lab, policy=pol, seed=int(seed), days=int(days), opts=opts,
                mem_kb=FB_KB if pol in BIG_KB else MAP_KB, cpu_h=h, cpu_h_hi=hi)


def all_jobs(version="full"):
    A = arms(version)
    out = []
    for lab in LABS:
        for pol in A:
            for s in (0, 1):
                out.append(_job("wave1", lab, pol, s))
    for lab in LABS:
        for pol in A:
            for s in range(2, 16):
                out.append(_job("stage2", lab, pol, s))
    for pol in A:
        for s in range(16, 32):
            out.append(_job("stage2b", "conventional", pol, s))
    for pol in MAIN4:
        for s in range(16, 32):
            out.append(_job("stage2c", "vertical", pol, s))
    for lab, pol in (("conventional", "gpbo7"), ("vertical", "random_filtered")):
        out.append(_job("selftest", lab, pol, 0, days=20))
    return out


def by_name(name, version="full"):
    for v in (version, "full"):
        for j in all_jobs(v):
            if j["name"] == name:
                return j
    raise SystemExit(f"no stage-2 run {name}")


def _load_ledger(path):
    if not path or path == "-" or not Path(path).exists():
        return None
    return json.loads(Path(path).read_text())


# states a dispatch plans: not done, and not held for a person (failed, refused for a pin, missing three times)
PLANNABLE = ("none", "stopped", "missing", "restore-error")


def plannable(j, L, fresh=()):
    if L is None or j["name"] in fresh:
        return True
    r = L["runs"].get(j["name"])
    if r is None:
        return True
    if r["state"] == "missing" and r.get("missing", 0) >= 3:
        return False
    if r.get("lost"):                                # every save it had is gone: day 0 only by a person's fresh=
        return False
    return r["state"] in PLANNABLE


def remaining(j, L):
    r = (L or {}).get("runs", {}).get(j["name"]) or {}
    return max(j["cpu_h"] - (r.get("cpu_h") or 0.0), 0.05)


def fresh_names(fresh, ledger):
    """``--fresh``: names, or ``failed`` for every failed run in the ledger: restarted from day 0 (a fix that changes
    the run makes its saved states stale)."""
    out = set()
    for x in fresh or ():
        if x == "failed":
            out |= {n for n, r in ((ledger or {}).get("runs") or {}).items() if r.get("state") == "failed"}
        else:
            out.add(x)
    return out


def select(version="full", groups=None, only=None, ledger=None, fresh=()):
    if ledger is not None and ledger.get("version") not in (None, version):
        raise SystemExit(f"the ledger is for version {ledger['version']}, not {version}: one version a campaign")
    J = [j for j in all_jobs(version) if j["group"] in (groups or DEFAULT)]
    if only:
        keep = set(only)
        J = [j for j in J if j["name"] in keep]
    return [j for j in J if plannable(j, ledger, fresh)]


def packs(J, ledger=None, fresh=()):
    """Runs two a job: the most CPU left first, a lab and method's runs together, at most ``MAX_PACKS`` jobs; each
    member's artifact source (``from``: NAME=RUN_ID, the dispatch holding its newest directory) for run_pack_s2.sh."""
    order = sorted(J, key=lambda j: (j["name"] not in fresh, -(j["cpu_h"] if j["name"] in fresh else
                                                                remaining(j, ledger)), j["lab"], j["policy"], j["seed"]))
    if len([j for j in J if j["name"] in fresh]) > MAX_PACKS * SLOTS:
        raise SystemExit(f"more than {MAX_PACKS * SLOTS} runs to restart (fresh=): split them over dispatches")
    rows, cur = [], []
    for j in order:
        cur.append(j)
        if len(cur) == SLOTS:
            rows.append(cur)
            cur = []
    if cur:
        rows.append(cur)
    rows = rows[:MAX_PACKS]
    out = []
    runs = (ledger or {}).get("runs", {})
    for i, members in enumerate(rows):
        src = " ".join(f"{m['name']}={runs[m['name']]['where']}" for m in members
                       if runs.get(m["name"], {}).get("where") and m["name"] not in fresh)
        r = dict(pack=f"p{i + 1:03d}", members=" ".join(m["name"] for m in members), sources=src,
                 cpu_h=round(sum(remaining(m, ledger) for m in members), 2))
        for k in range(SLOTS):
            r[f"m{k + 1}"] = members[k]["name"] if k < len(members) else ""
        out.append(r)
    return out


def _segments_cpu_h(st):
    seg = (st.get("timing") or {}).get("segments") or st.get("segments") or []
    if isinstance(seg, list) and seg and isinstance(seg[0], dict):
        return sum(float(x.get("cpu_seconds") or 0.0) for x in seg) / 3600.0
    t = st.get("timing") or {}
    return (t.get("cpu_seconds") or 0.0) / 3600.0 if t else None


def _mem_records(sub, name):
    for p in (sub / f"{name}.mem.jsonl", sub / f"{name}.mem.jsonl.xz"):
        if p.exists():
            txt = lzma.open(p, "rt").read() if p.suffix == ".xz" else p.read_text()
            return [json.loads(x) for x in txt.splitlines() if x.strip()]
    return []


def checks(d):
    """Per run directory, what the stop rules read: its state and day, CPU so far, peak address space against its cap,
    memory restarts, decisions by campaign, warnings in its console logs, fast606's fallbacks and mismatches, and for a
    finished run its new aluminum alloys, B and the tested alloys over the mineral-burden cap (the planners' own
    rule, ``bo7.AL_MBS_MAX`` plus its tolerance; fault 2)."""
    out = {}
    for sub in sorted(p for p in Path(d).iterdir() if p.is_dir()):
        name = sub.name
        try:
            j = by_name(name)
        except SystemExit:
            continue
        r = dict(lab=j["lab"], policy=j["policy"])
        stp = sub / f"{name}.status.json"
        st = json.loads(stp.read_text()) if stp.exists() else {}
        done = (sub / f"{name}.row.pkl.xz").exists()
        r["state"] = "done" if done else st.get("status", "none")
        r["day"] = float(j["days"] if done else st.get("day") or 0.0)
        r["horizon"] = j["days"]
        r["cpu_h"] = _segments_cpu_h(st) if st else None
        rec = sub / f"{name}.rec.json"
        if done and rec.exists():
            r["cpu_h"] = (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600.0
        M = _mem_records(sub, name)
        peak = max([x.get("VmPeak_MB") or 0.0 for x in M] + [st.get("VmPeak_MB") or 0.0])
        r["peak_mb"], r["cap_mb"] = peak, round(j["mem_kb"] / 1024.0, 1)
        rs = sub / f"{name}.restarts.jsonl"
        r["restarts"] = len(rs.read_text().splitlines()) if rs.exists() else 0
        dec = {}
        for x in M:
            for k, c in (x.get("counts") or {}).items():
                if "decisions" in c:
                    dec[k] = dict(decisions=c["decisions"], day=x["day"])
        r["decisions"] = dec
        warn = dict(notpsd=0, traceback=0, killed=0)
        for lg in sub.glob("console_*.log"):
            t = lg.read_text(errors="replace")
            warn["notpsd"] += t.count("NotPSDError")
            warn["traceback"] += t.count("Traceback (most recent call last)")
            warn["killed"] += len(re.findall(r"ended at HOURS \+ 50 min", t))
        r["warnings"] = warn
        fj = sub / f"{name}.fast.jsonl"
        if fj.exists():
            F = [json.loads(x) for x in fj.read_text().splitlines() if x.strip()]
            r["fast"] = dict(fallback=sum(x.get("fallback", 0) for x in F), mismatch=sum(x.get("mismatch", 0) for x in F))
        r["models_files"] = len(list(sub.glob(f"{name}.models.d*.pt.xz")))
        if done:
            try:
                from twin.opt import bo7
                lim = bo7.AL_MBS_MAX + bo7.AL_MBS_TOL
                with lzma.open(sub / f"{name}.row.pkl.xz", "rb") as fh:
                    row = pickle.load(fh)
                c = row["campaigns"]["flaime_al"]
                dem = [x for x in c.get("demonstrated") or [] if not x.get("ref")]
                first = {}
                for x in sorted(dem, key=lambda x: x["t_h"]):
                    first.setdefault(int(x["design"]), x)
                r["new_al"] = c.get("n_new_alloys")
                r["B"] = c.get("best_new")
                over = sorted(d_ for d_, x in first.items() if float(x.get("mbs") or 0.0) > lim)
                r["over_cap"], r["over_cap_ids"] = len(over), over
            except Exception as e:                       # noqa: BLE001 (recorded; the verdict counts it)
                r["row_error"] = repr(e)
        out[name] = r
    return out


def _merge_dir(rec_dir):
    """The records a dispatch's packs uploaded (stage2rec-*): status, exits and checks by run."""
    st, ex, ck = {}, {}, {}
    for pat, into in (("status_*.json", st), ("checks_*.json", ck)):
        for f in sorted(Path(rec_dir).glob(pat)):
            try:
                into.update(json.loads(f.read_text()))
            except (ValueError, OSError) as e:          # an empty or cut file: that pack's runs count without it
                print(f"skipped {f.name}: {e!r}", file=sys.stderr)
    for f in sorted(Path(rec_dir).glob("exit_*.txt")):
        for line in f.read_text().splitlines():
            if line.strip():
                n, rc = line.split()[:2]
                ex[n] = rc
    return st, ex, ck


def _older_source(r, bad):
    """The dispatch holding a run's save before ``bad``, for a run whose artifact there is gone: the newest earlier
    history entry that left it stopped or done, skipping every source that has already been found gone, and never
    past a ``fresh`` restart (saves before it belong to the discarded run). None: no save is left."""
    gone = set(r.get("gone") or ()) | {bad}
    for rid, state, _day in reversed(r.get("history") or []):
        if state == "fresh":
            return None
        if state in ("stopped", "done") and rid not in gone:
            return rid
    return None


def ledger(old, rec_dir, run_id, planned, version, fresh=(), commit=None, ack=()):
    """The new ledger: the old one, with every run this dispatch planned updated from the records that came back.
    A planned run with no record at all is ``missing`` (GitHub lost its job or runner) and keeps its last good source.
    ``commit``: the code the campaign runs (the first dispatch's, kept; a change is recorded). ``ack``: runs whose
    stop-rule findings a person has read: the rules holding for them now are recorded and left out from then on, while
    a new rule for the same run still stops the chain."""
    L = old or dict(version=version, runs={}, dispatches=[])
    if L.get("version") not in (None, version):
        raise SystemExit(f"ledger version {L['version']} is not {version}")
    L["version"] = version
    L["dispatches"] = list(L.get("dispatches") or []) + [str(run_id)]
    if commit:
        if L.get("commit") not in (None, commit):
            L.setdefault("commits", []).append([str(run_id), commit])
        L["commit"] = commit
    if ack:
        # what the person saw: the rules holding in the previous dispatch's verdict, not what this one adds
        A = L.setdefault("acks", {})
        seen = verdict(L)
        for name in ack:
            A[name] = sorted(set(A.get(name, [])) | {rule for rule, n, _ in seen if n == name})
    st, ex, ck = _merge_dir(rec_dir)
    for name in planned:
        r = L["runs"].setdefault(name, dict(state="none", day=0.0, where=None, cpu_h=0.0, history=[]))
        if name in fresh:                                # restarted from day 0: its old CPU and states don't carry
            r.update(cpu_h=0.0, day=0.0, where=None, missing=0, restore_errors=0, lost=False, gone=[])
            r.pop("checks", None)
            (L.get("acks") or {}).pop(name, None)
            r["history"].append([str(run_id), "fresh", 0.0])
        s, rc, c = st.get(name), ex.get(name), ck.get(name, {})
        if s is None and rc is None:
            r["state"] = "missing"
            r["missing"] = r.get("missing", 0) + 1
        elif rc in ("pin-mismatch", "seed-missing"):
            r["state"] = "refused"
            r["why"] = rc
        elif rc == "restore-error":
            # the download kept failing (a passing fault): the next dispatch tries the same save; twice stops (rule 1)
            r["state"] = "restore-error"
            r["restore_errors"] = r.get("restore_errors", 0) + 1
        elif rc == "restore-missing":
            # the artifact is gone (lost or expired): the next dispatch tries the save before it; with none left the
            # run is held for a person (rule 1), never restarted from day 0 unseen
            r["state"] = "restore-error"
            r["restore_errors"] = r.get("restore_errors", 0) + 1
            r["gone"] = sorted(set(r.get("gone") or []) | ({r["where"]} if r.get("where") else set()))
            r["where"] = _older_source(r, r.get("where"))
            r["lost"] = r["where"] is None
        elif rc not in (None, "0", "3", "skip"):
            r["state"] = "failed"
            r["why"] = f"exit {rc}"
            r["where"] = str(run_id)                     # the failed run's directory, for diagnosis
        else:
            state = (s or {}).get("status") or c.get("state") or "none"
            if rc == "3" and state != "done":
                state = "stopped"                        # run_pack_s2.sh says 3 only with a checkpoint on disk
            r["state"] = "done" if state == "done" else ("stopped" if state == "stopped" else "missing")
            if r["state"] == "missing":
                r["missing"] = r.get("missing", 0) + 1
            else:
                r["where"] = str(run_id)
                r["day"] = float((c.get("horizon") or DAYS) if r["state"] == "done" else
                                 (s or {}).get("day") or c.get("day") or 0.0)
                if c.get("cpu_h") is not None:
                    r["cpu_h"] = float(c["cpu_h"])
        if c and (s is not None or rc is not None):     # a lost job's run has no records of this dispatch
            r["checks"] = c
        r["history"].append([str(run_id), r["state"], r.get("day")])
    return L


COUNT_ORDER = ("done", "stopped", "failed", "refused", "restore-error", "missing", "none")
LABEL = {"done": "Finished", "stopped": "Stopped and saved, to carry on", "failed": "Failed (raised)",
         "refused": "Refused (pin mismatch or a missing seed artifact)", "restore-error": "Could not restore",
         "missing": "Missing (planned, nothing came back)", "none": "Not started"}


def summary(L, version=None, groups=None):
    """Markdown counts by state over the campaign's selected runs (every run of the version and groups, planned or
    not, so missing and not-started runs show), then each run that is not finished."""
    version = version or L.get("version") or "full"
    runs = {j["name"]: j for j in all_jobs(version) if j["group"] in (groups or DEFAULT)}
    cnt = {k: [] for k in COUNT_ORDER}
    for name in runs:
        r = L["runs"].get(name) or dict(state="none")
        cnt.setdefault(r["state"], []).append(name)
    tot = len(runs)
    out = [f"**Stage 2 ({version}), {tot} runs, after {len(L.get('dispatches') or [])} dispatch(es)**", "",
           "| State | Runs |", "|---|---|"]
    for k in COUNT_ORDER:
        out.append(f"| {LABEL[k]} | {len(cnt.get(k, []))} |")
    for k in ("failed", "refused", "restore-error", "missing", "stopped"):
        for n in sorted(cnt.get(k, [])):
            r = L["runs"].get(n, {})
            extra = f" at day {r.get('day', 0):g}" if k == "stopped" else (f": {r.get('why')}" if r.get("why") else "")
            if k == "missing":
                extra = f" ({r.get('missing', 1)} time{'s' if r.get('missing', 1) > 1 else ''})"
            if k == "restore-error":
                extra = (": every save is gone, held until restarted with fresh=" if r.get("lost") else
                         f": tried again from dispatch {r.get('where')}")
            out.append(f"- `{n}` {LABEL[k].split(' (')[0].lower()}{extra}")
    return "\n".join(out), {k: len(v) for k, v in cnt.items()}


def verdict(L, tests="none"):
    """The stop rules (README.md, *The first wave*): any that holds stops the chain for a person to look. Returns the
    list of (rule, run, detail), without the findings a person has acknowledged (the ledger's ``acks``: the rules
    holding for a run when it was acknowledged)."""
    bad = []
    acked = L.get("acks") or {}
    for name, r in sorted(L["runs"].items()):
        c = r.get("checks") or {}
        pol, lab = c.get("policy"), c.get("lab")
        year = (c.get("horizon") or DAYS) >= DAYS          # rules 2, 3 and 7 are for year-long runs (not selftest)
        if r["state"] == "failed":
            bad.append(("1 raised", name, r.get("why")))
        if r["state"] == "refused":
            bad.append(("1 refused", name, r.get("why")))
        if r["state"] == "missing" and r.get("missing", 0) >= 2:
            bad.append(("1 missing twice", name, f"{r['missing']} dispatches"))
        if r.get("lost"):
            bad.append(("1 saves lost", name, "every save it had is gone; held until restarted from day 0 (fresh=)"))
        elif r.get("restore_errors", 0) >= 2:
            bad.append(("1 could not restore twice", name, f"{r['restore_errors']} dispatches; next from "
                                                           f"{r.get('where') or 'day 0'}"))
        # stage 0's model-based runs made their first aluminum decision by day 103-141 in the automated lab and
        # 61-239 in the conventional one (after the old start's designs); none by day 200, or by the year's end,
        # means the planner never took over
        late = DECIDE_BY.get(lab)
        if year and pol in MODEL_BASED and pol != "pkgfn3_ga" and late and (c.get("day") or 0) >= late:
            dec = c.get("decisions") or {}
            if (dec.get("flaime_al") or {}).get("decisions", 0) == 0:
                bad.append(("2 no decisions", name, f"no aluminum decision by day {c.get('day'):g}"))
        if c.get("state") == "done" and year:
            if c.get("row_error"):
                bad.append(("3 row unreadable", name, c["row_error"]))
            elif not c.get("new_al"):
                bad.append(("3 no new alloys", name, "no new aluminum alloy tested in the year (fault 1's sign)"))
            if c.get("over_cap") and pol in NO_OLD_START:
                bad.append(("4 over the cap", name, f"{c['over_cap']} tested alloys over the mineral-burden cap"))
            elif c.get("over_cap_ids") and pol not in NO_OLD_START:
                # the old start's over-cap designs are shared by every arm that makes it: flag only designs that no
                # other finished such run of the lab and seed tested, once another can be compared
                seed = _seed(name)
                peers = [p for n2, p in L["runs"].items() if n2 != name and (p.get("checks") or {}).get("state") == "done"
                         and p["checks"].get("lab") == lab and p["checks"].get("policy") not in (None,) + NO_OLD_START
                         and _seed(n2) == seed]
                if peers:                                # stage 2c has one other such arm a seed
                    shared = set().union(*[set(p["checks"].get("over_cap_ids") or []) for p in peers])
                    own = sorted(set(c["over_cap_ids"]) - shared)
                    if own:
                        bad.append(("4 over the cap", name, f"tested {len(own)} alloys over the mineral-burden cap "
                                                            f"that no other planner of seed {seed} tested (designs "
                                                            f"{', '.join(map(str, own[:8]))}): not the shared old start"))
        if c.get("peak_mb") and c.get("cap_mb") and c["peak_mb"] > 0.9 * c["cap_mb"]:
            bad.append(("5 memory", name, f"peak {c['peak_mb']:.0f} of {c['cap_mb']:.0f} MB"))
        if (c.get("restarts") or 0) > RESTARTS_MAX:
            bad.append(("5 memory", name, f"{c['restarts']} memory restarts"))
        w = c.get("warnings") or {}
        if w.get("notpsd") or w.get("traceback"):
            bad.append(("6 errors in the log", name, f"NotPSDError {w.get('notpsd', 0)}, tracebacks {w.get('traceback', 0)}"))
        if year and pol and lab and c.get("cpu_h") is not None:
            price, hi = PRICE.get((lab, pol), (None, None))
            if hi:
                proj = c["cpu_h"]
                day = c.get("day") or 0.0
                if c.get("state") != "done" and pol in CURVE_OF and day >= 240:
                    proj = c["cpu_h"] / curve_at(CURVE[CURVE_OF[pol]], day)
                if c["cpu_h"] > 2 * hi or (day >= 240 and proj > 2 * hi):
                    bad.append(("7 cost", name, f"{c['cpu_h']:.1f} CPU-h by day {day:g}, the year projected at "
                                                f"{proj:.1f} against a run's high end of {hi:.1f}"))
    if tests == "failed":
        bad.append(("8 tests", "tests job", "failed"))
    return [b for b in bad if b[0] not in acked.get(b[1], ())]


def _seed(name):
    """A run's seed from its name (``LAB_POLICY_sSEED``, with ``_dDAYS`` for a short run)."""
    m = re.search(r"_s(\d+)(?:_d\d+)?$", name)
    return int(m.group(1)) if m else None


def curve_at(cur, day):
    """The share of a year's CPU spent by ``day``, interpolated linearly between the curve's days."""
    pts = sorted(cur.items())
    if day <= pts[0][0]:
        return pts[0][1] * day / pts[0][0] if day > 0 else pts[0][1]
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if day <= d1:
            return v0 + (v1 - v0) * (day - d0) / (d1 - d0)
    return 1.0


def notes(L):
    """What the summary lists without stopping the chain: the speed cut's mismatches (each sent that acquisition back
    to BoTorch's own path for good, so no pick changed; stage 0's conventional saasbo7 seeds 1 and 6 had 15 and 2) and
    the old start's over-cap designs, by run."""
    out = []
    for name, r in sorted(L["runs"].items()):
        c = r.get("checks") or {}
        m = (c.get("fast") or {}).get("mismatch")
        if m:
            out.append(f"- `{name}`: {m} acquisitions went back to BoTorch's own path (a speed-cut check disagreed)")
        if c.get("over_cap_ids") and c.get("policy") not in NO_OLD_START:
            out.append(f"- `{name}`: {len(c['over_cap_ids'])} old-start designs over the mineral-burden cap tested "
                       f"(designs {', '.join(map(str, c['over_cap_ids'][:8]))})")
    return out


def progress(old, new):
    """Did this dispatch move any run on (a run finished, or a stopped run reached a later day)?"""
    o = (old or {}).get("runs", {})
    for name, r in new["runs"].items():
        p = o.get(name, {})
        if r["state"] == "done" and p.get("state") != "done":
            return True
        if r["state"] == "stopped" and r.get("day", 0) > (p.get("day") or 0) + 1e-9:
            return True
    return False


def _args(argv):
    kv, it, pos = {}, iter(argv), []
    for x in it:
        if x.startswith("--"):
            kv[x[2:]] = next(it)
        else:
            pos.append(x)
    return kv, pos


def main(argv):
    cmd = argv[0] if argv else ""
    kv, pos = _args(argv[1:])
    version = kv.get("version") or "full"
    groups = tuple(g for g in (kv.get("groups") or "").split(",") if g)
    for g in groups:
        if g not in GROUPS:
            raise SystemExit(f"unknown group {g}: {GROUPS}")
    only = tuple(x for x in (kv.get("only") or "").split(",") if x)
    L = _load_ledger(kv.get("ledger"))
    fresh = fresh_names(tuple(x for x in (kv.get("fresh") or "").split(",") if x), L)
    if cmd == "packs":
        print(json.dumps(packs(select(version, groups, only, L, fresh), L, fresh)))
    elif cmd == "names":
        P = packs(select(version, groups, only, L, fresh), L, fresh)
        print(json.dumps([m for p in P for m in p["members"].split()]))
    elif cmd == "table":
        J = select(version, groups, only, L, fresh)
        P = packs(J, L, fresh)
        planned = {m for p in P for m in p["members"].split()}
        print(f"Stage 2, version `{version}`" + (f", groups {', '.join(groups)}" if groups else "") + ": "
              f"{len(J)} runs to run, {len(P)} packs (hosted jobs) this dispatch, {len(planned)} runs in them.\n")
        print("| Group | Lab | Runs | CPU-h at the prices | Runs over one 4.5-hour link at a run's high end |")
        print("|---|---|---|---|---|")
        tot = [0, 0.0]
        for g in GROUPS:
            for lab in LABS:
                gj = [j for j in J if j["group"] == g and j["lab"] == lab]
                if gj:
                    a = sum(remaining(j, L) for j in gj)
                    long_ = sum(1 for j in gj if j["cpu_h_hi"] > 4.5)
                    tot = [tot[0] + len(gj), tot[1] + a]
                    print(f"| `{g}` | {lab} | {len(gj)} | {a:.1f} | {long_} |")
        print(f"| **all** | | **{tot[0]}** | **{tot[1]:.1f}** | |")
        if len(planned) < len(J):
            print(f"\n{len(J) - len(planned)} runs wait for the next dispatch (at most {MAX_PACKS} packs a dispatch).")
    elif cmd == "spec":
        j = by_name(pos[0], version)
        o = " ".join(f"{k}={v}" for k, v in j["opts"].items())
        print(j["lab"], j["policy"], j["seed"], j["days"], j["mem_kb"], o)
    elif cmd == "status":
        print(json.dumps(J6.status(Path(pos[0])), indent=1))
    elif cmd == "collect":
        Path(pos[1]).write_text(json.dumps(J6.collect(Path(pos[0])), indent=1, default=str))
        print("collected", pos[1])
    elif cmd == "checks":
        Path(pos[1]).write_text(json.dumps(checks(Path(pos[0])), indent=1, default=str))
        print("checked", pos[1])
    elif cmd == "ledger":
        old = _load_ledger(pos[0])
        planned = json.loads(Path(pos[3]).read_text())
        new = ledger(old, pos[1], pos[2], planned, version, fresh_names(
            tuple(x for x in (kv.get("fresh") or "").split(",") if x), old), commit=kv.get("commit") or None,
            ack=tuple(x for x in (kv.get("ack") or "").split(",") if x))
        Path(pos[4]).write_text(json.dumps(new, indent=1, default=str))
        print("ledger", pos[4], len(new["runs"]), "runs")
    elif cmd == "summary":
        L2 = json.loads(Path(pos[0]).read_text())
        text, _ = summary(L2, kv.get("version"), groups)
        print(text)
    elif cmd == "verdict":
        L2 = json.loads(Path(pos[0]).read_text())
        bad = verdict(L2, kv.get("tests") or "none")
        if bad:
            print(f"**Stop rules: {len(bad)} hold** (the chain stops; a person reads them before anything else runs)\n")
            for rule, n, why in bad:
                print(f"- rule {rule}: `{n}`: {why}")
        else:
            print("**Stop rules: none holds.**")
        nt = notes(L2)
        if nt:
            print("\n**Noted, not a stop:**\n")
            print("\n".join(nt))
        sys.exit(1 if bad else 0)
    elif cmd == "progress":
        sys.exit(0 if progress(_load_ledger(pos[0]), json.loads(Path(pos[1]).read_text())) else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
