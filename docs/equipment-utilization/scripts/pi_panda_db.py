# Runs on the CubXL Pi: read-only summary of CubOS's panda_data.db (no writes; opened with mode=ro).
import sqlite3, os, json
p = os.path.expanduser("~/.cubos/panda_data.db")
con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
cur = con.cursor()
tables = [r[0] for r in cur.execute("select name from sqlite_master where type='table'")]
out = {}
for t in tables:
    cols = [r[1] for r in cur.execute(f"pragma table_info('{t}')")]
    n = cur.execute(f"select count(*) from '{t}'").fetchone()[0]
    tcols = [c for c in cols if any(k in c.lower() for k in ("time", "date", "created", "start", "end", "updated"))]
    info = {"cols": cols, "rows": n, "time_cols": tcols}
    if tcols and n:
        c0 = tcols[0]
        info["by_day"] = cur.execute(f"select substr({c0},1,10) d, count(*) from '{t}' group by d order by d").fetchall()
    out[t] = info
print(json.dumps(out, default=str))
