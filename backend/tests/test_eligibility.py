import pytest

from app.eligibility import evaluate_eligibility


BASE_USER = {"age": 22, "annual_income": 200000, "state": "Tamil Nadu", "gender": "female", "tags": ["student", "farmer"]}
BASE_SCHEME = {"eligibility": {"min_age": 18, "max_age": 30, "max_income": 300000, "allowed_states": ["Tamil Nadu"], "allowed_genders": ["female"], "required_tags": ["student"]}}


@pytest.mark.parametrize(
    ("user_changes", "rule_changes", "expected"),
    [
        ({}, {}, True),  # Meets all criteria.
        ({"age": 17}, {}, False),  # Fails age.
        ({"annual_income": 300001}, {}, False),  # Fails income.
        ({"state": "Karnataka"}, {}, False),  # Fails state.
        ({"gender": "male"}, {}, False),  # Fails gender.
        ({"tags": ["farmer"]}, {}, False),  # Fails tag.
        ({"tags": ["student", "farmer"]}, {"required_tags": ["student", "farmer"]}, True),  # Multiple tags.
        ({}, {"allowed_states": [], "allowed_genders": [], "required_tags": [], "min_age": None, "max_age": None, "max_income": None}, True),  # Empty criteria.
        ({"age": 18}, {}, True),  # Boundary age.
        ({"annual_income": 300000}, {}, True),  # Boundary income.
    ],
)
def test_eligibility_engine(user_changes, rule_changes, expected):
    user = {**BASE_USER, **user_changes}
    scheme = {"eligibility": {**BASE_SCHEME["eligibility"], **rule_changes}}
    result = evaluate_eligibility(user, scheme)
    assert result["eligible"] is expected


def test_missing_rule_does_not_require_missing_profile_value():
    assert evaluate_eligibility({"tags": []}, {"eligibility": {}})["eligible"] is True
