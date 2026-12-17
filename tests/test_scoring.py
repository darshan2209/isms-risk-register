import pytest
from isms.scoring import risk_score, band, validate_score

@pytest.mark.parametrize("l,i,expected", [(1,1,1),(3,5,15),(5,5,25),(2,4,8)])
def test_score_is_likelihood_times_impact(l,i,expected): assert risk_score(l,i)==expected

@pytest.mark.parametrize("score,expected", [(1,"low"),(4,"low"),(5,"medium"),(9,"medium"),(10,"high"),(16,"high"),(17,"critical"),(25,"critical")])
def test_banding_boundaries(score,expected): assert band(score)==expected

@pytest.mark.parametrize("bad", [0,6,-1,100])
def test_invalid_likelihood_and_impact_rejected(bad):
    with pytest.raises(ValueError): risk_score(bad,3)
    with pytest.raises(ValueError): risk_score(3,bad)

@pytest.mark.parametrize("bad", ["3",2.5,None,True])
def test_non_integer_scores_rejected(bad):
    with pytest.raises(ValueError): validate_score(bad)

def test_band_rejects_out_of_range():
    with pytest.raises(ValueError): band(0)
    with pytest.raises(ValueError): band(26)
