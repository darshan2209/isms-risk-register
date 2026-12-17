import json, sqlite3
from pathlib import Path
from .scoring import validate_score, risk_score, TREATMENTS, CONTROL_STATUSES

DATA = Path(__file__).resolve().parent.parent / "data"
SCHEMA = """
CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, type TEXT, owner TEXT, criticality TEXT, description TEXT);
CREATE TABLE IF NOT EXISTS threats(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, category TEXT, description TEXT);
CREATE TABLE IF NOT EXISTS controls(id TEXT PRIMARY KEY, title TEXT NOT NULL, theme TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'not started', applicable INTEGER NOT NULL DEFAULT 1, evidence_link TEXT DEFAULT '', nis2_relevant INTEGER NOT NULL DEFAULT 0, nis2_note TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS risks(id INTEGER PRIMARY KEY, asset_id INTEGER NOT NULL REFERENCES assets(id), threat_id INTEGER NOT NULL REFERENCES threats(id), title TEXT NOT NULL, likelihood INTEGER NOT NULL, impact INTEGER NOT NULL, inherent_score INTEGER NOT NULL, treatment TEXT NOT NULL, owner TEXT, review_date TEXT, status TEXT NOT NULL DEFAULT 'open', residual_likelihood INTEGER, residual_impact INTEGER, residual_score INTEGER);
CREATE TABLE IF NOT EXISTS risk_controls(risk_id INTEGER NOT NULL REFERENCES risks(id), control_id TEXT NOT NULL REFERENCES controls(id), likelihood_reduction INTEGER NOT NULL DEFAULT 0, impact_reduction INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(risk_id, control_id));
"""
def connect(path):
    conn = sqlite3.connect(path); conn.row_factory = sqlite3.Row; conn.execute("PRAGMA foreign_keys=ON"); return conn
def init_db(conn):
    conn.executescript(SCHEMA); conn.commit()
def seed_controls(conn, path=None):
    data = json.loads((path or DATA/"controls.json").read_text())
    for c in data:
        conn.execute("INSERT OR IGNORE INTO controls(id,title,theme,nis2_relevant,nis2_note) VALUES(?,?,?,?,?)",
                     (c["id"], c["title"], c["theme"], 1 if c["nis2_relevant"] else 0, c["nis2_note"]))
    conn.commit(); return len(data)
def set_control_status(conn, control_id, status, evidence_link=None, applicable=None):
    if status not in CONTROL_STATUSES: raise ValueError(f"invalid control status: {status}")
    row = conn.execute("SELECT id FROM controls WHERE id=?", (control_id,)).fetchone()
    if row is None: raise ValueError(f"unknown control: {control_id}")
    conn.execute("UPDATE controls SET status=? WHERE id=?", (status, control_id))
    if evidence_link is not None: conn.execute("UPDATE controls SET evidence_link=? WHERE id=?", (evidence_link, control_id))
    if applicable is not None: conn.execute("UPDATE controls SET applicable=? WHERE id=?", (1 if applicable else 0, control_id))
    conn.commit()
    # Changing a control can change the residual score of every linked risk.
    for r in conn.execute("SELECT risk_id FROM risk_controls WHERE control_id=?", (control_id,)).fetchall():
        recalculate_residual(conn, r["risk_id"])
def add_asset(conn, name, type="", owner="", criticality="", description=""):
    cur = conn.execute("INSERT INTO assets(name,type,owner,criticality,description) VALUES(?,?,?,?,?)", (name,type,owner,criticality,description)); conn.commit(); return cur.lastrowid
def add_threat(conn, name, category="", description=""):
    cur = conn.execute("INSERT INTO threats(name,category,description) VALUES(?,?,?)", (name,category,description)); conn.commit(); return cur.lastrowid
def add_risk(conn, asset_id, threat_id, title, likelihood, impact, treatment, owner="", review_date="", status="open", controls=None):
    validate_score(likelihood, "likelihood"); validate_score(impact, "impact")
    if treatment not in TREATMENTS: raise ValueError(f"treatment must be one of {TREATMENTS}")
    cur = conn.execute("INSERT INTO risks(asset_id,threat_id,title,likelihood,impact,inherent_score,treatment,owner,review_date,status) VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (asset_id, threat_id, title, likelihood, impact, risk_score(likelihood, impact), treatment, owner, review_date, status))
    rid = cur.lastrowid
    for link in (controls or []):
        conn.execute("INSERT OR REPLACE INTO risk_controls(risk_id,control_id,likelihood_reduction,impact_reduction) VALUES(?,?,?,?)",
                     (rid, link["id"], int(link.get("lr",0)), int(link.get("ir",0))))
    conn.commit(); recalculate_residual(conn, rid); return rid
def recalculate_residual(conn, risk_id):
    """Residual = inherent reduced only by *implemented* linked controls, floored at 1."""
    risk = conn.execute("SELECT * FROM risks WHERE id=?", (risk_id,)).fetchone()
    if risk is None: raise ValueError(f"unknown risk: {risk_id}")
    red = conn.execute("""SELECT COALESCE(SUM(rc.likelihood_reduction),0) AS lr, COALESCE(SUM(rc.impact_reduction),0) AS ir
                          FROM risk_controls rc JOIN controls c ON c.id=rc.control_id
                          WHERE rc.risk_id=? AND c.status='implemented'""", (risk_id,)).fetchone()
    rl = max(1, risk["likelihood"] - red["lr"]); ri = max(1, risk["impact"] - red["ir"])
    conn.execute("UPDATE risks SET residual_likelihood=?, residual_impact=?, residual_score=? WHERE id=?", (rl, ri, rl*ri, risk_id)); conn.commit()
    return rl, ri, rl*ri
def seed_sample(conn, path=None):
    seed_controls(conn)
    s = json.loads((path or DATA/"sample.json").read_text())
    asset_ids, threat_ids = {}, {}
    for a in s["assets"]:
        try: asset_ids[a["name"]] = add_asset(conn, a["name"], a.get("type",""), a.get("owner",""), a.get("criticality",""), a.get("description",""))
        except Exception: asset_ids[a["name"]] = conn.execute("SELECT id FROM assets WHERE name=?", (a["name"],)).fetchone()["id"]
    for t in s["threats"]:
        try: threat_ids[t["name"]] = add_threat(conn, t["name"], t.get("category",""), t.get("description",""))
        except Exception: threat_ids[t["name"]] = conn.execute("SELECT id FROM threats WHERE name=?", (t["name"],)).fetchone()["id"]
    for cid, st in s.get("control_statuses", {}).items():
        conn.execute("UPDATE controls SET status=? WHERE id=?", (st, cid))
    conn.commit()
    for r in s["risks"]:
        add_risk(conn, asset_ids[r["asset"]], threat_ids[r["threat"]], r["title"], r["likelihood"], r["impact"], r["treatment"], r.get("owner",""), r.get("review_date",""), r.get("status","open"), r.get("controls", []))
    return s
