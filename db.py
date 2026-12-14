import sqlite3, time
DB = "alerts.db"
def conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, ts REAL, src_ip TEXT,
                 attack TEXT, severity TEXT, confidence REAL, action TEXT)""")
    return c
def add(src, attack, sev, conf, action):
    with conn() as c: c.execute("INSERT INTO alerts(ts,src_ip,attack,severity,confidence,action) VALUES(?,?,?,?,?,?)",
                               (time.time(), src, attack, sev, conf, action))
def recent(n=50):
    with conn() as c: return [dict(r) for r in c.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (n,))]
def stats():
    with conn() as c:
        by = {r[0]: r[1] for r in c.execute("SELECT attack,COUNT(*) FROM alerts GROUP BY attack")}
        top = [dict(r) for r in c.execute("SELECT src_ip,COUNT(*) n FROM alerts GROUP BY src_ip ORDER BY n DESC LIMIT 5")]
        tot = c.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
    return {"total": tot, "by_attack": by, "top_sources": top}
