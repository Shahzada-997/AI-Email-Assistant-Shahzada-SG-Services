"""
Email Evaluation Module
=======================
Exactly three custom metrics, aligned with the assessment PDF:

Metric 1 - Fact Recall Score
Metric 2 - Tone Accuracy Score
Metric 3 - Professional Quality and Format Score

Metric 1 is deterministic. Metrics 2 and 3 use Judge-based when an API key
is available, with deterministic fallbacks so reports still run during setup.
"""

from __future__ import annotations

import json
import re
from typing import Optional

from core.llm_client import generate_text


STOP_WORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
    "was", "one", "our", "out", "day", "get", "has", "how", "new", "now",
    "that", "this", "with", "from", "have", "will", "been", "were", "they",
    "them", "their", "what", "when", "where", "which", "about", "would",
    "could", "should", "there", "here", "after", "before", "between", "into",
    "during", "including", "without", "because", "while", "also", "just",
    "then", "than", "more", "some", "your", "each", "very", "most", "only",
    "other", "same", "being", "having", "doing", "going", "making", "taking",
    "please", "thank", "write", "email", "regards", "sincerely", "truly",
    "hope", "look", "forward", "hearing", "feel", "free", "contact", "reach",
}


def _parse_json_safe(text: str) -> Optional[dict]:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    if "```" in text:
        for part in text.split("```"):
            part = part.strip()
            if part.lower().startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                try:
                    return json.loads(part)
                except json.JSONDecodeError:
                    pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    return None


def _extract_score(text: str, lo: int = 0, hi: int = 10) -> int:
    nums = re.findall(r"\b\d+\b", text or "")
    return max(lo, min(hi, int(nums[0]))) if nums else (lo + hi) // 2


def _fact_lines(key_facts: str) -> list[str]:
    facts = []
    for line in (key_facts or "").splitlines():
        line = re.sub(r"^\s*[-•*·]\s*", "", line.strip())
        if len(line) > 4:
            facts.append(line)
    return facts


SYNONYM_GROUPS = [
    {"money", "revenue", "cost", "costs", "financial", "budget", "cash"},
    {"losing", "loss", "waste", "wasting", "lost", "leak", "leaking"},
    {"saved", "saving", "save", "reduce", "reduced", "cut", "lower", "optimized", "optimizing", "optimization"},
    {"server", "servers", "infrastructure", "hosting"},
    {"handled", "managed", "delivered", "completed", "led", "owned"},
    {"alone", "solo", "independently", "single-handedly"},
    {"project", "projects", "initiatives", "deliverables"},
    {"automate", "automation", "automating", "workflow", "workflows", "process", "processes"},
    {"cv", "cvs", "resume", "resumes"},
    {"bug", "bugs", "issue", "issues", "error", "errors"},
    {"fixed", "fix", "resolved", "repaired", "working"},
    {"urgent", "immediate", "right", "now", "asap"},
]


def _stem(token: str) -> str:
    token = token.lower().strip()
    if len(token) > 5 and token.endswith("ing"):
        token = token[:-3]
    elif len(token) > 4 and token.endswith("ed"):
        token = token[:-2]
    elif len(token) > 4 and token.endswith("es"):
        token = token[:-2]
    elif len(token) > 3 and token.endswith("s"):
        token = token[:-1]
    return token


def _keywords(text: str) -> list[str]:
    tokens = re.findall(r"\b[a-zA-Z0-9#$%@./:_-]+\b", text or "")
    return [_stem(t) for t in tokens if len(t) > 2 and t.lower() not in STOP_WORDS]


def _keyword_present(keyword: str, email_tokens: set[str], email_l: str) -> bool:
    kw = _stem(keyword)
    if kw in email_tokens or keyword.lower() in email_l:
        return True
    if re.search(r"\d", keyword):
        return keyword.lower() in email_l
    for group in SYNONYM_GROUPS:
        stems = {_stem(x) for x in group}
        if kw in stems and email_tokens.intersection(stems):
            return True
    return False


# ── Metric 1: Fact Recall ────────────────────────────────────────────────────

def metric_1_fact_recall(generated_email: str, key_facts: str) -> dict:
    """
    Definition:
        Measures how many user-supplied facts appear in the generated email.

    Logic:
        Each bullet fact is converted into meaningful keywords. A fact is counted
        as recalled when at least 55% of the meaningful keywords, equivalent synonyms, or exact numeric details appear in the email.
    """
    facts = _fact_lines(key_facts)
    if not facts:
        return {
            "score": 1.0,
            "facts_recalled": 0,
            "total_facts": 0,
            "details": [],
            "method": "Automated keyword/synonym matching",
        }

    email_l = (generated_email or "").lower()
    email_tokens = set(_keywords(generated_email or ""))
    details = []
    recalled = 0
    for fact in facts:
        kws = _keywords(fact)
        if not kws:
            ok = fact.lower()[:12] in email_l
            ratio = 1.0 if ok else 0.0
        else:
            found = sum(1 for kw in kws if _keyword_present(kw, email_tokens, email_l))
            ratio = found / len(kws)
            ok = ratio >= 0.55
        recalled += int(ok)
        details.append({
            "fact": fact[:120],
            "recalled": ok,
            "keyword_match_ratio": round(ratio, 3),
            "keywords_checked": kws[:8],
        })

    return {
        "score": round(recalled / len(facts), 3),
        "facts_recalled": recalled,
        "total_facts": len(facts),
        "details": details,
        "method": "Automated keyword/synonym matching with 55% threshold",
    }


# ── Metric 2: Tone Accuracy ──────────────────────────────────────────────────

def _heuristic_tone_score(generated_email: str, requested_tone: str) -> dict:
    email = (generated_email or "").lower()
    tone = (requested_tone or "").lower()
    score = 7
    checks = []
    if "formal" in tone or "professional" in tone:
        if any(x in email for x in ["dear", "sincerely", "regards"]):
            score += 1
        if any(x in email for x in ["hey", "hi!", "cheers"]):
            score -= 2
    if "urgent" in tone:
        checks.extend(["deadline", "as soon as", "prompt", "urgent", "time-sensitive"])
    if "empathetic" in tone or "apologetic" in tone:
        checks.extend(["sorry", "apolog", "understand", "appreciate", "patience"])
    if "firm" in tone:
        checks.extend(["required", "request", "deadline", "outstanding", "necessary"])
    if checks:
        hits = sum(1 for term in checks if term in email)
        score = max(4, min(10, score + min(2, hits) - (1 if hits == 0 else 0)))
    return {
        "score": round(score / 10, 3),
        "raw_score": score,
        "reasoning": "Heuristic fallback used because judge was unavailable.",
        "method": "Heuristic fallback",
    }


def metric_2_tone_accuracy(
    generated_email: str,
    requested_tone: str,
    provider: str = "anthropic",
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict:
    """
    Definition:
        Measures how accurately the email matches the requested tone.

    Logic:
        An judge scores tone fit from 0 to 10, then the score is normalised
        to 0.0-1.0. If the judge call is unavailable, a transparent heuristic
        fallback is used.
    """
    prompt = f"""You are an expert communication evaluator.

Requested tone: {requested_tone}

Email:
{generated_email}

Score tone accuracy from 0 to 10:
0 = completely wrong tone, 10 = perfect tone match throughout.
Return only valid JSON:
{{"score": <integer 0-10>, "reasoning": "one concise sentence"}}"""
    try:
        text = generate_text(
            [{"role": "user", "content": prompt}],
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            max_tokens=180,
            temperature=0.0,
        )
        parsed = _parse_json_safe(text)
        raw = max(0, min(10, int(parsed.get("score", 5)))) if parsed else _extract_score(text)
        return {
            "score": round(raw / 10, 3),
            "raw_score": raw,
            "reasoning": (parsed or {}).get("reasoning", "Parsed from judge response") if parsed else "Parsed from unstructured judge response",
            "method": "Judge-based",
        }
    except Exception as exc:
        fallback = _heuristic_tone_score(generated_email, requested_tone)
        fallback["reasoning"] += f" Error: {str(exc)[:90]}"
        return fallback


# ── Metric 3: Professional Quality and Format ────────────────────────────────

def _automated_format_score(generated_email: str) -> dict:
    text = generated_email or ""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    checks = {
        "subject_line": bool(re.search(r"(?im)^\s*subject\s*:", text)),
        "greeting": bool(re.search(r"(?im)^\s*(dear|hello|hi|to whom it may concern)\b", text)),
        "body_length": len(text.split()) >= 50,
        "sign_off": bool(re.search(r"(?i)\b(sincerely|regards|best regards|kind regards|thank you|with appreciation|with apologies)\b", text)),
        "no_internal_notes": not bool(re.search(r"(?i)\b(step\s*[1-5]|analysis|reasoning|prompt|as an ai)\b", text)),
    }
    score = sum(checks.values()) / len(checks)
    return {"score": round(score, 3), "checks": checks}


def metric_3_professional_quality(
    generated_email: str,
    reference_email: str = "",
    provider: str = "anthropic",
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict:
    """
    Definition:
        Measures overall professional quality and format adherence.

    Logic:
        Combines judge scores for grammar, clarity, conciseness, and professional
        polish with an automated email-format check. The final score is the
        average of the judge quality score and the format score.
    """
    fmt = _automated_format_score(generated_email)
    prompt = f"""You are a strict business writing evaluator.

Evaluate this generated professional email.

Generated email:
{generated_email}

Human reference email, if available:
{reference_email or 'No reference provided.'}

Score each item from 0 to 10:
- grammar
- clarity
- conciseness
- professional_polish

Return only valid JSON:
{{"grammar": <0-10>, "clarity": <0-10>, "conciseness": <0-10>, "professional_polish": <0-10>, "main_weakness": "one concise phrase"}}"""
    try:
        text = generate_text(
            [{"role": "user", "content": prompt}],
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            max_tokens=240,
            temperature=0.0,
        )
        parsed = _parse_json_safe(text) or {}
        sub = {}
        for key in ["grammar", "clarity", "conciseness", "professional_polish"]:
            sub[key] = max(0, min(10, int(parsed.get(key, 7))))
        llm_score = sum(sub.values()) / 40
        final_score = (llm_score + fmt["score"]) / 2
        return {
            "score": round(final_score, 3),
            "llm_quality_score": round(llm_score, 3),
            "format_score": fmt["score"],
            "sub_scores": sub,
            "format_checks": fmt["checks"],
            "main_weakness": parsed.get("main_weakness", "None"),
            "method": "Judge-based + automated format checks",
        }
    except Exception as exc:
        # Fallback uses format + simple length/readability indicators.
        word_count = len((generated_email or "").split())
        readability = 1.0 if 70 <= word_count <= 220 else 0.75 if 45 <= word_count <= 280 else 0.55
        final_score = (fmt["score"] + readability) / 2
        return {
            "score": round(final_score, 3),
            "llm_quality_score": None,
            "format_score": fmt["score"],
            "sub_scores": {},
            "format_checks": fmt["checks"],
            "main_weakness": f"judge unavailable; heuristic fallback used. Error: {str(exc)[:90]}",
            "method": "Automated fallback",
        }


# ── Combined evaluation helpers ──────────────────────────────────────────────

def evaluate_email_complete(
    generated_email: str,
    key_facts: str,
    requested_tone: str,
    reference_email: str = "",
    provider: str = "anthropic",
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict:
    m1 = metric_1_fact_recall(generated_email, key_facts)
    m2 = metric_2_tone_accuracy(generated_email, requested_tone, provider, model, api_key, base_url)
    m3 = metric_3_professional_quality(generated_email, reference_email, provider, model, api_key, base_url)
    overall = (m1["score"] + m2["score"] + m3["score"]) / 3
    return {
        "metric_1_fact_recall": m1,
        "metric_2_tone_accuracy": m2,
        "metric_3_professional_quality": m3,
        "overall_score": round(overall, 3),
    }


def batch_evaluate(items: list[dict], provider: str = "anthropic", model: str | None = None, api_key: str | None = None, base_url: str | None = None) -> list[dict]:
    results = []
    for item in items:
        results.append(evaluate_email_complete(
            generated_email=item.get("generated_email", ""),
            key_facts=item.get("key_facts", ""),
            requested_tone=item.get("tone", ""),
            reference_email=item.get("reference_email", ""),
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
        ))
    return results
