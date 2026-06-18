"""
Shahzada Email Generation Assistant - Professional Edition
==========================================================
Universal professional email generator with flexible API support.
Dark botanical theme · Works for any profession · Any industry · Any purpose

Writing method               : guided professional structure with example-based calibration
Evaluation                   : 3 custom quality metrics
Comparison                   : Strategy A (guided) vs Strategy B (basic)
"""

import os
import sys
import time
import json
import datetime
import re
from pathlib import Path

APP_DIR    = Path(__file__).resolve().parent
PROJ_ROOT  = APP_DIR.parent
sys.path.insert(0, str(PROJ_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJ_ROOT / ".env")

import streamlit as st

# ── Page config (must be FIRST Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Shahzada Email Generation Assistant",
    page_icon="✉",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core.email_generator import (
    generate_email_advanced,
    generate_email_basic,
    generate_email_creative,
    estimate_tokens,
)
from core.evaluator import (
    metric_1_fact_recall,
    metric_2_tone_accuracy,
    metric_3_professional_quality,
)
from core.llm_client import (
    PROVIDER_SPECS,
    api_key_status,
    get_settings,
    provider_key_from_label,
    provider_labels,
    provider_model_options,
)

# ── Constants ─────────────────────────────────────────────────────────────────

TONE_OPTIONS = {
    "Direct and persuasive"                 : "Short, sharp, value-focused outreach with a clear call to action",
    "Brainstorming and slightly manipulative": "Internal idea pitch that frames the benefit strongly, without false claims",
    "Urgent and FOMO (Fear of missing out)" : "Time-sensitive pitch showing opportunity loss and market pressure",
    "Professional but slightly stressed"    : "Clear blocker explanation with controlled urgency",
    "Frustrated and urgent"                 : "Strong complaint with immediate action demand, but still usable for business",
    "Polite but strict"                     : "Clear boundary-setting without unnecessary apology",
    "Apologetic and friendly"               : "Warm apology, clear fix, and goodwill gesture",
    "Respectful and seeking help"           : "Humble request for help from a senior person",
    "Happy and casual"                      : "Positive team update in a relaxed professional voice",
    "Confident and logical"                 : "Evidence-based argument using achievement and value",
    "Formal and professional"               : "Standard corporate communication for official messages",
    "Urgent but polite"                     : "Time-sensitive request that stays respectful and controlled",
    "Empathetic and apologetic"             : "Warm apology that acknowledges the problem and offers a fix",
    "Persuasive and professional"           : "Business proposal style with clear value and a strong next step",
    "Informative and neutral"               : "Clear announcement or update without emotional pressure",
    "Firm but respectful"                   : "Clear boundary or request without sounding rude",
    "Custom..."                             : "Describe your own tone below",
}

STRATEGIES = {
    "A": {
        "label"      : "Advanced Professional (Recommended)",
        "short"      : "Advanced",
        "techniques" : ["Role-played professional writer", "Few-shot examples", "Private quality plan"],
        "desc"       : "A declared advanced prompt method for best quality: professional role, examples, and private planning.",
        "color"      : "#52b788",
    },
    "B": {
        "label"      : "Basic Baseline (Comparison)",
        "short"      : "Basic",
        "techniques" : ["Simple direct prompt"],
        "desc"       : "Minimal prompt used as a baseline for assessment comparison.",
        "color"      : "#778da9",
    },
    "C": {
        "label"      : "Creative Marketing Style",
        "short"      : "Creative",
        "techniques" : ["Recipient benefit", "Action-oriented CTA", "Polished copy"],
        "desc"       : "Optimised for marketing, announcements, and persuasive outreach. Uses vivid language and a strong call to action.",
        "color"      : "#d4a850",
    },
}

TEMPLATES = [
    {
        "icon"   : "📋",
        "label"  : "Follow-up",
        "intent" : "Follow up after a meeting or application to ask about the next steps",
        "facts"  : "- Meeting/application date: [Date]\n- Person you met/applied to: [Name & Title]\n- Company or organisation: [Name]\n- What was discussed or applied for: [Brief description]\n- Your key strength or point to reinforce: [One sentence]",
        "tone"   : "Formal and professional",
    },
    {
        "icon"   : "⏰",
        "label"  : "Deadline extension",
        "intent" : "Request an extension on a deadline for a project, assignment, or submission",
        "facts"  : "- Current deadline: [Date]\n- New requested deadline: [Date]\n- Reason for the delay: [Brief honest reason]\n- Progress completed so far: [Percentage or description]\n- Commitment: Deliver high-quality work by the new date",
        "tone"   : "Urgent but polite",
    },
    {
        "icon"   : "🙏",
        "label"  : "Apology",
        "intent" : "Apologise for an error, delay, or service issue and propose a resolution",
        "facts"  : "- Recipient name: [Name]\n- What went wrong: [Clear description]\n- When it happened: [Date]\n- How it affected the recipient: [Brief impact]\n- How you will resolve it: [Concrete solution]",
        "tone"   : "Empathetic and apologetic",
    },
    {
        "icon"   : "🤝",
        "label"  : "Partnership proposal",
        "intent" : "Propose a business collaboration or strategic partnership",
        "facts"  : "- Your name and organisation: [Details]\n- Target partner organisation: [Name]\n- Proposed collaboration type: [What you are proposing]\n- Mutual benefit: [What both sides gain]\n- Proposed next step: [Meeting, call, or proposal document]",
        "tone"   : "Persuasive and professional",
    },
    {
        "icon"   : "📣",
        "label"  : "Announcement",
        "intent" : "Announce a new product launch, policy change, or important company update",
        "facts"  : "- What is being announced: [Clear description]\n- Effective date: [Date]\n- Who is affected: [Audience description]\n- Key benefit or change: [Most important point]\n- Where to find more information: [Link or contact]",
        "tone"   : "Informative and neutral",
    },
    {
        "icon"   : "💰",
        "label"  : "Payment reminder",
        "intent" : "Send a professional reminder for an overdue invoice or payment",
        "facts"  : "- Recipient company: [Name]\n- Invoice number: [Invoice #]\n- Amount owed: [Amount with currency]\n- Original due date: [Date]\n- Days overdue: [Number]\n- Preferred resolution: Immediate payment or payment plan discussion",
        "tone"   : "Firm but respectful",
    },
]

METRIC_DESCRIPTIONS = {
    "Fact Recall"         : "% of your key facts that appear in the generated email",
    "Tone Accuracy"       : "How well the email tone matches what you requested",
    "Professional Quality": "Grammar, clarity, conciseness, professional polish, and email format",
}

# ── Session state helpers ─────────────────────────────────────────────────────

def init_session():
    defaults = {
        "history"          : [],
        "provider_config"  : {},
        "quality_verify"   : False,
        "total_generated"  : 0,
        "last_result"      : None,
        "last_eval"        : None,
        "eval_requested"   : False,
        "tmpl_intent"      : "",
        "tmpl_facts"       : "",
        "tmpl_tone"        : "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def save_to_history(intent: str, tone: str, strategy: str,
                    subject: str, email: str) -> None:
    entry = {
        "n"       : st.session_state.total_generated + 1,
        "time"    : datetime.datetime.now().strftime("%H:%M"),
        "intent"  : (intent[:48] + "…") if len(intent) > 48 else intent,
        "tone"    : tone,
        "strategy": strategy,
        "subject" : subject,
        "email"   : email,
        "preview" : (email[:100] + "…") if len(email) > 100 else email,
    }
    st.session_state.history.insert(0, entry)
    st.session_state.history = st.session_state.history[:25]
    st.session_state.total_generated += 1


# ── Botanical dark theme CSS ──────────────────────────────────────────────────

# Subtle gray-green botanical SVG pattern (trees, leaves, ferns) for background.
# All shapes use very low opacity so they barely show on the black background.
_BOT = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='560' height='560'>"
    "<path d='M90 560 L90 360 L74 250 L58 140' stroke='%23607060' stroke-width='3.5' fill='none' stroke-opacity='0.3'/>"
    "<path d='M90 360 L152 278 L195 195' stroke='%23607060' stroke-width='2.5' fill='none' stroke-opacity='0.22'/>"
    "<path d='M90 430 L38 355 L12 275' stroke='%23607060' stroke-width='2.5' fill='none' stroke-opacity='0.18'/>"
    "<path d='M90 310 L135 250 L168 192' stroke='%23607060' stroke-width='2' fill='none' stroke-opacity='0.15'/>"
    "<path d='M90 480 L55 418 M152 278 L166 248 M90 390 L62 350' stroke='%23607060' stroke-width='1.5' fill='none' stroke-opacity='0.12'/>"
    "<ellipse cx='57' cy='135' rx='32' ry='18' fill='%23607060' opacity='0.1' transform='rotate(-22 57 135)'/>"
    "<ellipse cx='198' cy='190' rx='28' ry='16' fill='%23607060' opacity='0.08' transform='rotate(14 198 190)'/>"
    "<ellipse cx='170' cy='186' rx='24' ry='14' fill='%23607060' opacity='0.07' transform='rotate(-8 170 186)'/>"
    "<ellipse cx='10' cy='270' rx='22' ry='13' fill='%23607060' opacity='0.07'/>"
    "<ellipse cx='134' cy='246' rx='20' ry='11' fill='%23607060' opacity='0.07' transform='rotate(-18 134 246)'/>"
    "<path d='M470 560 L470 420 L455 340' stroke='%23607060' stroke-width='2.5' fill='none' stroke-opacity='0.16'/>"
    "<path d='M470 460 L518 390 L548 335' stroke='%23607060' stroke-width='2' fill='none' stroke-opacity='0.13'/>"
    "<path d='M470 500 L425 438 M470 440 L500 396' stroke='%23607060' stroke-width='1.8' fill='none' stroke-opacity='0.12'/>"
    "<ellipse cx='524' cy='330' rx='22' ry='13' fill='%23607060' opacity='0.08' transform='rotate(26 524 330)'/>"
    "<ellipse cx='457' cy='338' rx='20' ry='12' fill='%23607060' opacity='0.07' transform='rotate(-13 457 338)'/>"
    "<ellipse cx='423' cy='436' rx='18' ry='11' fill='%23607060' opacity='0.06'/>"
    "<path d='M530 560 Q542 532 522 520 Q538 506 518 500' stroke='%23607060' stroke-width='1.5' fill='none' stroke-opacity='0.2'/>"
    "<path d='M546 560 Q560 526 540 514 Q556 498 534 492' stroke='%23607060' stroke-width='1.5' fill='none' stroke-opacity='0.17'/>"
    "<path d='M190 560 Q184 534 200 514 Q190 498 205 478' stroke='%23607060' stroke-width='1.5' fill='none' stroke-opacity='0.14'/>"
    "<path d='M206 560 Q200 530 216 508 Q206 492 222 470' stroke='%23607060' stroke-width='1.5' fill='none' stroke-opacity='0.12'/>"
    "<ellipse cx='305' cy='52' rx='20' ry='11' fill='%23607060' opacity='0.05' transform='rotate(28 305 52)'/>"
    "<ellipse cx='352' cy='26' rx='16' ry='9' fill='%23607060' opacity='0.04' transform='rotate(-14 352 26)'/>"
    "<ellipse cx='268' cy='38' rx='18' ry='10' fill='%23607060' opacity='0.04' transform='rotate(10 268 38)'/>"
    "<path d='M328 0 Q368 38 312 76 Q392 54 338 110' stroke='%23607060' stroke-width='1' fill='none' stroke-opacity='0.07'/>"
    "</svg>"
)

def inject_css() -> None:
    """Inject dark botanical theme CSS into the Streamlit app."""
    st.markdown(f"""
<style>
/* ── Root theme variables ──────────────────────────────────────── */
:root {{
    --dk:   #07100a;
    --dk2:  #0d180f;
    --card: rgba(13,22,14,0.92);
    --inp:  rgba(8,14,9,0.88);
    --acc:  #52b788;
    --acd:  #2d6a4f;
    --acl:  #74d9a6;
    --acg:  rgba(82,183,136,0.11);
    --tx:   #d6eedd;
    --txs:  #7aaa84;
    --txm:  #3e5e44;
    --brd:  rgba(82,183,136,0.13);
    --brd2: rgba(82,183,136,0.28);
    --rd:   #e07070;
    --am:   #d4a850;
}}

/* ── Dark background with subtle botanical pattern ─────────────── */
.stApp {{
    background-color: var(--dk);
    background-image: url("data:image/svg+xml,{_BOT}");
    background-size: 560px 560px;
    background-repeat: repeat;
}}
[data-testid="stAppViewContainer"] > .main {{ background: transparent; }}

/* ── Sidebar ───────────────────────────────────────────────────── */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg,#0b190d 0%,#07100a 100%) !important;
    border-right: 1px solid var(--brd) !important;
}}
[data-testid="stSidebar"] * {{ color: var(--tx) !important; }}

/* ── General text ──────────────────────────────────────────────── */
body,p,span,label,div,h1,h2,h3,h4,h5 {{ color: var(--tx); }}
.stMarkdown p, .stMarkdown li {{ color: var(--tx); line-height: 1.75; }}

/* ── Block container ───────────────────────────────────────────── */
.block-container {{ background: transparent; max-width: 1200px; padding-top:1.4rem; }}

/* ── Header card ───────────────────────────────────────────────── */
.hdr {{
    background: linear-gradient(135deg,rgba(14,24,15,0.97) 0%,rgba(7,16,10,0.99) 100%);
    border: 1px solid var(--brd); border-radius: 16px;
    padding: 24px 30px; margin-bottom: 22px; position: relative; overflow: hidden;
}}
.hdr::before {{
    content:''; position:absolute; top:0;left:0;right:0;bottom:0;
    background: radial-gradient(ellipse at 15% 50%,rgba(82,183,136,0.07) 0%,transparent 65%);
    pointer-events: none;
}}
.hdr-title {{ font-size:2rem;font-weight:700;color:var(--tx);letter-spacing:-0.02em;margin:0;line-height:1.2; }}
.hdr-sub   {{ font-size:0.87rem;color:var(--txs);margin-top:5px; }}
.hdr-tags  {{ display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px;margin-top:12px; }}
.tag {{
    display:inline-flex;align-items:center;justify-content:center;gap:4px;font-size:11px;font-weight:600;
    padding:4px 8px;border-radius:20px;letter-spacing:0.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
}}
.tag-g {{ background:rgba(82,183,136,0.11);color:var(--acc);border:1px solid rgba(82,183,136,0.22); }}
.tag-b {{ background:rgba(90,150,220,0.09);color:#78b4e0;border:1px solid rgba(90,150,220,0.18); }}

/* ── Section labels ────────────────────────────────────────────── */
.slabel {{
    font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;
    color:var(--txm);margin-bottom:9px;margin-top:18px;
}}

/* ── Cards ─────────────────────────────────────────────────────── */
.card {{
    background:var(--card);border:1px solid var(--brd);
    border-radius:12px;padding:16px 18px;margin-bottom:12px;
    backdrop-filter:blur(6px);
}}
.card:hover {{ border-color: var(--brd2); }}

/* ── Template buttons ──────────────────────────────────────────── */
.stButton>button {{
    background: rgba(11,18,12,0.82) !important;
    border: 1px solid var(--brd) !important;
    color: var(--txs) !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    transition: all 0.15s !important;
}}
.stButton>button:hover {{
    border-color: var(--brd2) !important;
    background: rgba(82,183,136,0.07) !important;
    color: var(--tx) !important;
}}

/* ── Primary generate button ───────────────────────────────────── */
.stButton>button[kind="primary"] {{
    background: linear-gradient(135deg,var(--acd) 0%,#1a3d2b 100%) !important;
    border: 1px solid var(--acd) !important;
    color: var(--tx) !important;
    font-size: 15px !important; font-weight: 600 !important;
    padding: 14px !important; border-radius: 10px !important;
    letter-spacing: 0.02em !important;
}}
.stButton>button[kind="primary"]:hover {{
    background: linear-gradient(135deg,#3a8a68 0%,var(--acd) 100%) !important;
    border-color: var(--acc) !important;
    box-shadow: 0 4px 18px rgba(82,183,136,0.2) !important;
    transform: translateY(-1px) !important;
}}

/* ── Inputs ────────────────────────────────────────────────────── */
.stTextInput>div>div>input,
.stTextArea>div>div>textarea {{
    background: var(--inp) !important;
    border: 1px solid var(--brd) !important;
    border-radius: 8px !important;
    color: var(--tx) !important;
    font-size: 14px !important;
}}
.stTextInput>div>div>input:focus,
.stTextArea>div>div>textarea:focus {{
    border-color: var(--brd2) !important;
    box-shadow: 0 0 0 3px var(--acg) !important;
}}
.stTextInput>div>div>input::placeholder,
.stTextArea>div>div>textarea::placeholder {{ color: #789a80 !important; opacity: 1 !important; }}

/* ── Selectbox ─────────────────────────────────────────────────── */
.stSelectbox>div>div>div {{
    background: var(--inp) !important;
    border: 1px solid var(--brd) !important;
    border-radius: 8px !important;
    color: var(--tx) !important;
}}
.stSelectbox label, .stTextInput label, .stTextArea label {{
    color: var(--txs) !important; font-size: 13px !important;
}}

/* ── Radio ─────────────────────────────────────────────────────── */
.stRadio label {{ color: var(--txs) !important; font-size: 13px !important; }}

/* ── Metric cards ──────────────────────────────────────────────── */
.mc-row {{ display:flex;gap:9px;margin:12px 0; }}
.mc {{
    flex:1;background:rgba(9,15,10,0.92);
    border:1px solid var(--brd);border-radius:10px;
    padding:11px 13px;text-align:center;
}}
.mc-val {{ font-size:21px;font-weight:700;color:var(--acc);font-variant-numeric:tabular-nums; }}
.mc-lbl {{ font-size:11px;color:var(--txm);text-transform:uppercase;letter-spacing:0.05em;margin-top:1px; }}
.mc-bar {{ width:100%;height:3px;background:rgba(82,183,136,0.1);border-radius:2px;margin-top:7px; }}
.mc-fill {{ height:100%;background:var(--acc);border-radius:2px; }}

/* ── Email output box ──────────────────────────────────────────── */
.email-box {{
    background: rgba(7,12,8,0.96);
    border: 1px solid var(--brd2);
    border-radius: 12px;
    padding: 24px 28px;
    font-family: Georgia,'Times New Roman',serif;
    font-size: 14px; line-height: 1.82;
    color: #c2dcc4;
    white-space: pre-wrap; word-break: break-word;
    max-height: 460px; overflow-y: auto; margin: 10px 0;
}}
.email-box::-webkit-scrollbar {{ width:5px; }}
.email-box::-webkit-scrollbar-track {{ background:rgba(0,0,0,0.2);border-radius:3px; }}
.email-box::-webkit-scrollbar-thumb {{ background:var(--acd);border-radius:3px; }}

/* ── Subject pill ──────────────────────────────────────────────── */
.subj-pill {{
    display:inline-block;
    background:rgba(82,183,136,0.09);
    border:1px solid rgba(82,183,136,0.22);
    border-radius:6px;padding:5px 13px;
    font-size:13px;font-weight:500;color:var(--acc);
    margin:7px 0 3px;word-break:break-word;max-width:100%;
}}

/* ── Info / warning strips ─────────────────────────────────────── */
.strip-ok  {{ background:rgba(82,183,136,0.09);border:1px solid rgba(82,183,136,0.22);border-radius:7px;padding:7px 13px;font-size:12px;color:var(--acc);margin-top:4px; }}
.strip-warn{{ background:rgba(212,168,80,0.09);border:1px solid rgba(212,168,80,0.22);border-radius:7px;padding:7px 13px;font-size:12px;color:var(--am);margin-top:4px; }}

/* ── Word count ────────────────────────────────────────────────── */
.wc {{ font-size:11px;color:var(--txm);text-align:right;margin-top:3px; }}

/* ── Expander ──────────────────────────────────────────────────── */
.stExpander {{
    background:rgba(9,15,10,0.75) !important;
    border:1px solid var(--brd) !important;
    border-radius:10px !important;
}}
.stExpander details summary {{ color:var(--txs) !important;font-size:13px !important; }}

/* ── Footer ────────────────────────────────────────────────────── */
.footer {{
    text-align:center;color:var(--txm);font-size:12px;
    padding:14px 0 6px;border-top:1px solid var(--brd);margin-top:22px;
}}

/* ── Misc overrides ────────────────────────────────────────────── */
hr {{ border-color: var(--brd) !important; margin: 18px 0 !important; }}
.stSpinner>div>div {{ border-top-color: var(--acc) !important; }}
[data-testid="stMetricValue"] {{ color:var(--acc) !important;font-size:1.5rem !important; }}
[data-testid="stMetricLabel"] {{ color:var(--txm) !important;font-size:12px !important; }}
.stDeployButton,footer,header {{ display:none !important; }}
#MainMenu {{ visibility:hidden; }}

@media (max-width: 1050px) {{
    .hdr-tags {{ grid-template-columns: repeat(3, minmax(0,1fr)); }}
}}
@media (max-width: 700px) {{
    .hdr-tags {{ grid-template-columns: repeat(2, minmax(0,1fr)); }}
    .hdr-title {{ font-size:1.55rem; }}
}}
</style>
""", unsafe_allow_html=True)


# ── Utility helpers ───────────────────────────────────────────────────────────

def word_count(text: str) -> int:
    return len(text.split()) if text.strip() else 0


def safe_html(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def score_color(score: float) -> str:
    if score >= 0.80:
        return "#52b788"
    if score >= 0.60:
        return "#d4a850"
    return "#e07070"


def pct(score: float) -> str:
    return f"{score * 100:.0f}%"


def bar_html(score: float) -> str:
    color = score_color(score)
    return (
        f'<div class="mc-bar">'
        f'<div class="mc-fill" style="width:{score*100:.0f}%;background:{color}"></div>'
        f'</div>'
    )


def metric_card_html(value: str, label: str, score: float) -> str:
    color = score_color(score)
    return (
        f'<div class="mc">'
        f'<div class="mc-val" style="color:{color}">{value}</div>'
        f'<div class="mc-lbl">{label}</div>'
        f'{bar_html(score)}'
        f'</div>'
    )



def read_local_env() -> dict:
    """Read the local .env file without exposing it outside this computer."""
    env_path = PROJ_ROOT / ".env"
    data = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip()
    return data


def write_local_env(updates: dict) -> None:
    """Update .env while keeping existing provider keys."""
    data = read_local_env()
    data.update({k: v for k, v in updates.items() if v is not None})
    ordered = [
        "LLM_PROVIDER", "LLM_MODEL", "LLM_BASE_URL",
        "COHERE_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "GOOGLE_API_KEY",
        "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_COMPATIBLE_API_KEY",
        "DEVELOPER_LINKEDIN_URL",
    ]
    lines = ["# Local API settings. Do not upload this file.\n"]
    for key in ordered:
        lines.append(f"{key}={data.get(key, '')}\n")
    for key in sorted(set(data) - set(ordered)):
        lines.append(f"{key}={data.get(key, '')}\n")
    (PROJ_ROOT / ".env").write_text("".join(lines), encoding="utf-8")
    for key, value in data.items():
        os.environ[key] = value


def mask_key(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 10:
        return "saved key"
    return value[:4] + "..." + value[-4:]

# ── Sidebar ───────────────────────────────────────────────────────────────────

def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("""
<div style="padding:8px 0 16px">
  <div style="font-size:19px;font-weight:700;color:#d6eedd;letter-spacing:-0.01em">✉ Shahzada Email Assistant</div>
  <div style="font-size:11px;color:#3e5e44;margin-top:3px">Professional · Intelligent · Universal</div>
</div>
""", unsafe_allow_html=True)

        st.markdown('<div class="slabel">API Configuration</div>', unsafe_allow_html=True)

        saved_env = read_local_env()
        labels = provider_labels()
        saved_provider = saved_env.get("LLM_PROVIDER", "cohere")
        saved_label = PROVIDER_SPECS.get(saved_provider, PROVIDER_SPECS["cohere"]).label
        default_index = labels.index(saved_label) if saved_label in labels else 0

        label = st.selectbox(
            "API Provider",
            labels,
            index=default_index,
            help="Select the provider. Then paste only that provider's key below.",
        )
        provider_key = provider_key_from_label(label)
        spec = PROVIDER_SPECS[provider_key]

        model_options = provider_model_options(provider_key)
        saved_model = saved_env.get("LLM_MODEL", spec.default_model) if saved_provider == provider_key else spec.default_model
        if saved_model and saved_model not in model_options:
            model_options = [saved_model] + model_options

        if provider_key == "custom":
            model_input = st.text_input(
                "Model",
                value=saved_model or spec.default_model,
                help="For a company/private API, type the model ID provided by that company.",
            )
        else:
            model_input = st.selectbox(
                "Model",
                model_options,
                index=model_options.index(saved_model) if saved_model in model_options else 0,
                help="No typing needed. Choose one model from the selected provider.",
            )

        saved_key = saved_env.get(spec.key_env, "")
        show_key = st.checkbox(
            "Show key while typing",
            value=False,
            help="Only turn this on on your own computer. Keep it off during screenshots.",
        )
        api_input = st.text_input(
            f"{spec.label} API Key",
            value=saved_key,
            type="default" if show_key else "password",
            placeholder=spec.key_placeholder,
            help=spec.help_text,
            key=f"api_key_{provider_key}",
        )
        if saved_key:
            st.caption(f"Saved local key found for {spec.label}: {mask_key(saved_key)}")

        base_url = spec.base_url or ""
        if provider_key == "custom":
            base_url = st.text_input(
                "HTTPS Base URL",
                value=saved_env.get("LLM_BASE_URL", ""),
                placeholder="https://api.example.com/v1",
                help="Must be an OpenAI-compatible HTTPS endpoint ending before /chat/completions.",
            )

        settings = get_settings(provider=provider_key, model=model_input, api_key=api_input, base_url=base_url)
        st.session_state.provider_config = {
            "provider": settings.provider,
            "model": settings.resolved_model,
            "api_key": settings.api_key,
            "base_url": settings.resolved_base_url,
        }
        status = api_key_status(settings)
        if status in {"session", "env"}:
            st.markdown('<div class="strip-ok">✓ Key ready for selected provider</div>', unsafe_allow_html=True)
            if st.button("Save selected provider, model, and key for evaluation", use_container_width=True):
                write_local_env({
                    "LLM_PROVIDER": settings.provider,
                    "LLM_MODEL": settings.resolved_model,
                    "LLM_BASE_URL": settings.resolved_base_url,
                    settings.spec.key_env: settings.api_key or saved_key,
                    "DEVELOPER_LINKEDIN_URL": os.getenv("DEVELOPER_LINKEDIN_URL", saved_env.get("DEVELOPER_LINKEDIN_URL", "")),
                })
                st.success("Saved locally in .env. Evaluation will use this provider and model.")
        else:
            st.markdown('<div class="strip-warn">⚠ Select provider, choose model, then paste only the matching API key</div>', unsafe_allow_html=True)

        st.session_state.quality_verify = st.checkbox(
            "Extra verification pass (slower)",
            value=st.session_state.get("quality_verify", False),
            help="Runs an extra LLM check and repair step. Keep off for fastest replies; turn on for final/high-stakes emails.",
        )

        st.markdown("---")
        st.markdown('<div class="slabel">Professional Writing Method</div>', unsafe_allow_html=True)

        with st.expander("🧭 Role-Played Professional Context"):
            st.markdown("The advanced mode assigns the writer a senior corporate communications role so the email stays business-ready and audience-aware.")

        with st.expander("📝 Few-Shot Example Structure"):
            st.markdown("Two reference examples guide subject lines, paragraph structure, fact inclusion, and tone control.")

        with st.expander("✅ Private Structured Planning"):
            st.markdown("The system silently checks intent, recipient expectations, required facts, tone, structure, and final polish. Only the final email is shown.")

        st.markdown("---")
        st.markdown('<div class="slabel">Evaluation Metrics</div>', unsafe_allow_html=True)
        for name, desc in METRIC_DESCRIPTIONS.items():
            st.caption(f"**{name}** — {desc}")

        st.markdown("---")
        count = st.session_state.get("total_generated", 0)
        st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
            padding:9px 12px;background:rgba(9,15,10,0.7);
            border:1px solid rgba(82,183,136,0.12);border-radius:8px">
  <span style="font-size:12px;color:#3e5e44">Emails generated this session</span>
  <span style="font-size:20px;font-weight:700;color:#52b788">{count}</span>
</div>
""", unsafe_allow_html=True)

        with st.expander("🕘 History & Style Memory", expanded=False):
            if st.session_state.history:
                for item in st.session_state.history[:10]:
                    st.caption(f"#{item['n']} {item['time']} · {item['strategy']} · {item['tone']}")
                    if item["subject"]:
                        st.caption(f"Subject: {item['subject']}")
                    st.text_area("", value=item["email"], height=110,
                                 key=f"h_{item['n']}", label_visibility="collapsed")
            else:
                st.caption("Generated emails will appear here and help the next email follow your preferred style.")

        st.markdown("---")
        with st.expander("👨‍💻 Developer"):
            linkedin_url = os.getenv("DEVELOPER_LINKEDIN_URL", "").strip()
            st.markdown("**Shahzada**")
            st.caption("Professional Developer · ML Engineer · Deep Learning Engineer · Cyber Security Engineer")
            if linkedin_url:
                st.markdown(f"[LinkedIn Profile]({linkedin_url})")
            else:
                st.caption("Add DEVELOPER_LINKEDIN_URL in .env to show the LinkedIn profile link.")

# ── Header ────────────────────────────────────────────────────────────────────

def render_header() -> None:
    provider_cfg = st.session_state.get("provider_config", {})
    st.markdown(f"""
<div class="hdr">
  <div class="hdr-title">✉ Shahzada Email Generation Assistant</div>
  <div class="hdr-sub">
    Turn rough notes into clean business emails in seconds
  </div>
  <div class="hdr-tags">
    <span class="tag tag-g">Fast Drafting</span>
    <span class="tag tag-g">Keeps Key Details</span>
    <span class="tag tag-g">Any Tone</span>
    <span class="tag tag-b">Copy-Ready Email</span>
    <span class="tag tag-b">Built-in Report</span>
    <span class="tag tag-b">Secure Key Setup</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Templates ─────────────────────────────────────────────────────────────────

def render_templates() -> None:
    st.markdown('<div class="slabel">Quick Templates — click to auto-fill</div>', unsafe_allow_html=True)
    cols = st.columns(len(TEMPLATES))
    for i, tmpl in enumerate(TEMPLATES):
        with cols[i]:
            if st.button(
                f"{tmpl['icon']} {tmpl['label']}",
                key=f"tmpl_{i}",
                use_container_width=True,
            ):
                st.session_state.tmpl_intent = tmpl["intent"]
                st.session_state.tmpl_facts  = tmpl["facts"]
                st.session_state.tmpl_tone   = tmpl["tone"]
                st.rerun()


# ── Input form ────────────────────────────────────────────────────────────────

def render_form() -> tuple[str, str, str, str]:
    """Render the email input form. Returns (intent, key_facts, tone, strategy_key)."""

    pop_intent = st.session_state.pop("tmpl_intent", "")
    pop_facts  = st.session_state.pop("tmpl_facts",  "")
    pop_tone   = st.session_state.pop("tmpl_tone",   "")

    st.markdown('<div class="slabel">Email Details</div>', unsafe_allow_html=True)
    left, right = st.columns([3, 2])

    with left:
        intent = st.text_input(
            "📌 Intent — What do you want this email to accomplish?",
            value=pop_intent,
            placeholder="e.g., Request a refund for a damaged item received last Tuesday",
            help="Describe the goal of the email in one sentence.",
        )

        key_facts = st.text_area(
            "📋 Key Facts — Everything that must appear in the email",
            value=pop_facts,
            placeholder=(
                "- Your name: [Name]\n"
                "- Recipient name/company: [Name]\n"
                "- Key dates, amounts, or reference numbers\n"
                "- The specific action you want the recipient to take\n"
                "- Any deadlines or important context"
            ),
            height=132,
            help="Every bullet here will be woven into the email. The more specific, the better.",
        )
        wc = word_count(key_facts)
        st.markdown(
            f'<div class="wc">{wc} words &nbsp;·&nbsp; {len(key_facts)} characters</div>',
            unsafe_allow_html=True,
        )

    with right:
        tone_keys = list(TONE_OPTIONS.keys())
        default_idx = tone_keys.index(pop_tone) if pop_tone in tone_keys else 0

        st.markdown('<div class="slabel" style="margin-top:0">Tone</div>', unsafe_allow_html=True)
        tone_sel = st.selectbox(
            "Tone", tone_keys,
            index=default_idx,
            label_visibility="collapsed",
        )
        if tone_sel != "Custom...":
            st.markdown(
                f'<div style="font-size:12px;color:#3e5e44;padding:4px 2px;line-height:1.5">'
                f'{TONE_OPTIONS[tone_sel]}</div>',
                unsafe_allow_html=True,
            )
            tone = tone_sel
        else:
            tone = st.text_input(
                "Describe your tone:",
                placeholder="e.g., Assertive but courteous",
            )

        st.markdown('<div class="slabel">Writing Mode</div>', unsafe_allow_html=True)
        strat_options = [v["label"] for v in STRATEGIES.values()]
        strat_sel = st.radio(
            "Writing Mode", strat_options, label_visibility="collapsed"
        )

        # Derive strategy key from label
        strategy_key = "A"
        for k, v in STRATEGIES.items():
            if v["label"] == strat_sel:
                strategy_key = k
                break

        # Keep the form compact. The selected method is documented in the report and Method Details section after generation.

    return intent, key_facts, tone, strategy_key


# ── Output rendering ──────────────────────────────────────────────────────────

def render_output(result: dict, eval_data: dict | None) -> None:
    st.markdown("---")
    st.markdown('<div class="slabel">Generated Email</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Mode",       result.get("strategy_short", "—"))
    c2.metric("Provider",   result.get("provider", "—"))
    c3.metric("Words",      word_count(result.get("email", "")))
    c4.metric("Est. tokens", result.get("token_estimate", "—"))

    if result.get("model"):
        st.caption(f"Model: {result.get('model')}")

    verification = result.get("verification") or {}
    if verification:
        if verification.get("repaired"):
            st.markdown('<div class="strip-ok">✓ Quality verification repaired and polished this email</div>', unsafe_allow_html=True)
        elif verification.get("passed"):
            st.markdown('<div class="strip-ok">✓ Quality verification passed</div>', unsafe_allow_html=True)
        elif verification.get("issues"):
            st.markdown('<div class="strip-warn">⚠ Local quality check found issues. Review before sending.</div>', unsafe_allow_html=True)

    if result.get("subject"):
        st.markdown(
            f'<div class="subj-pill">📋 Subject: {safe_html(result["subject"])}</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="email-box">{safe_html(result.get("email", ""))}</div>',
        unsafe_allow_html=True,
    )

    dl_col, ev_col, _ = st.columns([2, 2, 3])
    with dl_col:
        st.download_button(
            "⬇ Download .txt",
            data=result.get("email", ""),
            file_name=f"shahzada_email_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with ev_col:
        if st.button("📊 Run Quality Evaluation", use_container_width=True, key="ev_btn"):
            st.session_state.eval_requested = True

    if eval_data:
        render_eval_cards(eval_data)

    with st.expander("🔍 Method Details"):
        sk = result.get("strategy_key", "A")
        if sk == "A":
            st.markdown("""
| Method | Purpose |
|------|--------|
| Role-Playing | Acts as a senior corporate communications specialist. |
| Few-Shot Examples | Uses sample patterns to calibrate format, tone, and fact inclusion. |
| Private Structured Planning | Silently checks intent, audience, facts, structure, and polish before writing. |
| Optional Verification | Repairs the output when facts, tone, or format are weak. |
""")
        elif sk == "B":
            st.markdown("**Basic baseline** — direct single-turn instruction used for assessment comparison.")
        elif sk == "C":
            st.markdown("**Creative style** — persuasive professional copy with a clear call to action.")

def render_eval_cards(eval_data: dict) -> None:
    m1 = eval_data.get("metric_1_fact_recall",          {})
    m2 = eval_data.get("metric_2_tone_accuracy",         {})
    m3 = eval_data.get("metric_3_professional_quality",  {})

    s1 = m1.get("score", 0.0)
    s2 = m2.get("score", 0.0)
    s3 = m3.get("score", 0.0)
    ov = eval_data.get("overall_score", (s1 + s2 + s3) / 3.0)

    st.markdown(
        f'<div class="mc-row">'
        f'{metric_card_html(pct(s1), "Fact Recall",    s1)}'
        f'{metric_card_html(pct(s2), "Tone Accuracy",  s2)}'
        f'{metric_card_html(pct(s3), "Pro. Quality",   s3)}'
        f'{metric_card_html(pct(ov), "Overall",        ov)}'
        f'</div>',
        unsafe_allow_html=True,
    )

    notes = []
    if m2.get("reasoning"):
        notes.append(f"Tone: {m2['reasoning']}")
    if m3.get("main_weakness") and m3["main_weakness"] not in ("None", ""):
        notes.append(f"Quality: {m3['main_weakness']}")
    format_checks = m3.get("format_checks") or {}
    missing = [name.replace("_", " ") for name, ok in format_checks.items() if not ok]
    if missing:
        notes.append(f"Format checks to review: {', '.join(missing)}")
    for note in notes:
        st.caption(note)

# ── Generation logic ──────────────────────────────────────────────────────────

def run_generation(intent: str, key_facts: str, tone: str, strategy_key: str) -> None:
    with st.spinner("Writing your professional email..."):
        t0 = time.time()
        try:
            provider_cfg = st.session_state.get("provider_config", {})
            common_kwargs = {
                "provider": provider_cfg.get("provider", "anthropic"),
                "model": provider_cfg.get("model"),
                "api_key": provider_cfg.get("api_key"),
                "base_url": provider_cfg.get("base_url"),
                "history_context": st.session_state.get("history", []),
                "verify": st.session_state.get("quality_verify", True),
            }

            if strategy_key == "A":
                result = generate_email_advanced(intent, key_facts, tone, **common_kwargs)
            elif strategy_key == "B":
                result = generate_email_basic(intent, key_facts, tone, **common_kwargs)
            else:
                result = generate_email_creative(intent, key_facts, tone, **common_kwargs)

            result["strategy_key"]   = strategy_key
            result["strategy_short"] = STRATEGIES[strategy_key]["short"]
            result["tone"]           = tone
            result["token_estimate"] = str(estimate_tokens(result.get("email", "")))
            elapsed = time.time() - t0

            save_to_history(
                intent, tone, STRATEGIES[strategy_key]["short"],
                result.get("subject", ""), result.get("email", ""),
            )
            st.session_state.last_result   = result
            st.session_state.last_eval     = None
            st.session_state.eval_requested = False

            if st.session_state.get("quality_verify", False):
                st.success(f"Email generated and verified in {elapsed:.1f}s - {word_count(result['email'])} words")
            else:
                st.success(f"Email generated in {elapsed:.1f}s - {word_count(result['email'])} words")

        except ValueError as exc:
            st.error(f"❌ Configuration error: {exc}")
        except Exception as exc:
            st.error(f"❌ Generation failed: {exc}")
            st.info("Check the selected provider, model name, API key, and internet connection, then try again.")

def run_evaluation_inline(result: dict, key_facts: str, tone: str) -> None:
    with st.spinner("📊 Running 3 quality metrics…"):
        try:
            provider_cfg = st.session_state.get("provider_config", {})
            email_text = result.get("email", "")
            m1 = metric_1_fact_recall(email_text, key_facts)
            m2 = metric_2_tone_accuracy(
                email_text, tone,
                provider=provider_cfg.get("provider", "cohere"),
                model=provider_cfg.get("model"),
                api_key=provider_cfg.get("api_key"),
                base_url=provider_cfg.get("base_url"),
            )
            m3 = metric_3_professional_quality(
                email_text, "",
                provider=provider_cfg.get("provider", "cohere"),
                model=provider_cfg.get("model"),
                api_key=provider_cfg.get("api_key"),
                base_url=provider_cfg.get("base_url"),
            )
            eval_data = {
                "metric_1_fact_recall"         : m1,
                "metric_2_tone_accuracy"        : m2,
                "metric_3_professional_quality" : m3,
                "overall_score"                 : round((m1["score"] + m2["score"] + m3["score"]) / 3, 3),
            }
            st.session_state.last_eval     = eval_data
            st.session_state.eval_requested = False
        except Exception as exc:
            st.warning(f"Evaluation error: {exc}")
            st.session_state.eval_requested = False

# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    init_session()
    inject_css()
    render_sidebar()
    render_header()
    render_templates()

    st.markdown("---")
    intent, key_facts, tone, strategy_key = render_form()

    if st.button("⚡ Generate Professional Email", use_container_width=True, type="primary"):
        provider_cfg = st.session_state.get("provider_config", {})
        provider_settings = get_settings(
            provider=provider_cfg.get("provider", "cohere"),
            model=provider_cfg.get("model"),
            api_key=provider_cfg.get("api_key"),
            base_url=provider_cfg.get("base_url"),
        )
        if api_key_status(provider_settings) == "missing":
            st.error(f"❌ Please enter your {provider_settings.spec.label} API key in the sidebar.")
        elif not intent.strip():
            st.error("❌ Please describe the intent (purpose) of the email.")
        elif not key_facts.strip():
            st.error("❌ Please add at least one key fact.")
        elif not tone.strip():
            st.error("❌ Please enter a custom tone description.")
        else:
            run_generation(intent.strip(), key_facts.strip(), tone.strip(), strategy_key)

    if st.session_state.last_result:
        result = st.session_state.last_result
        if st.session_state.eval_requested and not st.session_state.last_eval:
            run_evaluation_inline(result, key_facts, tone)
        render_output(result, st.session_state.last_eval)

    st.markdown(
        '<div class="footer">Shahzada Email Generation Assistant &nbsp;·&nbsp; '
        'Developed by Shahzada &nbsp;·&nbsp; For every professional, every industry, every purpose</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
