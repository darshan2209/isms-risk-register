import csv, io
from .scoring import band

def _risks(conn):
    return conn.execute("""SELECT r.*, a.name AS asset, t.name AS threat,
      (SELECT GROUP_CONCAT(control_id, ', ') FROM risk_controls WHERE risk_id=r.id) AS controls
      FROM risks r JOIN assets a ON a.id=r.asset_id JOIN threats t ON t.id=r.threat_id ORDER BY r.id""").fetchall()
def register_rows(conn): return [dict(r) for r in _risks(conn)]
def register_csv(conn):
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["id","asset","threat","risk","likelihood","impact","inherent_score","inherent_band","treatment","controls_applied","residual_likelihood","residual_impact","residual_score","residual_band","owner","review_date","status"])
    for r in _risks(conn):
        w.writerow([r["id"],r["asset"],r["threat"],r["title"],r["likelihood"],r["impact"],r["inherent_score"],band(r["inherent_score"]),r["treatment"],r["controls"] or "",r["residual_likelihood"],r["residual_impact"],r["residual_score"],band(r["residual_score"]),r["owner"],r["review_date"],r["status"]])
    return out.getvalue()
def register_markdown(conn, company="Example Logistics GmbH (fictional sample company)"):
    lines = [f"# Risk Register — {company}", "", "Fictional sample data. Scores: inherent = likelihood x impact; residual is recalculated from implemented controls only. Bands: 1-4 low, 5-9 medium, 10-16 high, 17-25 critical.", "",
             "| ID | Asset | Threat | Risk | L | I | Inherent | Band | Treatment | Controls | Residual L | Residual I | Residual | Residual band | Owner | Review | Status |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in _risks(conn):
        lines.append(f"| {r['id']} | {r['asset']} | {r['threat']} | {r['title']} | {r['likelihood']} | {r['impact']} | {r['inherent_score']} | {band(r['inherent_score'])} | {r['treatment']} | {r['controls'] or ''} | {r['residual_likelihood']} | {r['residual_impact']} | {r['residual_score']} | {band(r['residual_score'])} | {r['owner']} | {r['review_date']} | {r['status']} |")
    return "\n".join(lines) + "\n"
def soa_markdown(conn, company="Example Logistics GmbH (fictional sample company)"):
    rows = conn.execute("SELECT * FROM controls ORDER BY CAST(id AS REAL)").fetchall()
    lines = [f"# Statement of Applicability — {company}", "", "ISO/IEC 27001:2022 Annex A. Fictional sample data. Every applicable control is listed; non-applicable controls are listed with their flag so exclusions are visible.", "",
             "| Control | Title | Theme | Applicable | Status | Evidence link | NIS2 Art. 21 relevant | NIS2 note |", "|---|---|---|---|---|---|---|---|"]
    for c in rows:
        lines.append(f"| {c['id']} | {c['title']} | {c['theme']} | {'yes' if c['applicable'] else 'no'} | {c['status']} | {c['evidence_link'] or ''} | {'yes' if c['nis2_relevant'] else 'no'} | {c['nis2_note']} |")
    return "\n".join(lines) + "\n"
