"""
Offline self-check for the Email Generation Assistant.

This script does not call any external API. It verifies that the project contains
all assessment-required pieces and that the local metric logic runs without errors.
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJ_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(PROJ_ROOT))

from core.email_generator import (  # noqa: E402
    ADVANCED_PROMPT_TECHNIQUE_DECLARATION,
    ADVANCED_PROMPT_TEMPLATE_FOR_REPORT,
    clean_input,
    extract_final_email,
    extract_subject,
    local_quality_check,
)
from core.evaluator import (  # noqa: E402
    metric_1_fact_recall,
    metric_2_tone_accuracy,
    metric_3_professional_quality,
)
from core.scenarios import SCENARIOS  # noqa: E402


def check_scenarios() -> list[str]:
    problems: list[str] = []
    if len(SCENARIOS) != 10:
        problems.append(f"Expected 10 scenarios, found {len(SCENARIOS)}")
    required = {"id", "name", "intent", "key_facts", "tone", "reference_email"}
    seen_ids: set[int] = set()
    for idx, sc in enumerate(SCENARIOS, start=1):
        missing = required - set(sc)
        if missing:
            problems.append(f"Scenario {idx} missing fields: {sorted(missing)}")
        if sc.get("id") in seen_ids:
            problems.append(f"Duplicate scenario id: {sc.get('id')}")
        seen_ids.add(sc.get("id"))
        for key in ["intent", "key_facts", "tone", "reference_email"]:
            if not str(sc.get(key, "")).strip():
                problems.append(f"Scenario {idx} has empty {key}")
    return problems


def check_prompt_docs() -> list[str]:
    problems: list[str] = []
    declaration = ADVANCED_PROMPT_TECHNIQUE_DECLARATION.lower()
    template = ADVANCED_PROMPT_TEMPLATE_FOR_REPORT.lower()
    required_terms = ["role-playing", "few-shot", "private structured planning"]
    for term in required_terms:
        if term not in declaration and term not in template:
            problems.append(f"Prompt documentation missing: {term}")
    for placeholder in ["{intent}", "{key_facts}", "{tone}"]:
        if placeholder not in ADVANCED_PROMPT_TEMPLATE_FOR_REPORT:
            problems.append(f"Prompt template missing placeholder: {placeholder}")
    if "{few_shot_examples}" in ADVANCED_PROMPT_TEMPLATE_FOR_REPORT:
        problems.append("Prompt template still contains an unresolved few-shot placeholder")
    if "Example 1" not in ADVANCED_PROMPT_TEMPLATE_FOR_REPORT:
        problems.append("Prompt template does not show actual few-shot examples")
    return problems


def check_metrics() -> list[str]:
    problems: list[str] = []
    sample = SCENARIOS[0]
    email = sample["reference_email"]
    try:
        m1 = metric_1_fact_recall(email, sample["key_facts"])
        m2 = metric_2_tone_accuracy(email, sample["tone"], provider="custom", model="offline", api_key="", base_url="https://example.com/v1")
        m3 = metric_3_professional_quality(email, sample["reference_email"], provider="custom", model="offline", api_key="", base_url="https://example.com/v1")
        for name, metric in [("m1", m1), ("m2", m2), ("m3", m3)]:
            score = float(metric.get("score", -1))
            if not (0.0 <= score <= 1.0):
                problems.append(f"{name} score out of range: {score}")
    except Exception as exc:
        problems.append(f"Metric check failed: {exc}")
    return problems


def check_helpers() -> list[str]:
    problems: list[str] = []
    dirty = "\x00Subject: Test\n\nDear Client,\nAnalysis: hidden\nBody"
    cleaned = clean_input(dirty)
    final = extract_final_email(cleaned)
    if "\x00" in cleaned:
        problems.append("clean_input did not remove control characters")
    if not extract_subject("Subject: Demo\n\nDear Client,"):
        problems.append("extract_subject failed")
    quality = local_quality_check(
        "Subject: Meeting Request\n\nDear [Client Name],\n\nCould we meet next Tuesday between 10 AM and 2 PM for 15 minutes to discuss the Payment gateway API integration timeline and testing phase?\n\nSincerely,\n[Your Name]",
        "- Recipient name/company: [Client Name]\n- Topic: Payment gateway API integration timeline and testing phase\n- Proposed dates: Next Tuesday or Wednesday, between 10 AM and 2 PM\n- Duration: 15 minutes max\n- Action needed: Please confirm a suitable time slot",
        "Formal and professional",
    )
    if "passed" not in quality:
        problems.append("local_quality_check returned unexpected shape")
    if not final:
        problems.append("extract_final_email returned empty text")
    return problems


def main() -> int:
    groups = {
        "10 scenarios": check_scenarios(),
        "advanced prompt documentation": check_prompt_docs(),
        "3 custom metrics": check_metrics(),
        "safety/helper functions": check_helpers(),
    }
    print("=" * 72)
    print("EMAIL GENERATION ASSISTANT - OFFLINE SELF CHECK")
    print("=" * 72)
    all_problems: list[str] = []
    for group, problems in groups.items():
        if problems:
            print(f"[FAIL] {group}")
            for problem in problems:
                print(f"  - {problem}")
            all_problems.extend(problems)
        else:
            print(f"[OK]   {group}")
    print("=" * 72)
    if all_problems:
        print(f"Self-check failed with {len(all_problems)} issue(s).")
        return 1
    print("Self-check passed. The offline project structure matches the assessment requirements.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
