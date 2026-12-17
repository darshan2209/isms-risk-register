import argparse, sys
from pathlib import Path
from .db import connect, init_db, seed_controls, seed_sample, add_asset, add_threat, add_risk, set_control_status
from . import export as ex

def main(argv=None):
    p = argparse.ArgumentParser(prog="isms", description="ISMS Risk Register and Control Tracker (local, single-user)")
    p.add_argument("--db", default="isms.db"); sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init"); sub.add_parser("seed-controls"); sub.add_parser("seed-sample")
    a = sub.add_parser("add-asset"); a.add_argument("name"); a.add_argument("--type", default=""); a.add_argument("--owner", default=""); a.add_argument("--criticality", default=""); a.add_argument("--description", default="")
    t = sub.add_parser("add-threat"); t.add_argument("name"); t.add_argument("--category", default=""); t.add_argument("--description", default="")
    r = sub.add_parser("add-risk"); r.add_argument("--asset-id", type=int, required=True); r.add_argument("--threat-id", type=int, required=True); r.add_argument("--title", required=True); r.add_argument("--likelihood", type=int, required=True); r.add_argument("--impact", type=int, required=True); r.add_argument("--treatment", required=True); r.add_argument("--owner", default=""); r.add_argument("--review-date", default=""); r.add_argument("--control", action="append", default=[], help="Control id, repeatable")
    sub.add_parser("list-risks"); sub.add_parser("list-controls")
    s = sub.add_parser("set-control"); s.add_argument("control_id"); s.add_argument("status"); s.add_argument("--evidence", default=None); s.add_argument("--not-applicable", action="store_true")
    e = sub.add_parser("export-register"); e.add_argument("--format", choices=["md","csv"], default="md"); e.add_argument("--out")
    e2 = sub.add_parser("export-soa"); e2.add_argument("--out")
    args = p.parse_args(argv)
    conn = connect(args.db); init_db(conn)
    try:
        if args.cmd == "init": print(f"Initialised {args.db}")
        elif args.cmd == "seed-controls": print(f"Seeded {seed_controls(conn)} controls")
        elif args.cmd == "seed-sample": seed_sample(conn); print("Seeded fictional sample data")
        elif args.cmd == "add-asset": print(add_asset(conn, args.name, args.type, args.owner, args.criticality, args.description))
        elif args.cmd == "add-threat": print(add_threat(conn, args.name, args.category, args.description))
        elif args.cmd == "add-risk": print(add_risk(conn, args.asset_id, args.threat_id, args.title, args.likelihood, args.impact, args.treatment, args.owner, args.review_date, controls=[{"id": c} for c in args.control]))
        elif args.cmd == "list-risks": print(ex.register_csv(conn))
        elif args.cmd == "list-controls":
            for c in conn.execute("SELECT * FROM controls ORDER BY CAST(id AS REAL)"): print(f"{c['id']}\t{c['title']}\t{c['status']}\tapplicable={bool(c['applicable'])}")
        elif args.cmd == "set-control": set_control_status(conn, args.control_id, args.status, evidence_link=args.evidence, applicable=(False if args.not_applicable else None)); print(f"Updated {args.control_id}")
        elif args.cmd == "export-register":
            text = ex.register_markdown(conn) if args.format == "md" else ex.register_csv(conn)
            Path(args.out).write_text(text) if args.out else print(text)
        elif args.cmd == "export-soa":
            text = ex.soa_markdown(conn); Path(args.out).write_text(text) if args.out else print(text)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); return 2
    return 0
if __name__ == "__main__": raise SystemExit(main())
