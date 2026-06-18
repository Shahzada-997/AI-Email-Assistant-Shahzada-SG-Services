"""
Batch evaluation runner for Shahzada Email Generation Assistant.

Runs the same 10 scenarios through two prompting strategies:
- Strategy A: advanced prompt engineering
- Strategy B: simple baseline prompt

Outputs:
- outputs/evaluation_results.csv
- outputs/evaluation_results.json
- outputs/analysis_report.txt
- outputs/final_report.md
- outputs/report.html
- outputs/final_report.pdf when reportlab is installed
"""

from __future__ import annotations

import csv
import datetime as dt
import html
import json
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJ_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(PROJ_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJ_ROOT / ".env")

from core.email_generator import (
    ADVANCED_PROMPT_TECHNIQUE_DECLARATION,
    ADVANCED_PROMPT_TEMPLATE_FOR_REPORT,
    generate_email_advanced,
    generate_email_basic,
)
from core.evaluator import evaluate_email_complete
from core.llm_client import get_settings
from core.scenarios import SCENARIOS


OUTPUT_DIR = PROJ_ROOT / "outputs"


def avg(rows: list[dict], key: str) -> float:
    values = [float(r[key]) for r in rows if r.get(key) not in (None, "")]
    return round(sum(values) / len(values), 3) if values else 0.0


def strategy_summary(rows: list[dict]) -> dict:
    return {
        "m1_fact_recall": avg(rows, "m1_fact_recall"),
        "m2_tone_accuracy": avg(rows, "m2_tone_accuracy"),
        "m3_professional_quality": avg(rows, "m3_professional_quality"),
        "overall_score": avg(rows, "overall_score"),
    }


def score_color(value: float) -> str:
    if value >= 0.85:
        return "#52b788"
    if value >= 0.70:
        return "#d4a850"
    return "#e07070"


METRIC_LABELS = {
    "m1_fact_recall": "Fact Recall",
    "m2_tone_accuracy": "Tone Accuracy",
    "m3_professional_quality": "Professional Quality and Format",
}


def comparison_notes(a_sc: dict, b_sc: dict) -> dict:
    """Return winner, lower strategy, weakest metric, and a consistent recommendation."""
    if a_sc["overall_score"] >= b_sc["overall_score"]:
        winner_key = "A"
        winner = "Strategy A - Advanced Prompt"
        lower = "Strategy B - Basic Baseline"
        lower_scores = b_sc
        other_scores = a_sc
    else:
        winner_key = "B"
        winner = "Strategy B - Basic Baseline"
        lower = "Strategy A - Advanced Prompt"
        lower_scores = a_sc
        other_scores = b_sc
    weakest = min(METRIC_LABELS, key=lambda k: lower_scores.get(k, 0))
    recommendation = (
        f"Use {winner} for production in this evaluated runtime because it achieved the higher overall score. "
        "Keep the other strategy available as a comparison/safety option, but keep the recommendation tied to the data."
    )
    failure = (
        f"The lower-performing strategy ({lower}) was weakest in {METRIC_LABELS[weakest]}, scoring "
        f"{lower_scores[weakest]:.3f} versus {other_scores[weakest]:.3f} for the stronger strategy."
    )
    return {
        "winner_key": winner_key,
        "winner": winner,
        "lower": lower,
        "weakest": weakest,
        "weakest_label": METRIC_LABELS[weakest],
        "failure": failure,
        "recommendation": recommendation,
    }


def generate_html_report(rows: list[dict], a_sc: dict, b_sc: dict, improvement: float, generated_at: str, model_label: str) -> str:
    table_rows = "".join(
        f"""
<tr>
  <td>{r['scenario_id']}</td>
  <td>{html.escape(r['scenario_name'])}</td>
  <td>{html.escape(r['strategy'])}</td>
  <td>{r['m1_fact_recall']:.3f}</td>
  <td>{r['m2_tone_accuracy']:.3f}</td>
  <td>{r['m3_professional_quality']:.3f}</td>
  <td><strong>{r['overall_score']:.3f}</strong></td>
</tr>""" for r in rows
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Shahzada Email Generation Assistant - Evaluation Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 34px; background:#07100a; color:#d6eedd; }}
.card {{ border:1px solid rgba(82,183,136,.25); background:#0b120c; border-radius:12px; padding:18px; margin-bottom:18px; }}
h1 {{ margin-bottom:4px; }}
.sub {{ color:#7aaa84; font-size:13px; }}
table {{ width:100%; border-collapse: collapse; margin-top:14px; }}
th,td {{ border-bottom:1px solid rgba(82,183,136,.16); padding:9px; text-align:left; }}
th {{ color:#52b788; font-size:12px; text-transform:uppercase; }}
.metric {{ display:inline-block; min-width:180px; margin:8px 14px 8px 0; padding:12px; border:1px solid rgba(82,183,136,.18); border-radius:10px; background:#08120b; }}
.metric b {{ font-size:24px; }}
</style>
</head>
<body>
<h1>Shahzada Email Generation Assistant</h1>
<div class="sub">Generated: {html.escape(generated_at)} · Model: {html.escape(model_label)} · Scenarios: {len(SCENARIOS)}</div>

<div class="card">
<h2>Advanced Prompt Engineering Declared</h2>
<p><b>Technique:</b> Role-Playing + Few-Shot Examples + Private Structured Planning.</p>
<p>The advanced strategy assigns a professional communications role, provides two reference examples, silently checks facts/tone/format before writing, and returns only the final email.</p>
</div>

<div class="card">
<h2>Metric Definitions</h2>
<p><b>1. Fact Recall Score:</b> automated keyword matching checks how many required facts appear in the email.</p>
<p><b>2. Tone Accuracy Score:</b> Judge-based scores whether the writing style matches the requested tone.</p>
<p><b>3. Professional Quality and Format Score:</b> Quality scoring plus automated checks for subject line, greeting, body length, sign-off, and no hidden notes.</p>
</div>

<div class="card">
<h2>Summary</h2>
<div class="metric"><span>Strategy A Overall</span><br><b style="color:{score_color(a_sc['overall_score'])}">{a_sc['overall_score']:.3f}</b></div>
<div class="metric"><span>Strategy B Overall</span><br><b style="color:{score_color(b_sc['overall_score'])}">{b_sc['overall_score']:.3f}</b></div>
<div class="metric"><span>Score Gap</span><br><b>{abs(improvement):.1f}%</b></div>
<p><b>Winner:</b> {comparison_notes(a_sc, b_sc)['winner']}</p>
<p><b>Production recommendation:</b> {html.escape(comparison_notes(a_sc, b_sc)['recommendation'])}</p>
</div>

<div class="card">
<h2>Raw Evaluation Data</h2>
<table>
<thead><tr><th>#</th><th>Scenario</th><th>Strategy</th><th>Fact Recall</th><th>Tone</th><th>Quality</th><th>Overall</th></tr></thead>
<tbody>{table_rows}</tbody>
</table>
</div>
</body>
</html>"""


def generate_report_text(a_sc: dict, b_sc: dict, improvement: float, model_label: str) -> str:
    notes = comparison_notes(a_sc, b_sc)
    return f"""SHAHZADA EMAIL GENERATION ASSISTANT - COMPARATIVE ANALYSIS REPORT
{'=' * 76}
Generated : {dt.datetime.now().strftime('%B %d, %Y at %H:%M')}
Runtime   : Selected API provider ({model_label})
Scenarios : {len(SCENARIOS)}

PROJECT ALIGNMENT
{'=' * 76}
The assistant uses the three required inputs: Intent, Key Facts, and Tone.
The evaluation uses 10 scenarios, each with a human reference email.
The comparison uses the same scenarios and the same three custom metrics for both strategies.

ADVANCED PROMPT ENGINEERING
{'=' * 76}
{ADVANCED_PROMPT_TECHNIQUE_DECLARATION}

PROMPT TEMPLATE USED
{'=' * 76}
{ADVANCED_PROMPT_TEMPLATE_FOR_REPORT}

METRIC DEFINITIONS
{'=' * 76}
1. Fact Recall Score
   Hybrid automated metric. Each required fact is converted into meaningful keywords.
   The scorer also handles common paraphrases and exact numbers so valid wording
   such as "reduced costs" can still match "saved money".

2. Tone Accuracy Score
   Judge-based metric. A judge model scores tone fit from 0 to 10 based on
   vocabulary, formality, emotional register, and consistency with the requested tone.

3. Professional Quality and Format Score
   Hybrid metric. A judge model scores grammar, clarity, conciseness, and professional
   polish. Automated checks verify subject line, greeting, body length, sign-off, and
   absence of internal notes.

STRATEGIES COMPARED
{'=' * 76}
Strategy A - Advanced:
  - Role-playing as a senior corporate communications specialist
  - Few-shot examples
  - private structured planning before final email writing

Strategy B - Basic:
  - Simple direct prompt with no examples and no structured planning

RESULTS SUMMARY
{'=' * 76}
                         Fact Recall   Tone Accuracy   Quality/Format   Overall
Strategy A - Advanced      {a_sc['m1_fact_recall']:.3f}          {a_sc['m2_tone_accuracy']:.3f}           {a_sc['m3_professional_quality']:.3f}          {a_sc['overall_score']:.3f}
Strategy B - Basic         {b_sc['m1_fact_recall']:.3f}          {b_sc['m2_tone_accuracy']:.3f}           {b_sc['m3_professional_quality']:.3f}          {b_sc['overall_score']:.3f}

Winner: {notes['winner']}
Score gap: {abs(improvement):.1f}%

COMPARATIVE ANALYSIS
{'=' * 76}
1. Which model/strategy performed better?
   {notes['winner']} performed better according to the three custom metrics in this run.

2. Biggest failure mode of the lower-performing model/strategy?
   {notes['failure']}

3. Production recommendation
   {notes['recommendation']}

LIMITATION NOTE
{'=' * 76}
Metric scores are designed for this task and combine automated checks with judge-based scoring.
They are useful for comparison, but a final human review is still recommended before sending
high-impact business emails.

OUTPUT FILES
{'=' * 76}
- evaluation_results.csv: raw scores for all 10 scenarios and all 3 metrics
- evaluation_results.json: structured results, metric definitions, and metadata
- analysis_report.txt: this comparative analysis
- final_report.md: Markdown version suitable for PDF/Google Doc conversion
- report.html: browser-friendly visual report
- final_report.pdf: polished PDF report
"""


def _para(text: str) -> str:
    return html.escape(str(text or "")).replace("\n", "<br/>")


def write_optional_pdf(report_text: str, path: Path, rows: list[dict] | None = None, a_sc: dict | None = None, b_sc: dict | None = None, improvement: float = 0.0, model_label: str = "Selected API Provider") -> None:
    """Create a polished, color PDF report. Falls back to plain PDF if advanced layout fails."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    except Exception:
        return

    rows = rows or []
    a_sc = a_sc or {"m1_fact_recall":0, "m2_tone_accuracy":0, "m3_professional_quality":0, "overall_score":0}
    b_sc = b_sc or {"m1_fact_recall":0, "m2_tone_accuracy":0, "m3_professional_quality":0, "overall_score":0}

    styles = getSampleStyleSheet()
    title = ParagraphStyle('TitleCustom', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=22, leading=26, textColor=colors.HexColor('#1b4332'), spaceAfter=8)
    h1 = ParagraphStyle('H1Custom', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=colors.HexColor('#2d6a4f'), spaceBefore=10, spaceAfter=6)
    h2 = ParagraphStyle('H2Custom', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=colors.HexColor('#1b4332'), spaceBefore=6, spaceAfter=4)
    body = ParagraphStyle('BodyCustom', parent=styles['BodyText'], fontName='Helvetica', fontSize=8.5, leading=11.5, textColor=colors.HexColor('#1f2933'), spaceAfter=5)
    small = ParagraphStyle('SmallCustom', parent=styles['BodyText'], fontName='Helvetica', fontSize=7, leading=9, textColor=colors.HexColor('#344e41'))
    small_white = ParagraphStyle('SmallWhite', parent=styles['BodyText'], fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=colors.white)
    code = ParagraphStyle('CodeCustom', parent=styles['Code'], fontName='Courier', fontSize=6.6, leading=8.2, textColor=colors.HexColor('#263238'))

    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=14*mm, leftMargin=14*mm, topMargin=13*mm, bottomMargin=13*mm)
    story = []
    story.append(Paragraph('Shahzada Email Generation Assistant', title))
    story.append(Paragraph('Final Evaluation Report - Email Generation Assistant Candidate Assessment', body))
    story.append(Paragraph(f'Generated: {dt.datetime.now().strftime("%B %d, %Y at %H:%M")} | Runtime: {html.escape(model_label)} | Scenarios: {len(SCENARIOS)}', small))
    story.append(Spacer(1, 7))

    # Summary cards as table
    summary = [
        [Paragraph('<b>Strategy A</b><br/>Advanced Prompt', body), Paragraph(f'<b>{a_sc["overall_score"]:.3f}</b><br/>Overall', body), Paragraph(f'Fact {a_sc["m1_fact_recall"]:.3f}<br/>Tone {a_sc["m2_tone_accuracy"]:.3f}<br/>Quality {a_sc["m3_professional_quality"]:.3f}', small)],
        [Paragraph('<b>Strategy B</b><br/>Basic Baseline', body), Paragraph(f'<b>{b_sc["overall_score"]:.3f}</b><br/>Overall', body), Paragraph(f'Fact {b_sc["m1_fact_recall"]:.3f}<br/>Tone {b_sc["m2_tone_accuracy"]:.3f}<br/>Quality {b_sc["m3_professional_quality"]:.3f}', small)],
    ]
    table = Table(summary, colWidths=[63*mm, 38*mm, 62*mm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#d8f3dc')),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#eef6ff')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#95d5b2')),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor('#b7e4c7')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 8), ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
    ]))
    story.append(table)
    story.append(Spacer(1, 7))

    story.append(Paragraph('1. Project Alignment', h1))
    story.append(Paragraph('The assistant accepts the three required inputs: Intent, Key Facts, and Tone. The evaluation uses 10 unique scenarios, each with a human reference email, and compares the same scenarios across two prompting strategies.', body))

    story.append(Paragraph('2. Advanced Prompt Engineering', h1))
    story.append(Paragraph('Declared method: <b>Role-Playing + Few-Shot Examples + Private Structured Planning</b>. Strategy A assigns a senior communications role, uses examples for structure and style calibration, silently checks facts/tone/format, and returns only the final email.', body))

    story.append(Paragraph('3. Custom Metrics', h1))
    metric_data = [
        [Paragraph('Metric', small_white), Paragraph('Definition and Logic', small_white)],
        [Paragraph('Fact Recall Score', small), Paragraph('Automated keyword and synonym matching checks whether each required key fact appears in the generated email. A fact is counted when at least 55% of meaningful keywords, equivalent paraphrases, or exact numeric details are present.', small)],
        [Paragraph('Tone Accuracy Score', small), Paragraph('Judge-based tone scoring from 0-10, normalized to 0-1. It checks whether the style matches the requested tone.', small)],
        [Paragraph('Professional Quality and Format Score', small), Paragraph('Hybrid metric combining grammar, clarity, conciseness, professional polish, and format checks for subject, greeting, body length, sign-off, and no internal notes.', small)],
    ]
    mt = Table(metric_data, colWidths=[47*mm, 116*mm])
    mt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2d6a4f')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f7fff9')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#95d5b2')),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#c7e9d0')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(mt)

    story.append(Paragraph('4. Strategy Comparison and Recommendation', h1))
    notes = comparison_notes(a_sc, b_sc)
    story.append(Paragraph(f'<b>Winner:</b> {notes["winner"]}. <b>Failure mode:</b> {notes["failure"]} <b>Production recommendation:</b> {notes["recommendation"]}', body))

    story.append(PageBreak())
    story.append(Paragraph('5. Raw Evaluation Data', h1))
    data = [[Paragraph('#', small_white), Paragraph('Scenario', small_white), Paragraph('Strategy', small_white), Paragraph('Fact', small_white), Paragraph('Tone', small_white), Paragraph('Quality', small_white), Paragraph('Overall', small_white)]]
    for r in rows:
        data.append([
            Paragraph(str(r['scenario_id']), small),
            Paragraph(_para(r['scenario_name']), small),
            Paragraph(_para(r['strategy']), small),
            Paragraph(f"{r['m1_fact_recall']:.3f}", small),
            Paragraph(f"{r['m2_tone_accuracy']:.3f}", small),
            Paragraph(f"{r['m3_professional_quality']:.3f}", small),
            Paragraph(f"{r['overall_score']:.3f}", small),
        ])
    rt = Table(data, colWidths=[10*mm, 52*mm, 29*mm, 17*mm, 17*mm, 21*mm, 17*mm], repeatRows=1)
    rt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1b4332')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f6fff8')]),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#95d5b2')),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#d8f3dc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(rt)

    story.append(PageBreak())
    story.append(Paragraph('6. Prompt Template Used', h1))
    story.append(Paragraph(_para(ADVANCED_PROMPT_TEMPLATE_FOR_REPORT[:3900]), code))

    story.append(Paragraph('7. Test Scenario Set', h1))
    scen_data = [[Paragraph('#', small_white), Paragraph('Intent', small_white), Paragraph('Key Facts', small_white), Paragraph('Tone', small_white)]]
    for s in SCENARIOS:
        scen_data.append([
            Paragraph(str(s['id']), small),
            Paragraph(_para(s['intent']), small),
            Paragraph(_para(s['key_facts']), small),
            Paragraph(_para(s['tone']), small),
        ])
    stbl = Table(scen_data, colWidths=[9*mm, 48*mm, 72*mm, 34*mm], repeatRows=1)
    stbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2d6a4f')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f7fff9')]),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#95d5b2')),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#d8f3dc')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(stbl)
    doc.build(story)


def run_evaluation() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    settings = get_settings(
        provider=os.getenv("LLM_PROVIDER", "cohere"),
        model=os.getenv("LLM_MODEL") or None,
        api_key=None,
        base_url=os.getenv("LLM_BASE_URL") or None,
    )
    model_label = f"{settings.spec.label} / {settings.resolved_model}"

    csv_rows: list[dict] = []
    detailed: list[dict] = []

    print("=" * 76)
    print("  SHAHZADA EMAIL GENERATION ASSISTANT - EVALUATION")
    print("=" * 76)
    print(f"Provider : {settings.spec.label}")
    print(f"Model    : {settings.resolved_model}")
    print(f"Scenarios: {len(SCENARIOS)}")
    print("=" * 76)

    for scenario in SCENARIOS:
        print(f"\n[{scenario['id']:02d}/{len(SCENARIOS)}] {scenario['name']}")

        res_a = generate_email_advanced(
            scenario["intent"], scenario["key_facts"], scenario["tone"],
            provider=settings.provider, model=settings.resolved_model,
            api_key=settings.api_key, base_url=settings.resolved_base_url,
            verify=False,
        )
        ev_a = evaluate_email_complete(
            res_a["email"], scenario["key_facts"], scenario["tone"], scenario.get("reference_email", ""),
            provider=settings.provider, model=settings.resolved_model,
            api_key=settings.api_key, base_url=settings.resolved_base_url,
        )

        res_b = generate_email_basic(
            scenario["intent"], scenario["key_facts"], scenario["tone"],
            provider=settings.provider, model=settings.resolved_model,
            api_key=settings.api_key, base_url=settings.resolved_base_url,
            verify=False,
        )
        ev_b = evaluate_email_complete(
            res_b["email"], scenario["key_facts"], scenario["tone"], scenario.get("reference_email", ""),
            provider=settings.provider, model=settings.resolved_model,
            api_key=settings.api_key, base_url=settings.resolved_base_url,
        )

        detailed.append({
            "scenario": scenario,
            "strategy_a": {"generation": res_a, "evaluation": ev_a},
            "strategy_b": {"generation": res_b, "evaluation": ev_b},
        })

        for label, res, ev in [("A - Advanced", res_a, ev_a), ("B - Basic", res_b, ev_b)]:
            row = {
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "intent": scenario["intent"][:140],
                "key_facts": scenario["key_facts"].replace("\n", " | ")[:260],
                "human_reference_preview": scenario.get("reference_email", "")[:260].replace("\n", " "),
                "tone": scenario["tone"],
                "strategy": label,
                "m1_fact_recall": ev["metric_1_fact_recall"]["score"],
                "m2_tone_accuracy": ev["metric_2_tone_accuracy"]["score"],
                "m3_professional_quality": ev["metric_3_professional_quality"]["score"],
                "overall_score": ev["overall_score"],
                "email_preview": res["email"][:220].replace("\n", " "),
            }
            csv_rows.append(row)
            print(f"  {label:<13} overall={row['overall_score']:.3f}")

    a_rows = [r for r in csv_rows if r["strategy"] == "A - Advanced"]
    b_rows = [r for r in csv_rows if r["strategy"] == "B - Basic"]
    a_sc = strategy_summary(a_rows)
    b_sc = strategy_summary(b_rows)
    improvement = ((a_sc["overall_score"] - b_sc["overall_score"]) / b_sc["overall_score"] * 100) if b_sc["overall_score"] else 0.0

    fieldnames = [
        "scenario_id", "scenario_name", "intent", "key_facts", "human_reference_preview", "tone", "strategy",
        "m1_fact_recall", "m2_tone_accuracy", "m3_professional_quality",
        "overall_score", "email_preview",
    ]
    csv_path = OUTPUT_DIR / "evaluation_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)
        writer.writerow({})
        writer.writerow({"scenario_id": "AVG", "scenario_name": "OVERALL AVERAGE", "strategy": "A - Advanced", **a_sc})
        writer.writerow({"scenario_id": "AVG", "scenario_name": "OVERALL AVERAGE", "strategy": "B - Basic", **b_sc})

    metadata = {
        "generated_at": dt.datetime.now().isoformat(),
        "provider": settings.spec.label,
        "model": settings.resolved_model,
        "total_scenarios": len(SCENARIOS),
    }
    json_payload = {
        "metadata": metadata,
        "prompt_engineering": {
            "technique_declaration": ADVANCED_PROMPT_TECHNIQUE_DECLARATION,
            "prompt_template": ADVANCED_PROMPT_TEMPLATE_FOR_REPORT,
        },
        "metric_definitions": {
            "metric_1_fact_recall": "Automated keyword matching with 60% threshold for each required fact.",
            "metric_2_tone_accuracy": "Judge-based tone fit score from 0 to 10, normalised to 0-1.",
            "metric_3_professional_quality": "Grammar/clarity/conciseness/polish score plus automated format checks.",
        },
        "strategies": {
            "A": {"name": "Advanced", "techniques": ["Role-playing", "Few-shot examples", "private planning"]},
            "B": {"name": "Basic", "techniques": ["Simple direct prompt"]},
        },
        "summary": {
            "strategy_a": a_sc,
            "strategy_b": b_sc,
            "winner": "A" if a_sc["overall_score"] >= b_sc["overall_score"] else "B",
            "improvement_pct": round(improvement, 1),
        },
        "detailed_results": detailed,
    }
    (OUTPUT_DIR / "evaluation_results.json").write_text(json.dumps(json_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    report = generate_report_text(a_sc, b_sc, improvement, model_label)
    (OUTPUT_DIR / "analysis_report.txt").write_text(report, encoding="utf-8")
    (OUTPUT_DIR / "final_report.md").write_text(report, encoding="utf-8")
    (OUTPUT_DIR / "report.html").write_text(
        generate_html_report(csv_rows, a_sc, b_sc, improvement, dt.datetime.now().strftime("%B %d, %Y %H:%M"), model_label),
        encoding="utf-8",
    )
    write_optional_pdf(report, OUTPUT_DIR / "final_report.pdf", csv_rows, a_sc, b_sc, improvement, model_label)

    print("\n" + "=" * 76)
    print("  EVALUATION COMPLETE")
    print("=" * 76)
    print(f"Fact Recall       A={a_sc['m1_fact_recall']:.3f}  B={b_sc['m1_fact_recall']:.3f}")
    print(f"Tone Accuracy     A={a_sc['m2_tone_accuracy']:.3f}  B={b_sc['m2_tone_accuracy']:.3f}")
    print(f"Quality/Format    A={a_sc['m3_professional_quality']:.3f}  B={b_sc['m3_professional_quality']:.3f}")
    print(f"Overall           A={a_sc['overall_score']:.3f}  B={b_sc['overall_score']:.3f}")
    print(f"Winner            {'A - Advanced' if a_sc['overall_score'] >= b_sc['overall_score'] else 'B - Basic'}")
    print(f"Reports saved to  {OUTPUT_DIR}")


if __name__ == "__main__":
    run_evaluation()
