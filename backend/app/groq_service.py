"""Groq is restricted to wording trusted eligibility and scheme facts; it never makes decisions."""

from __future__ import annotations

import re
from typing import Any

import httpx

from .config import get_settings


def _two_sentences(text: str) -> str:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]
    return " ".join(sentences[:2])[:420]


def fallback_explanation(facts: dict[str, Any]) -> str:
    points: list[str] = []
    if facts.get("minimum_age") is not None or facts.get("maximum_age") is not None:
        points.append("your age is within the prototype range")
    if facts.get("maximum_income") is not None:
        points.append("your annual income is within the prototype limit")
    if facts.get("allowed_states"):
        points.append("your state is accepted")
    if facts.get("allowed_genders"):
        points.append("your selected gender is accepted")
    if facts.get("required_tags"):
        points.append("you have the required profile category")
    if not points:
        points.append("this prototype record has no additional profile restriction")
    return "You qualify under the deterministic prototype rules because " + ", ".join(points[:3]) + ". Verify all details on the source website before applying."


def facts_text(facts: dict[str, Any]) -> str:
    return "\n".join(f"{key.replace('_', ' ').title()}: {value}" for key, value in facts.items())


async def groq_completion(system: str, prompt: str) -> str | None:
    settings = get_settings()
    if not settings.groq_api_key:
        return None
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json={"model": settings.groq_model, "temperature": 0.1, "max_tokens": 100, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]},
            )
            response.raise_for_status()
            return _two_sentences(response.json()["choices"][0]["message"]["content"])
    except (httpx.HTTPError, KeyError, IndexError, TypeError):
        return None


async def explain_eligibility(scheme: dict[str, Any], evidence: dict[str, Any]) -> dict[str, str]:
    facts = evidence["facts"]
    system = "You explain verified prototype scheme facts in plain language. Use only supplied facts. Never calculate eligibility, add requirements, deadlines, documents, links, or claims. Write no more than two sentences."
    prompt = f"The backend already decided this applicant is eligible for {scheme['title']}. Explain only these facts:\n{facts_text(facts)}"
    result = await groq_completion(system, prompt)
    return {"text": result or fallback_explanation(facts), "source": "groq" if result else "local_fallback"}


def local_chat_reply(message: str, schemes: list[dict[str, Any]]) -> str:
    lower = message.casefold()
    if not schemes:
        return "There are no verified eligible prototype schemes in your current profile. Complete or update your profile to check again."
    if "document" in lower:
        details = "; ".join(f"{scheme['title']}: {', '.join(scheme['required_documents'])}" for scheme in schemes)
        return f"The prototype records list these documents: {details}. Verify requirements on the source website before applying."
    if "deadline" in lower or "when" in lower:
        details = "; ".join(f"{scheme['title']}: {scheme['deadline']}" for scheme in schemes)
        return f"The prototype deadlines shown are: {details}. Confirm them on the source website."
    if "apply" in lower or "how" in lower:
        return "Open a scheme's details and use its source link to verify the official application route. SchemeFinder tracks preparation only; it does not submit an application."
    titles = ", ".join(scheme["title"] for scheme in schemes)
    return f"Your backend-verified prototype matches are: {titles}. Ask about their documents, shown deadlines, or preparation steps."


async def scheme_chat(message: str, schemes: list[dict[str, Any]]) -> dict[str, str]:
    context = "\n".join(f"Title: {item['title']}\nDeadline: {item['deadline']}\nDocuments: {', '.join(item['required_documents'])}\nDescription: {item['description']}" for item in schemes)
    system = "You are SchemeFinder's assistant. Answer only from supplied eligible scheme context. Never calculate or override eligibility and never invent links, requirements, documents, deadlines, or official claims. If context lacks an answer, say so. Keep it under 120 words."
    result = await groq_completion(system, f"Eligible scheme context:\n{context}\n\nQuestion: {message}")
    return {"text": result or local_chat_reply(message, schemes), "source": "groq" if result else "local_fallback"}
