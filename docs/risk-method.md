# Risk scoring method

## Scales

Likelihood and impact are each scored as integers from 1 (very low) to 5
(very high). Values outside 1-5, and non-integer values, are rejected by the
tool.

| Score | Likelihood (indicative) | Impact (indicative) |
|---|---|---|
| 1 | Rare, not seen locally | Negligible disruption or loss |
| 2 | Unlikely | Minor, contained loss |
| 3 | Possible within a year | Noticeable disruption, reportable incident possible |
| 4 | Likely | Major disruption or significant data loss |
| 5 | Expected / recurring | Severe: prolonged outage, large-scale data loss, regulatory action |

## Matrix and banding

Inherent score = likelihood x impact (range 1-25).

| Impact \ Likelihood | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 5 | 5 | 10 | 15 | 20 | 25 |
| 4 | 4 | 8 | 12 | 16 | 20 |
| 3 | 3 | 6 | 9 | 12 | 15 |
| 2 | 2 | 4 | 6 | 8 | 10 |
| 1 | 1 | 2 | 3 | 4 | 5 |

| Band | Score | Expected response |
|---|---|---|
| Low | 1-4 | Accept or monitor at routine review |
| Medium | 5-9 | Planned treatment, review at least annually |
| High | 10-16 | Treatment plan with owner and date, closer review |
| Critical | 17-25 | Immediate treatment, escalate to management |

## Residual scoring

Each control linked to a risk can carry a likelihood reduction and an impact
reduction. Only controls with status `implemented` count. Residual
likelihood = max(1, likelihood - total implemented likelihood reductions),
and likewise for impact; residual score = residual likelihood x residual
impact. Changing a control's status recalculates every linked risk, so
marking a control back to `in progress` removes its benefit.

## Defence of the method, and its limits

A 5x5 matrix is used because it is the method most small organisations can
actually run consistently: assessors can explain a score in one sentence, the
bands map directly to a review cadence, and the arithmetic is auditable in the
export. It fits the risk-assessment expectation in ISO/IEC 27001:2022 clause
6.1.2 that criteria and a repeatable method be defined, without requiring data
a small company does not have.

The limits are real. Multiplying two ordinal scales treats a 2x4 and a 4x2 as
equal, which they may not be in practice. Scores compress very different risks
into the same band, assessors disagree on likelihood, and a single number
hides uncertainty and time horizon. Residual reductions are judgement calls,
not measurements. For larger or regulated environments this should be replaced
or supplemented with scenario analysis, loss estimates, or a method such as
FAIR, and scores should be calibrated against incident history. This tool
records the inputs and the arithmetic so a reviewer can challenge them; it
does not make the judgement for you.
