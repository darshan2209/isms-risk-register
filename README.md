# ISMS Risk Register and Control Tracker

A local, single-user command-line tool for keeping an information security
risk register and an ISO/IEC 27001:2022 Annex A control tracker in one SQLite
database. It exports a risk register (Markdown and CSV) and a Statement of
Applicability (Markdown).

Python standard library only at runtime (`sqlite3`, `argparse`, `csv`).
`pytest` is needed only to run the tests.

## What it stores

- **Assets** and **threats**
- **Risks**: asset, threat, likelihood (1-5), impact (1-5), inherent score
  (likelihood x impact), treatment (`accept` / `mitigate` / `transfer` /
  `avoid`), controls applied, residual likelihood / impact / score, owner,
  review date, status
- **Controls**: 25 seeded ISO/IEC 27001:2022 Annex A controls with their 2022
  numbers and themes (Organizational, People, Physical, Technological), each
  with a status (`not started` / `in progress` / `implemented`), an
  applicability flag, an evidence link field, and an NIS2 Article 21 mapping
  column (relevant yes/no plus a short note naming the Article 21(2) point)

Residual scores are not typed in by hand. Each control linked to a risk can
carry a likelihood and impact reduction, and only `implemented` controls
count. Changing a control's status recalculates every linked risk.

## Usage

```bash
python3 -m isms --db isms.db init
python3 -m isms --db isms.db seed-controls     # 25 Annex A controls
python3 -m isms --db isms.db seed-sample       # fictional sample company, see below
python3 -m isms --db isms.db list-controls
python3 -m isms --db isms.db list-risks
python3 -m isms --db isms.db set-control 8.13 implemented --evidence https://example.invalid/backup-policy
python3 -m isms --db isms.db add-asset "Customer database" --owner "IT Lead" --criticality High
python3 -m isms --db isms.db add-threat "Ransomware" --category Malware
python3 -m isms --db isms.db add-risk --asset-id 1 --threat-id 1 --title "Ransomware encrypts the customer database" --likelihood 3 --impact 5 --treatment mitigate --control 8.13
python3 -m isms --db isms.db export-register --format md --out register.md
python3 -m isms --db isms.db export-register --format csv --out register.csv
python3 -m isms --db isms.db export-soa --out soa.md
```

Likelihood and impact outside 1-5, and unknown treatments or control
statuses, are rejected with an error.

## Risk method (summary)

Inherent score = likelihood x impact. Bands: 1-4 low, 5-9 medium, 10-16 high,
17-25 critical. The full matrix, the reasoning behind the method, and its
limits are in [docs/risk-method.md](docs/risk-method.md). In short: a 5x5
matrix is simple enough for a small organisation to apply consistently and
audit, but multiplying ordinal scales hides differences between risks, so the
inputs are exported alongside the scores for a reviewer to challenge.

## Sample data and example exports

`data/sample.json` seeds a fictional small company, "Example Logistics GmbH
(fictional sample company)": 8 assets, 8 threats, 10 risks with treatments
and residual scores, and seeded statuses for all 25 controls. It is fictional
everywhere it appears. Generated exports are in `examples/`.

Excerpt from `examples/risk-register.md`:

```markdown
# Risk Register — Example Logistics GmbH (fictional sample company)

Fictional sample data. Scores: inherent = likelihood x impact; residual is recalculated from implemented controls only. Bands: 1-4 low, 5-9 medium, 10-16 high, 17-25 critical.

| ID | Asset | Threat | Risk | L | I | Inherent | Band | Treatment | Controls | Residual L | Residual I | Residual | Residual band | Owner | Review | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Customer database | Ransomware | Ransomware encrypts the customer database | 3 | 5 | 15 | high | mitigate | 8.13, 8.7 | 1 | 4 | 4 | low | IT Lead | 2027-03-01 | open |
| 2 | Email and collaboration suite | Phishing and credential theft | Phished account used to read and send mail as an employee | 4 | 4 | 16 | high | mitigate | 5.15, 8.5 | 2 | 3 | 6 | medium | IT Lead | 2027-02-01 | open |
```

Excerpt from `examples/statement-of-applicability.md`:

```markdown
# Statement of Applicability — Example Logistics GmbH (fictional sample company)

ISO/IEC 27001:2022 Annex A. Fictional sample data. Every applicable control is listed; non-applicable controls are listed with their flag so exclusions are visible.

| Control | Title | Theme | Applicable | Status | Evidence link | NIS2 Art. 21 relevant | NIS2 note |
|---|---|---|---|---|---|---|---|
| 5.1 | Policies for information security | Organizational | yes | implemented |  | yes | Art. 21(2)(a) risk analysis and information system security policies |
| 5.15 | Access control | Organizational | yes | implemented |  | yes | Art. 21(2)(i) access control policies |
| 5.17 | Authentication information | Organizational | yes | implemented |  | yes | Art. 21(2)(i) and (j); credential handling supports access control and MFA |
```

Note risk 8 in the full register: its linked controls (8.9, 8.16) are not yet
implemented, so its residual score stays at its inherent score of 12 (high).
That is the recalculation rule working as intended, not a data error.

## Tests

```bash
python3 -m pytest -q
```

28 tests cover scoring and banding boundaries, rejection of invalid
likelihood / impact values, residual recalculation when a control's status
changes (including the floor of 1), Statement of Applicability completeness
(every applicable control appears), and register export content.

## Limitations

- Single-user, local tool. No accounts, no concurrent editing, no server.
- The sample company and all sample data are fictional.
- The NIS2 column is a mapping aid, not legal advice, and not a compliance
  assessment. Whether NIS2 applies, and whether a measure is sufficient, is a
  legal and organisational judgement this tool does not make.
- Control titles are short reference labels for the 2022 Annex A controls;
  this tool does not reproduce the standard's text, and an ISMS needs the
  standard itself.
- Residual reductions per control are judgement calls entered when a control
  is linked to a risk. They are not measured effectiveness values.
- No scheduling or reminders: review dates are stored and exported, nothing
  alerts on them.

## License

MIT, see [LICENSE](LICENSE).
