import pytest
from isms.db import seed_controls, add_asset, add_threat, add_risk, set_control_status, recalculate_residual
from isms.export import register_csv, register_markdown, soa_markdown

def test_controls_seed_at_least_20_with_2022_numbers(conn):
    n = seed_controls(conn); assert n >= 20
    ids = {r["id"] for r in conn.execute("SELECT id FROM controls")}
    for expected in ["5.1","5.7","5.15","5.17","8.5","8.13","8.24","8.34"]: assert expected in ids
    for r in conn.execute("SELECT * FROM controls"): assert r["nis2_note"]  # every control carries an NIS2 mapping note

def test_invalid_treatment_rejected(conn):
    seed_controls(conn); a=add_asset(conn,"DB"); t=add_threat(conn,"Ransomware")
    with pytest.raises(ValueError): add_risk(conn,a,t,"x",3,3,"ignore")

def test_residual_recalculation_when_control_changes(conn):
    seed_controls(conn); a=add_asset(conn,"DB"); t=add_threat(conn,"Ransomware")
    rid = add_risk(conn,a,t,"Ransomware encrypts DB",4,4,"mitigate",controls=[{"id":"8.13","lr":2,"ir":1}])
    row = conn.execute("SELECT * FROM risks WHERE id=?", (rid,)).fetchone()
    assert (row["residual_likelihood"], row["residual_impact"], row["residual_score"]) == (4,4,16)  # control not implemented yet
    set_control_status(conn,"8.13","implemented")
    row = conn.execute("SELECT * FROM risks WHERE id=?", (rid,)).fetchone()
    assert (row["residual_likelihood"], row["residual_impact"], row["residual_score"]) == (2,3,6)
    set_control_status(conn,"8.13","in progress")
    row = conn.execute("SELECT * FROM risks WHERE id=?", (rid,)).fetchone()
    assert row["residual_score"] == 16  # benefit removed again

def test_residual_floored_at_one(conn):
    seed_controls(conn); set_control_status(conn,"8.13","implemented")
    a=add_asset(conn,"DB"); t=add_threat(conn,"Loss")
    rid = add_risk(conn,a,t,"x",2,2,"mitigate",controls=[{"id":"8.13","lr":5,"ir":5}])
    rl,ri,score = recalculate_residual(conn,rid); assert (rl,ri,score)==(1,1,1)

def test_sample_shape(sample_conn):
    assert sample_conn.execute("SELECT COUNT(*) c FROM assets").fetchone()["c"] == 8
    assert sample_conn.execute("SELECT COUNT(*) c FROM risks").fetchone()["c"] == 10
    for r in sample_conn.execute("SELECT * FROM risks"):
        assert r["inherent_score"] == r["likelihood"]*r["impact"]
        assert r["residual_score"] == r["residual_likelihood"]*r["residual_impact"]
        assert r["residual_score"] <= r["inherent_score"]

def test_soa_contains_every_applicable_control(sample_conn):
    soa = soa_markdown(sample_conn)
    for c in sample_conn.execute("SELECT * FROM controls WHERE applicable=1"):
        assert f"| {c['id']} |" in soa and c["title"] in soa

def test_register_exports_contain_risks(sample_conn):
    md = register_markdown(sample_conn); csv_text = register_csv(sample_conn)
    assert "fictional" in md.lower() and "Customer database" in md and "Ransomware" in md
    assert csv_text.splitlines()[0].startswith("id,asset,threat")
    assert len(csv_text.strip().splitlines()) == 11  # header + 10 risks
    for r in sample_conn.execute("SELECT title FROM risks"): assert r["title"] in md
