# Risk Register — Example Logistics GmbH (fictional sample company)

Fictional sample data. Scores: inherent = likelihood x impact; residual is recalculated from implemented controls only. Bands: 1-4 low, 5-9 medium, 10-16 high, 17-25 critical.

| ID | Asset | Threat | Risk | L | I | Inherent | Band | Treatment | Controls | Residual L | Residual I | Residual | Residual band | Owner | Review | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Customer database | Ransomware | Ransomware encrypts the customer database | 3 | 5 | 15 | high | mitigate | 8.13, 8.7 | 1 | 4 | 4 | low | IT Lead | 2027-03-01 | open |
| 2 | Email and collaboration suite | Phishing and credential theft | Phished account used to read and send mail as an employee | 4 | 4 | 16 | high | mitigate | 5.15, 8.5 | 2 | 3 | 6 | medium | IT Lead | 2027-02-01 | open |
| 3 | VPN gateway | Unauthorised external access | Weak remote access allows external intrusion | 3 | 5 | 15 | high | mitigate | 8.2, 8.5 | 1 | 5 | 5 | medium | IT Lead | 2027-02-15 | open |
| 4 | Employee laptops | Hardware failure or loss | Lost or stolen laptop exposes stored customer data | 3 | 4 | 12 | high | mitigate | 7.8, 8.24 | 2 | 2 | 4 | low | IT Lead | 2027-03-15 | open |
| 5 | Finance and payroll records | Insider misuse | Staff access payroll records outside their role | 2 | 4 | 8 | medium | mitigate | 8.15, 8.3 | 1 | 4 | 4 | low | Finance Lead | 2027-01-20 | open |
| 6 | File storage (cloud) | Data leakage | Shared link exposes project files to external parties | 4 | 3 | 12 | high | mitigate | 5.15, 8.3 | 2 | 3 | 6 | medium | Operations Lead | 2027-02-20 | open |
| 7 | Backup system | Ransomware | Backups deleted or encrypted during a ransomware incident | 2 | 5 | 10 | high | mitigate | 8.13, 8.2 | 1 | 3 | 3 | low | IT Lead | 2027-03-01 | open |
| 8 | Office network | Unpatched vulnerability exploitation | Unpatched network device exploited from the internet | 3 | 4 | 12 | high | mitigate | 8.16, 8.9 | 3 | 4 | 12 | high | IT Lead | 2027-01-31 | open |
| 9 | Customer database | Supplier compromise | Compromised supplier account accesses customer data | 2 | 4 | 8 | medium | transfer | 5.19, 8.2 | 2 | 3 | 6 | medium | Operations Lead | 2027-04-01 | open |
| 10 | Employee laptops | Ransomware | Malware spreads from one laptop across shared drives | 3 | 3 | 9 | medium | accept | 8.7 | 2 | 3 | 6 | medium | IT Lead | 2027-06-01 | accepted |
