"""The deterministic source of truth for all eligibility decisions."""

from __future__ import annotations

from typing import Any


def _normalise(value: str) -> str:
    return value.strip().casefold()


def evaluate_eligibility(user: dict[str, Any], scheme: dict[str, Any]) -> dict[str, Any]:
    rules = scheme.get("eligibility") or {}
    age, income = user.get("age"), user.get("annual_income")
    state, gender = user.get("state"), user.get("gender")
    user_tags = {_normalise(tag) for tag in user.get("tags", [])}
    minimum_age, maximum_age = rules.get("min_age"), rules.get("max_age")
    age_ok = (minimum_age is None and maximum_age is None) or (age is not None and (minimum_age is None or age >= minimum_age) and (maximum_age is None or age <= maximum_age))
    income_cap = rules.get("max_income")
    income_ok = income_cap is None or (income is not None and income <= income_cap)
    states = [_normalise(item) for item in rules.get("allowed_states") or []]
    state_ok = not states or (state is not None and _normalise(state) in states)
    genders = [_normalise(item) for item in rules.get("allowed_genders") or []]
    gender_ok = not genders or (gender is not None and _normalise(gender) in genders)
    required_tags = {_normalise(item) for item in rules.get("required_tags") or []}
    tags_ok = required_tags.issubset(user_tags)
    matched_rules = {"age": age_ok, "income": income_ok, "state": state_ok, "gender": gender_ok, "tags": tags_ok}
    facts = {
        "user_age": age, "minimum_age": minimum_age, "maximum_age": maximum_age,
        "user_income": income, "maximum_income": income_cap, "user_state": state,
        "allowed_states": rules.get("allowed_states") or [], "user_gender": gender,
        "allowed_genders": rules.get("allowed_genders") or [], "user_tags": sorted(user_tags),
        "required_tags": sorted(required_tags),
    }
    return {"eligible": all(matched_rules.values()), "matched_rules": matched_rules, "facts": facts}
