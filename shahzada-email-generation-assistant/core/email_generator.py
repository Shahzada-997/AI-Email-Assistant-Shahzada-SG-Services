"""
Email generation engine for Shahzada Email Generation Assistant.

The assessment requirement is an Email Generation Assistant that takes:
1. Intent
2. Key Facts
3. Tone

Strategy A documents and uses advanced prompt engineering:
- Role-playing
- Few-shot examples
- private structured planning

Only the final email is returned to the UI. Internal planning is never shown to users.
"""

from __future__ import annotations

import json
import re
from typing import Dict, Iterable, List, Optional

from core.llm_client import generate_text, get_settings


# ── Input and output safety helpers ───────────────────────────────────────────

CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
INTERNAL_MARKER_RE = re.compile(
    r"(?im)^\s*(step\s*[1-5]|analy[sz]e|audience|facts|structure|reasoning|analysis|plan)\s*[:\-].*$"
)


def clean_input(text: str, limit: int = 5000) -> str:
    """Remove control characters and enforce a practical UI/API size limit."""
    text = CONTROL_CHARS.sub(" ", text or "")
    text = re.sub(r"\n{4,}", "\n\n\n", text).strip()
    return text[:limit]


def estimate_tokens(text: str) -> int:
    """Rough cross-provider token estimate based on characters and words."""
    if not text:
        return 0
    char_count = len(text)
    word_count = len(text.split())
    return int((char_count / 4 + word_count / 0.75) / 2)


def extract_subject(text: str) -> str:
    for line in (text or "").splitlines():
        stripped = line.strip()
        if re.match(r"(?i)^subject\s*:", stripped):
            return re.sub(r"(?i)^subject\s*:\s*", "", stripped).strip()
    return ""


def extract_final_email(text: str) -> str:
    """
    Keep only the final ready-to-send email.
    Handles models that still include planning despite the instruction not to.
    """
    text = (text or "").strip()
    if not text:
        return ""

    # Prefer content after explicit final-email markers.
    markers = [
        r"(?is)STEP\s*5\s*[\-–—:]\s*EMAIL\s*[:\-]?\s*(.+)$",
        r"(?is)FINAL\s+EMAIL\s*[:\-]?\s*(.+)$",
        r"(?is)READY-TO-SEND\s+EMAIL\s*[:\-]?\s*(.+)$",
    ]
    for pattern in markers:
        match = re.search(pattern, text)
        if match:
            text = match.group(1).strip()
            break

    # If internal markers remain at the top, drop lines before first Subject or Dear/Hello.
    lines = text.splitlines()
    start_idx = 0
    for idx, line in enumerate(lines):
        if re.match(r"(?i)^\s*(subject\s*:|dear\s+|hello\s+|hi\s+|to\s+whom)", line.strip()):
            start_idx = idx
            break
    text = "\n".join(lines[start_idx:]).strip()

    # Remove any remaining visible planning lines.
    clean_lines = []
    for line in text.splitlines():
        if INTERNAL_MARKER_RE.match(line.strip()):
            continue
        clean_lines.append(line.rstrip())
    text = "\n".join(clean_lines).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _parse_facts(key_facts: str) -> List[str]:
    facts = []
    for line in (key_facts or "").splitlines():
        line = re.sub(r"^\s*[-•*·]\s*", "", line.strip())
        if len(line) > 3:
            facts.append(line)
    return facts


def _keywords(fact: str) -> List[str]:
    stop = {
        "the", "and", "for", "with", "from", "that", "this", "your", "you", "our",
        "their", "please", "email", "write", "send", "must", "will", "about", "into",
        "have", "been", "are", "was", "were", "what", "when", "where", "which", "who",
    }
    tokens = re.findall(r"\b[a-zA-Z0-9#$%@./:_-]+\b", fact)
    return [t.lower() for t in tokens if len(t) > 3 and t.lower() not in stop]


def local_quality_check(email: str, key_facts: str, tone: str) -> Dict[str, object]:
    """Fast deterministic validation before/after provider verification."""
    email_l = (email or "").lower()
    issues: List[str] = []

    if not extract_subject(email):
        issues.append("Missing subject line")
    if len((email or "").split()) < 45:
        issues.append("Email is too short for a professional complete response")
    if re.search(r"(?i)\b(step\s*[1-5]|analysis|reasoning|audience|structure plan)\b", email or ""):
        issues.append("Internal planning text is visible")

    missed = []
    for fact in _parse_facts(key_facts):
        kws = _keywords(fact)
        if not kws:
            continue
        found = sum(1 for kw in kws if kw in email_l)
        if found / max(len(kws), 1) < 0.50:
            missed.append(fact[:90])
    if missed:
        issues.append("Some key facts may be missing: " + "; ".join(missed[:3]))

    return {
        "passed": not issues,
        "issues": issues,
        "missed_facts": missed,
        "tone_requested": tone,
    }


def history_to_context(history: Optional[Iterable[dict]]) -> str:
    """Summarise recent emails so the next output can maintain useful style continuity."""
    if not history:
        return "No previous email history available."
    chunks = []
    for item in list(history)[:5]:
        subject = item.get("subject", "")
        tone = item.get("tone", "")
        preview = item.get("email", "")[:350].replace("\n", " ")
        chunks.append(f"- Tone: {tone}; Subject: {subject}; Previous style preview: {preview}")
    return "\n".join(chunks)


_FEW_SHOT_EXAMPLES = """
Example 1
Intent: Follow up on an AI Engineer application
Key Facts:
- Company needs automation
- Sender can build LLM workflows
- Delay means losing time and money
Tone: Direct and persuasive
Final email:
Subject: Follow-Up on AI Engineer Application

Hello [Hiring Team],

I am following up on my AI Engineer application because I believe I can help your team solve a real operational problem: manual work that slows productivity and costs money.

I build LLM workflows that automate repetitive tasks, reduce delays, and give teams more time for higher-value work. Every day automation is delayed, the company continues losing time and revenue opportunity.

If you are open to it, let us schedule a 10-minute call. I can show you exactly where an LLM workflow would create value.

Best regards,
[Your Name]

Example 2
Intent: Refuse a client's request to add more features for free
Key Facts:
- Initial budget covered 3 features
- Client requested 2 extra features
- Additional payment is required
Tone: Polite but strict
Final email:
Subject: Scope and Budget for Additional Features

Hi [Client Name],

I reviewed your request for the 2 additional features. I want to be clear that our original budget covered the first 3 agreed features only.

The extra items will require additional development time, testing, and support, so I cannot include them for free. If you want to move forward with those features, we need to update the budget before I start the work.

Please let me know how you would like to proceed.

Regards,
[Your Name]
""".strip()


def tone_control_guidance(tone: str) -> str:
    """Return compact tone-specific writing rules for stronger tone adherence."""
    t = (tone or "").lower()
    rules = []
    if "direct" in t or "persuasive" in t:
        rules.append("Be sharp, short, and outcome-focused. Avoid slow openings such as 'I hope this email finds you well'. Use a clear value proposition and a direct call to action.")
    if "brainstorm" in t or "manipulative" in t:
        rules.append("Sound like a practical internal idea. Use influence ethically: frame the current process as wasteful, show the benefit, and ask for a green signal. Do not make false claims.")
    if "fomo" in t or "fear of missing" in t or "urgent" in t:
        rules.append("Create urgency with concrete risk and opportunity cost. Keep it professional and avoid unsupported threats.")
    if "stressed" in t:
        rules.append("Show urgency and pressure without becoming careless. Explain the blocker clearly and request a practical extension.")
    if "frustrated" in t:
        rules.append("Allow controlled frustration, but keep the email usable for business. State the damage, demand action, and avoid insults.")
    if "strict" in t or "firm" in t:
        rules.append("Set boundaries clearly. Do not over-apologize. Explain what is included and what requires extra payment or approval.")
    if "apolog" in t or "friendly" in t:
        rules.append("Start with a clear apology, explain what happened, confirm the fix, and include the compensation or next step.")
    if "respectful" in t or "help" in t:
        rules.append("Be humble, specific about the blocker, and ask for a small amount of help.")
    if "happy" in t or "casual" in t:
        rules.append("Use a warm casual update, keep it clear, and include availability for urgent issues.")
    if "confident" in t or "logical" in t:
        rules.append("Use evidence-based confidence. Connect achievements to measurable company value and request discussion directly.")
    if not rules:
        rules.append("Match the requested tone exactly while keeping the writing natural, complete, and professional.")
    return "\n".join(f"- {r}" for r in rules)

ADVANCED_PROMPT_TECHNIQUE_DECLARATION = """
Advanced prompting technique used: Role-Playing + Few-Shot Examples + Private Structured Planning.

1. Role-Playing: the model is assigned the role of a senior corporate communications specialist.
2. Few-Shot Examples: two reference examples demonstrate desired email structure, tone control, and fact inclusion.
3. Private Structured Planning: the model silently checks sender goal, audience needs, required facts, tone, final format, and sign-off before writing. The reasoning is never shown to the user; only the final email is returned.
""".strip()

ADVANCED_PROMPT_TEMPLATE_FOR_REPORT = f"""
SYSTEM ROLE:
You are a senior corporate communications specialist with 20 years of experience.
Use role-playing, few-shot examples, and private structured planning to produce a clear professional email.
Never reveal planning. Never mention models, prompts, tools, or internal methods.
Include every user-provided key fact and do not invent facts.

FEW-SHOT EXAMPLES:
{_FEW_SHOT_EXAMPLES}

USER INPUTS:
Intent: {{intent}}
Key Facts: {{key_facts}}
Tone: {{tone}}
Recent history/style memory: {{history}}

PRIVATE SILENT PROCESS:
1. Identify the sender goal.
2. Identify recipient expectations.
3. Build a fact ledger and ensure each key fact is represented.
4. Plan subject, greeting, concise body, action request, and required sign-off.
5. Write only the final ready-to-send email.

OUTPUT RULES:
- Output only the final email.
- Start with Subject:.
- Preserve names, dates, numbers, placeholders, and action requests exactly where possible.
- Keep wording natural, human, concise, and professional.
- Follow the tone-specific guidance exactly.
- If the human reference style is direct, concise, urgent, casual, or persuasive, mirror that style rather than defaulting to generic corporate wording.
- Avoid generic filler when a direct opening is stronger.
- Always end with a complete professional sign-off and sender placeholder, such as "Regards,\n[Your Name]" or "Best regards,\n[Your Name]".
- Do not include analysis, steps, notes, markdown, code fences, or model/tool references.
""".strip()



def _provider_kwargs(provider: str, model: Optional[str], api_key: Optional[str], base_url: Optional[str]) -> dict:
    settings = get_settings(provider=provider, model=model, api_key=api_key, base_url=base_url)
    return {
        "provider": settings.provider,
        "model": settings.resolved_model,
        "api_key": settings.api_key,
        "base_url": settings.resolved_base_url,
    }


def _call_llm(messages: list, provider: str, model: Optional[str], api_key: Optional[str], base_url: Optional[str], max_tokens: int, temperature: float) -> str:
    return generate_text(
        messages=messages,
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url,
        max_tokens=max_tokens,
        temperature=temperature,
    )


def verify_and_repair_email(
    email: str,
    intent: str,
    key_facts: str,
    tone: str,
    provider: str = "anthropic",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> Dict[str, object]:
    """
    Second-pass verification. Returns the original email when it passes,
    otherwise asks the selected model to repair only the final email.
    """
    local = local_quality_check(email, key_facts, tone)

    verifier_messages = [
        {
            "role": "system",
            "content": (
                "You are a strict email QA reviewer. Check factual inclusion, tone match, "
                "professional structure, and whether any hidden planning text is visible. "
                "Return compact JSON only."
            ),
        },
        {
            "role": "user",
            "content": f"""Intent: {intent}
Tone: {tone}
Key facts:
{key_facts}

Generated email:
{email}

Local deterministic issues: {json.dumps(local['issues'], ensure_ascii=False)}

Return exactly this JSON shape:
{{"pass": true/false, "issues": ["short issue"], "repair_instruction": "one sentence"}}""",
        },
    ]

    issues = list(local.get("issues", []))
    verifier_used = False
    try:
        verifier_text = _call_llm(verifier_messages, provider, model, api_key, base_url, max_tokens=220, temperature=0.0)
        verifier_used = True
        parsed = _parse_json_object(verifier_text)
        if parsed and not parsed.get("pass", False):
            issues.extend(str(x) for x in parsed.get("issues", [])[:5])
        elif parsed and parsed.get("pass", False) and not issues:
            return {"email": email, "verification": {"passed": True, "issues": [], "llm_checked": True, "repaired": False}}
    except Exception as exc:
        # Do not fail a successful generation just because the verification call failed.
        if not issues:
            return {"email": email, "verification": {"passed": True, "issues": [f"Verifier unavailable: {str(exc)[:90]}"], "llm_checked": False, "repaired": False}}
        issues.append(f"Verifier unavailable: {str(exc)[:90]}")

    if not issues:
        return {"email": email, "verification": {"passed": True, "issues": [], "llm_checked": verifier_used, "repaired": False}}

    repair_messages = [
        {
            "role": "system",
            "content": (
                "You repair professional emails. Output only the corrected ready-to-send email. "
                "Do not include analysis, JSON, markdown fences, or notes."
            ),
        },
        {
            "role": "user",
            "content": f"""Repair this email so it fully satisfies the request.

Intent: {intent}
Tone: {tone}
Key facts that must appear:
{key_facts}

Issues to fix:
- """ + "\n- ".join(dict.fromkeys(issues)) + f"""

Original email:
{email}

Return only the final corrected email with a Subject line.""",
        },
    ]
    repaired = _call_llm(repair_messages, provider, model, api_key, base_url, max_tokens=1200, temperature=0.2)
    repaired = extract_final_email(repaired)
    post = local_quality_check(repaired, key_facts, tone)
    return {
        "email": repaired or email,
        "verification": {
            "passed": bool(post.get("passed")),
            "issues": post.get("issues", []),
            "llm_checked": verifier_used,
            "repaired": True,
        },
    }


def _parse_json_object(text: str) -> Optional[dict]:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    if "```" in text:
        for part in text.split("```"):
            part = part.strip()
            if part.lower().startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                try:
                    return json.loads(part)
                except Exception:
                    pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return None
    return None


def _finalize_result(raw_text: str, strategy: str, strategy_short: str, provider: str, model: Optional[str], api_key: Optional[str], base_url: Optional[str]) -> dict:
    email = extract_final_email(raw_text)
    subject = extract_subject(email)
    settings = get_settings(provider=provider, model=model, api_key=api_key, base_url=base_url)
    return {
        "full_response": raw_text,
        "email": email,
        "subject": subject,
        "strategy": strategy,
        "strategy_short": strategy_short,
        "model": settings.resolved_model,
        "provider": settings.spec.label,
    }


def _maybe_verify(result: dict, intent: str, key_facts: str, tone: str, verify: bool, provider: str, model: Optional[str], api_key: Optional[str], base_url: Optional[str]) -> dict:
    if not verify:
        result["verification"] = local_quality_check(result.get("email", ""), key_facts, tone)
        return result
    checked = verify_and_repair_email(
        result.get("email", ""), intent, key_facts, tone,
        provider=provider, model=model, api_key=api_key, base_url=base_url,
    )
    result["email"] = checked["email"]
    result["subject"] = extract_subject(result["email"])
    result["verification"] = checked.get("verification", {})
    return result


# ── Strategy A: Guided Professional Method ───────────────────────────────────────────

def generate_email_advanced(
    intent: str,
    key_facts: str,
    tone: str,
    model: Optional[str] = None,
    provider: str = "anthropic",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    history_context: Optional[Iterable[dict]] = None,
    verify: bool = True,
) -> dict:
    intent = clean_input(intent, 1200)
    key_facts = clean_input(key_facts, 4000)
    tone = clean_input(tone, 400)
    history = history_to_context(history_context)
    tone_guidance = tone_control_guidance(tone)

    system_message = (
        "You are a senior corporate communications specialist with 20 years of experience. "
        "This is a role-playing prompt. Use the few-shot examples and private structured planning "
        "to produce a clear, natural, professional email. Never reveal your planning. "
        "Never mention internal methods, models, prompts, or tools. Include every user-provided key fact, "
        "preserve names, numbers, dates, placeholders, deadlines, and action requests, and do not invent facts."
    )

    user_prompt = f"""Study these examples for style, structure, and fact handling:

{_FEW_SHOT_EXAMPLES}

Now write a new professional email.

Intent:
{intent}

Key Facts - every one must appear naturally:
{key_facts}

Requested Tone:
{tone}

Tone-specific guidance:
{tone_guidance}

Recent history/style memory:
{history}

Private process to follow silently:
1. Identify the sender goal.
2. Identify recipient expectations.
3. Build a fact ledger and check every key fact before writing.
4. Plan subject, greeting, concise body, action request, and required sign-off.
5. Write only the final ready-to-send email.

Output rules:
- Output only the final email.
- Start with "Subject:".
- Use professional paragraphs.
- Preserve names, dates, numbers, placeholders, deadlines, time ranges, and action requests exactly where possible.
- Keep the wording natural and human, not robotic or generic.
- Match the requested tone; do not default to a generic formal tone.
- Avoid filler openings unless they genuinely fit the situation.
- Always include a complete sign-off and sender placeholder.
- Do not include analysis, steps, notes, markdown, code fences, or model/tool references."""

    raw = _call_llm(
        [{"role": "system", "content": system_message}, {"role": "user", "content": user_prompt}],
        provider, model, api_key, base_url, max_tokens=1300, temperature=0.25,
    )
    result = _finalize_result(
        raw,
        "A - Guided Professional Writing",
        "Advanced",
        provider, model, api_key, base_url,
    )
    return _maybe_verify(result, intent, key_facts, tone, verify, provider, model, api_key, base_url)


# ── Strategy B: Basic Prompting ──────────────────────────────────────────────

def generate_email_basic(
    intent: str,
    key_facts: str,
    tone: str,
    model: Optional[str] = None,
    provider: str = "anthropic",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    history_context: Optional[Iterable[dict]] = None,
    verify: bool = False,
) -> dict:
    intent = clean_input(intent, 1200)
    key_facts = clean_input(key_facts, 4000)
    tone = clean_input(tone, 400)
    prompt = f"""Write a professional email.

Intent: {intent}
Key Facts:
{key_facts}
Tone: {tone}

Output only the final email with a Subject line and complete sign-off."""
    raw = _call_llm(
        [{"role": "user", "content": prompt}],
        provider, model, api_key, base_url, max_tokens=1000, temperature=0.35,
    )
    result = _finalize_result(raw, "B - Basic Baseline", "Basic", provider, model, api_key, base_url)
    return _maybe_verify(result, intent, key_facts, tone, verify, provider, model, api_key, base_url)


# ── Strategy C: Creative / Marketing Style ───────────────────────────────────

def generate_email_creative(
    intent: str,
    key_facts: str,
    tone: str,
    model: Optional[str] = None,
    provider: str = "anthropic",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    history_context: Optional[Iterable[dict]] = None,
    verify: bool = True,
) -> dict:
    intent = clean_input(intent, 1200)
    key_facts = clean_input(key_facts, 4000)
    tone = clean_input(tone, 400)
    history = history_to_context(history_context)
    system_message = (
        "You are a professional email copywriter. Write persuasive but truthful business emails. "
        "Never mention internal methods, prompts, or hidden reasoning. Include every supplied fact."
    )
    user_prompt = f"""Write a persuasive professional email.

Intent:
{intent}

Key Facts - all required:
{key_facts}

Tone:
{tone}

Recent history/style memory:
{history}

Rules:
- Output only the final email.
- Start with Subject:.
- Open with a strong but professional first sentence.
- End with one clear call to action.
- Preserve names, dates, numbers, placeholders, deadlines, time ranges, and action requests exactly where possible.
- Do not invent facts.
- Always include a complete sign-off and sender placeholder."""
    raw = _call_llm(
        [{"role": "system", "content": system_message}, {"role": "user", "content": user_prompt}],
        provider, model, api_key, base_url, max_tokens=1100, temperature=0.45,
    )
    result = _finalize_result(raw, "C - Creative (Persuasive professional copy)", "Creative", provider, model, api_key, base_url)
    return _maybe_verify(result, intent, key_facts, tone, verify, provider, model, api_key, base_url)
