# Runs on the CubXL Pi: read-only list of CubOS campaigns (id, times, status, short description, protocol name).
import sqlite3, os, json
con = sqlite3.connect("file:" + os.path.expanduser("~/.cubos/panda_data.db") + "?mode=ro", uri=True)
rows = []
for r in con.execute("select id, created_at, finished_at, status, description, protocol_config, board_config from campaigns order by id"):
    proto = r[5] or ""
    try:
        pj = json.loads(proto); pname = pj.get("name") or pj.get("protocol") or pj.get("path") or str(list(pj)[:3])
    except Exception:
        pname = proto[:60]
    board = r[6] or ""
    rows.append([r[0], r[1], r[2], r[3], (r[4] or "")[:90], str(pname)[:60], "mock" if "mock" in board.lower() else ""])
print(json.dumps(rows))
