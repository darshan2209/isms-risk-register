def validate_score(value, name="score"):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer between 1 and 5")
    if not 1 <= value <= 5:
        raise ValueError(f"{name} must be between 1 and 5, got {value}")
    return value

def risk_score(likelihood, impact):
    validate_score(likelihood, "likelihood"); validate_score(impact, "impact")
    return likelihood * impact

def band(score):
    if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 25:
        raise ValueError("score must be an integer between 1 and 25")
    if score <= 4: return "low"
    if score <= 9: return "medium"
    if score <= 16: return "high"
    return "critical"

TREATMENTS = ("accept", "mitigate", "transfer", "avoid")
CONTROL_STATUSES = ("not started", "in progress", "implemented")
RISK_STATUSES = ("open", "accepted", "closed")
