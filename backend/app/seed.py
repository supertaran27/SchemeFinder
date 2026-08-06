"""Prototype-only seed data. These records are not verified government scheme data."""

from __future__ import annotations

from datetime import datetime, timezone

from .db import db

DEMO_SCHEMES = [
    {
        "id": "demo-student-tamil", "title": "Student Skills Support (Demo)",
        "short_description": "Prototype record for Tamil Nadu students pursuing skills training.",
        "description": "A clearly marked demonstration record used to show student-oriented scheme discovery and document preparation.",
        "deadline": "30 September 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Income certificate", "Student ID", "Bank account details"],
        "eligibility": {"min_age": 18, "max_age": 30, "max_income": 300000, "allowed_states": ["Tamil Nadu"], "allowed_genders": [], "required_tags": ["student"]},
    },
    {
        "id": "demo-women-microgrant", "title": "Women Enterprise Microgrant (Demo)",
        "short_description": "Prototype record for low-income women planning a small business.",
        "description": "A demonstration-only record that helps showcase gender and income rules. Verify any real programme on an official website.",
        "deadline": "15 October 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Income certificate", "Bank account details", "Business note"],
        "eligibility": {"min_age": 21, "max_age": 55, "max_income": 400000, "allowed_states": ["Tamil Nadu", "Maharashtra"], "allowed_genders": ["female"], "required_tags": []},
    },
    {
        "id": "demo-farmer-input", "title": "Farmer Input Assistance (Demo)",
        "short_description": "Prototype record for farmers in Tamil Nadu and Karnataka.",
        "description": "A demo record that exercises state, income and required-tag checks for an agriculture-related assistance flow.",
        "deadline": "Rolling — check source", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Land record", "Bank account details", "Farmer registration"],
        "eligibility": {"min_age": 18, "max_age": 70, "max_income": 600000, "allowed_states": ["Tamil Nadu", "Karnataka"], "allowed_genders": [], "required_tags": ["farmer"]},
    },
    {
        "id": "demo-senior-care", "title": "Senior Care Allowance (Demo)",
        "short_description": "Prototype record for older adults with a capped annual income.",
        "description": "A prototype-only programme record designed to demonstrate an age lower-bound with no state restriction.",
        "deadline": "31 December 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Age proof", "Income certificate", "Bank account details"],
        "eligibility": {"min_age": 60, "max_age": None, "max_income": 300000, "allowed_states": [], "allowed_genders": [], "required_tags": ["senior citizen"]},
    },
    {
        "id": "demo-access-support", "title": "Accessibility Support Grant (Demo)",
        "short_description": "Prototype record for disabled applicants needing support services.",
        "description": "A demo record that presents the document checklist and required disability category without asserting official entitlement.",
        "deadline": "20 November 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Disability certificate", "Income certificate", "Bank account details"],
        "eligibility": {"min_age": 18, "max_age": 65, "max_income": 500000, "allowed_states": [], "allowed_genders": [], "required_tags": ["disabled"]},
    },
    {
        "id": "demo-karnataka-skill", "title": "Karnataka Youth Skills Grant (Demo)",
        "short_description": "Prototype record for younger Karnataka residents in education or training.",
        "description": "A clearly labeled test record intended to demonstrate why a user may not qualify because of location.",
        "deadline": "10 October 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Karnataka residence proof", "Student ID", "Income certificate"],
        "eligibility": {"min_age": 18, "max_age": 35, "max_income": 350000, "allowed_states": ["Karnataka"], "allowed_genders": [], "required_tags": ["student"]},
    },
    {
        "id": "demo-workforce-women", "title": "Workforce Return Support (Demo)",
        "short_description": "Prototype record for women returning to the workforce.",
        "description": "A demonstration scheme with state, gender, age and income conditions to make profile matching visible.",
        "deadline": "5 December 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Income certificate", "Bank account details", "Training plan"],
        "eligibility": {"min_age": 18, "max_age": 45, "max_income": 450000, "allowed_states": ["Tamil Nadu", "Maharashtra"], "allowed_genders": ["female"], "required_tags": []},
    },
    {
        "id": "demo-youth-discovery", "title": "Youth Opportunity Pass (Demo)",
        "short_description": "Prototype record with only an age rule for exploring basic matching.",
        "description": "A simple demo record that intentionally has no state, gender, income or tag restriction in its prototype rules.",
        "deadline": "30 November 2026", "official_url": "https://www.myscheme.gov.in/",
        "required_documents": ["Photo ID", "Age proof", "Bank account details"],
        "eligibility": {"min_age": 18, "max_age": 29, "max_income": None, "allowed_states": [], "allowed_genders": [], "required_tags": []},
    },
]


async def seed_database(force: bool = False) -> int:
    if force and db.using_memory:
        db.memory["schemes"].clear()
    if not force and await db.count("schemes", {"active": True}):
        return 0
    for item in DEMO_SCHEMES:
        document = {**item, "active": True, "data_status": "prototype_demo", "updated_at": datetime.now(timezone.utc).isoformat()}
        await db.replace_one("schemes", {"id": item["id"]}, document, upsert=True)
    return len(DEMO_SCHEMES)
