import streamlit as st
import json
import re
from groq import Groq
import PyPDF2
import io

st.set_page_config(
    page_title="CV Screener",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%232980d9' stroke-width='2'><path d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/><polyline points='14 2 14 8 20 8'/><line x1='16' y1='13' x2='8' y2='13'/><line x1='16' y1='17' x2='8' y2='17'/></svg>",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/dist/tabler-icons.min.css">

<style>
:root {
    --b900: #060f1e;
    --b800: #0b1f3a;
    --b700: #0f3460;
    --b600: #1455a0;
    --b500: #1a6ec8;
    --b400: #3b8ee8;
    --b300: #7bb8f5;
    --b200: #b8d9fa;
    --b100: #daeeff;
    --b050: #f0f7ff;
    --s900: #0d1117;
    --s800: #1c2333;
    --s700: #2d3748;
    --s600: #4a5568;
    --s500: #718096;
    --s400: #a0aec0;
    --s300: #cbd5e0;
    --s200: #e2e8f0;
    --s100: #f7f8fa;
    --s050: #fafbfc;
    --g700: #166534;
    --g500: #22c55e;
    --g100: #dcfce7;
    --r700: #991b1b;
    --r500: #ef4444;
    --r100: #fee2e2;
    --a700: #92400e;
    --a500: #f59e0b;
    --a100: #fef3c7;
    --rad-s: 8px;
    --rad-m: 12px;
    --rad-l: 18px;
    --rad-xl: 24px;
    --rad-2xl: 32px;
}

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background: var(--s050) !important;
    color: var(--s900) !important;
}

/* === SIDEBAR === */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--b800) 0%, var(--b900) 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
    min-width: 280px !important;
}
section[data-testid="stSidebar"] > div { padding: 0 !important; }
section[data-testid="stSidebar"] * { font-family: 'Plus Jakarta Sans', sans-serif !important; }

section[data-testid="stSidebar"] .stTextInput > label { display: none !important; }
section[data-testid="stSidebar"] .stTextInput input {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: white !important;
    border-radius: var(--rad-m) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
    padding: 10px 14px !important;
    letter-spacing: 0.05em !important;
}
section[data-testid="stSidebar"] .stTextInput input::placeholder { color: rgba(255,255,255,0.25) !important; }
section[data-testid="stSidebar"] .stTextInput input:focus {
    border-color: var(--b400) !important;
    box-shadow: 0 0 0 3px rgba(59,142,232,0.2) !important;
    outline: none !important;
}
section[data-testid="stSidebar"] .stSuccess > div {
    background: rgba(34,197,94,0.12) !important;
    border: 1px solid rgba(34,197,94,0.25) !important;
    color: #86efac !important;
    border-radius: var(--rad-m) !important;
    font-size: 13px !important;
}
section[data-testid="stSidebar"] .stWarning > div {
    background: rgba(245,158,11,0.12) !important;
    border: 1px solid rgba(245,158,11,0.25) !important;
    color: #fcd34d !important;
    border-radius: var(--rad-m) !important;
    font-size: 13px !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] div {
    color: inherit !important;
}

/* === LAYOUT === */
.block-container {
    padding: 2rem 2.5rem 4rem !important;
    max-width: 1180px !important;
}

/* === FILE UPLOADER === */
[data-testid="stFileUploader"] {
    background: white !important;
    border: 1.5px dashed var(--b200) !important;
    border-radius: var(--rad-l) !important;
    transition: border-color 0.2s, background 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--b400) !important;
    background: var(--b050) !important;
}
[data-testid="stFileUploader"] label { display: none !important; }
[data-testid="stFileUploaderDropzone"] button span { display: none !important; }
[data-testid="stFileUploaderDropzone"] button::before {
    content: "Browse file";
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 13px;
    font-weight: 500;
}
[data-testid="stFileUploaderDropzone"] { padding: 0.75rem 1rem !important; }
[data-testid="stFileUploaderDropzoneInstructions"] span {
    font-size: 13px !important;
    color: var(--s500) !important;
}

/* === TEXTAREA === */
.stTextArea textarea {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 14px !important;
    border: 1.5px solid var(--s200) !important;
    border-radius: var(--rad-m) !important;
    background: white !important;
    color: var(--s900) !important;
    line-height: 1.65 !important;
    padding: 12px 14px !important;
    resize: vertical !important;
    transition: border-color 0.18s, box-shadow 0.18s !important;
}
.stTextArea textarea:focus {
    border-color: var(--b500) !important;
    box-shadow: 0 0 0 3px rgba(26,110,200,0.1) !important;
    outline: none !important;
}
.stTextArea textarea::placeholder { color: var(--s400) !important; }
.stTextArea > label { display: none !important; }

/* === BUTTON === */
.stButton > button {
    background: var(--b600) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--rad-m) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    height: 52px !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 2px 8px rgba(20,85,160,0.3) !important;
    transition: all 0.18s !important;
}
.stButton > button:hover {
    background: var(--b700) !important;
    box-shadow: 0 6px 20px rgba(20,85,160,0.4) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* === SPINNER === */
.stSpinner > div { border-top-color: var(--b500) !important; }

/* === HEADINGS === */
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: var(--s900) !important;
}

/* === ERROR === */
.stAlert { border-radius: var(--rad-m) !important; }

/* ==================== CUSTOM UI ==================== */

.sb-inner {
    padding: 28px 24px;
    display: flex;
    flex-direction: column;
    gap: 0;
    height: 100%;
}
.sb-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 32px;
}
.sb-brand-icon {
    width: 40px; height: 40px;
    background: linear-gradient(135deg, var(--b500), var(--b400));
    border-radius: var(--rad-m);
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 12px rgba(26,110,200,0.4);
}
.sb-brand-icon i { font-size: 20px; color: white; }
.sb-brand-name { font-size: 17px; font-weight: 700; color: white; letter-spacing: -0.01em; }
.sb-brand-tag { font-size: 11px; color: rgba(255,255,255,0.35); font-weight: 400; }

.sb-section { margin-bottom: 28px; }
.sb-section-title {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: rgba(255,255,255,0.3);
    margin-bottom: 12px;
}
.sb-key-label {
    font-size: 13px;
    color: rgba(255,255,255,0.6);
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.sb-key-label i { font-size: 14px; color: var(--b300); }

.sb-info-list { display: flex; flex-direction: column; gap: 2px; }
.sb-info-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 9px 12px;
    border-radius: var(--rad-s);
    transition: background 0.15s;
}
.sb-info-item:hover { background: rgba(255,255,255,0.05); }
.sb-info-item i { font-size: 16px; color: var(--b300); width: 18px; flex-shrink: 0; }
.sb-info-item span { font-size: 13px; color: rgba(255,255,255,0.65); }
.sb-info-item a { font-size: 13px; color: var(--b300); text-decoration: none; }
.sb-info-item a:hover { color: white; text-decoration: underline; }

.sb-divider {
    height: 1px;
    background: rgba(255,255,255,0.07);
    margin: 4px 0 24px 0;
}

.sb-footer {
    margin-top: auto;
    padding-top: 24px;
    border-top: 1px solid rgba(255,255,255,0.07);
}
.sb-footer p {
    font-size: 11px;
    color: rgba(255,255,255,0.2);
    line-height: 1.6;
    margin: 0;
}

/* PAGE HEADER */
.ph-wrap {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 2.5rem;
    padding-bottom: 1.75rem;
    border-bottom: 1px solid var(--s200);
}
.ph-left { display: flex; align-items: center; gap: 16px; }
.ph-icon {
    width: 52px; height: 52px;
    background: linear-gradient(135deg, var(--b600), var(--b500));
    border-radius: var(--rad-l);
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 16px rgba(26,110,200,0.3);
    flex-shrink: 0;
}
.ph-icon i { font-size: 24px; color: white; }
.ph-title { font-size: 24px; font-weight: 700; color: var(--s900); margin: 0 0 4px; letter-spacing: -0.02em; }
.ph-sub { font-size: 14px; color: var(--s500); margin: 0; line-height: 1.5; }
.ph-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--b050); border: 1px solid var(--b200);
    color: var(--b600); font-size: 12px; font-weight: 600;
    padding: 6px 14px; border-radius: 999px;
}
.ph-badge i { font-size: 13px; }

/* INPUT PANEL */
.panel {
    background: white;
    border: 1px solid var(--s200);
    border-radius: var(--rad-xl);
    padding: 1.5rem;
    box-shadow: 0 1px 4px rgba(13,17,23,0.04), 0 4px 16px rgba(13,17,23,0.03);
    height: 100%;
}
.panel-head {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 1.25rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid var(--s100);
}
.panel-head-icon {
    width: 32px; height: 32px;
    background: var(--b050);
    border: 1px solid var(--b100);
    border-radius: var(--rad-s);
    display: flex; align-items: center; justify-content: center;
}
.panel-head-icon i { font-size: 16px; color: var(--b600); }
.panel-head-title { font-size: 14px; font-weight: 600; color: var(--s800); }
.panel-head-sub { font-size: 12px; color: var(--s400); margin-top: 1px; }
.panel-divider { height: 1px; background: var(--s100); margin: 1rem 0; }
.paste-label {
    font-size: 12px; font-weight: 600; color: var(--s500);
    text-transform: uppercase; letter-spacing: 0.06em;
    margin-bottom: 6px;
}

/* ANALYZE BUTTON AREA */
.btn-area {
    background: white;
    border: 1px solid var(--s200);
    border-radius: var(--rad-xl);
    padding: 1.25rem 1.5rem;
    margin: 1.25rem 0;
    display: flex;
    align-items: center;
    gap: 1rem;
    box-shadow: 0 1px 4px rgba(13,17,23,0.04);
}
.btn-area-text { flex: 1; }
.btn-area-text p { font-size: 13px; color: var(--s500); margin: 0; line-height: 1.5; }
.btn-area-text strong { color: var(--s700); }

/* RESULTS */
.score-hero {
    background: white;
    border: 1px solid var(--s200);
    border-radius: var(--rad-2xl);
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 24px rgba(13,17,23,0.07);
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    gap: 2.5rem;
}
.score-hero::after {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 260px; height: 100%;
    background: linear-gradient(135deg, transparent 30%, var(--b050) 100%);
    pointer-events: none;
}
.score-hero-accent {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.score-hero-accent.high { background: linear-gradient(90deg, var(--g700), var(--g500)); }
.score-hero-accent.mid  { background: linear-gradient(90deg, var(--a700), var(--a500)); }
.score-hero-accent.low  { background: linear-gradient(90deg, var(--r700), var(--r500)); }

.ring-outer {
    position: relative;
    width: 110px; height: 110px;
    flex-shrink: 0;
}
.ring-outer svg { width: 110px; height: 110px; transform: rotate(-90deg); }
.ring-bg { fill: none; stroke: var(--s100); stroke-width: 9; }
.ring-fill { fill: none; stroke-width: 9; stroke-linecap: round; }
.ring-fill.high { stroke: var(--g500); }
.ring-fill.mid  { stroke: var(--a500); }
.ring-fill.low  { stroke: var(--r500); }
.ring-center {
    position: absolute; top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
}
.ring-num { font-size: 26px; font-weight: 700; line-height: 1; letter-spacing: -0.02em; }
.ring-num.high { color: var(--g700); }
.ring-num.mid  { color: var(--a700); }
.ring-num.low  { color: var(--r700); }
.ring-sub { font-size: 11px; color: var(--s400); margin-top: 2px; }

.score-info { flex: 1; min-width: 0; }
.score-badge-pill {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 12px; font-weight: 600;
    padding: 5px 14px; border-radius: 999px;
    margin-bottom: 12px;
    letter-spacing: 0.01em;
}
.score-badge-pill.high { background: var(--g100); color: var(--g700); border: 1px solid #bbf7d0; }
.score-badge-pill.mid  { background: var(--a100); color: var(--a700); border: 1px solid #fde68a; }
.score-badge-pill.low  { background: var(--r100); color: var(--r700); border: 1px solid #fecaca; }
.score-badge-pill i { font-size: 13px; }
.score-verdict { font-size: 22px; font-weight: 700; color: var(--s900); margin-bottom: 8px; letter-spacing: -0.02em; }
.score-summary { font-size: 14px; color: var(--s600); line-height: 1.65; max-width: 560px; }

/* INPUT COLUMN CARDS */
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlockBorderWrapper"] > [data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div:first-child {
    background: white;
    border: 1px solid var(--s200);
    border-radius: var(--rad-xl);
    padding: 1.5rem !important;
    box-shadow: 0 1px 4px rgba(13,17,23,0.04), 0 4px 16px rgba(13,17,23,0.03);
}
.col-panel-head {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 1.25rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid var(--s100);
}
.panel-head-icon {
    width: 32px; height: 32px;
    background: var(--b050); border: 1px solid var(--b100);
    border-radius: var(--rad-s);
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.panel-head-icon i { font-size: 16px; color: var(--b600); }
.panel-head-title { font-size: 14px; font-weight: 600; color: var(--s800); }
.panel-head-sub { font-size: 12px; color: var(--s400); margin-top: 1px; }
.paste-label {
    font-size: 11px; font-weight: 700; color: var(--s400);
    text-transform: uppercase; letter-spacing: 0.08em;
    margin: 10px 0 6px;
}

/* RESULT CARDS */
.res-card {
    background: white;
    border: 1px solid var(--s200);
    border-radius: var(--rad-xl);
    padding: 1.5rem;
    box-shadow: 0 1px 4px rgba(13,17,23,0.04);
    margin-bottom: 1.25rem;
}
.res-card-head {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 1.25rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid var(--s100);
}
.res-card-head-icon {
    width: 34px; height: 34px;
    border-radius: var(--rad-s);
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.res-card-head-icon.green { background: var(--g100); }
.res-card-head-icon.red   { background: var(--r100); }
.res-card-head-icon.blue  { background: var(--b050); border: 1px solid var(--b100); }
.res-card-head-icon i { font-size: 17px; }
.res-card-head-icon.green i { color: var(--g700); }
.res-card-head-icon.red   i { color: var(--r700); }
.res-card-head-icon.blue  i { color: var(--b600); }
.res-card-head-title { font-size: 14px; font-weight: 600; }
.res-card-head-title.green { color: var(--g700); }
.res-card-head-title.red   { color: var(--r700); }
.res-card-head-title.blue  { color: var(--b700); }
.res-card-head-count {
    margin-left: auto;
    font-size: 11px; font-weight: 600;
    padding: 3px 10px; border-radius: 999px;
}
.res-card-head-count.green { background: var(--g100); color: var(--g700); }
.res-card-head-count.red   { background: var(--r100); color: var(--r700); }
.res-card-head-count.blue  { background: var(--b050); color: var(--b600); border: 1px solid var(--b100); }

.tag-cloud { display: flex; flex-wrap: wrap; gap: 7px; }
.chip {
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 13px; font-weight: 500;
    padding: 6px 13px; border-radius: 999px;
    line-height: 1;
}
.chip i { font-size: 11px; }
.chip.match   { background: var(--g100); color: var(--g700); border: 1px solid #bbf7d0; }
.chip.missing { background: var(--r100); color: var(--r700); border: 1px solid #fecaca; }

.tip-row {
    display: flex; align-items: flex-start; gap: 14px;
    padding: 13px 0;
    border-bottom: 1px solid var(--s100);
}
.tip-row:last-child { border-bottom: none; padding-bottom: 0; }
.tip-row:first-child { padding-top: 0; }
.tip-idx {
    width: 26px; height: 26px;
    background: var(--b050); border: 1px solid var(--b100);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 11px; font-weight: 700; color: var(--b600);
    flex-shrink: 0; margin-top: 1px;
}
.tip-body { font-size: 14px; color: var(--s700); line-height: 1.65; }

.str-item {
    display: flex; align-items: flex-start; gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid var(--s100);
}
.str-item:last-child { border-bottom: none; padding-bottom: 0; }
.str-item:first-child { padding-top: 0; }
.str-dot {
    width: 8px; height: 8px;
    background: var(--b500); border-radius: 50%;
    flex-shrink: 0; margin-top: 6px;
}
.str-text { font-size: 14px; color: var(--s700); line-height: 1.65; }

/* RESULTS GRID */
.results-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.25rem; margin-bottom: 1.25rem; }

@media (max-width: 800px) {
    .results-grid { grid-template-columns: 1fr; }
    .score-hero { flex-direction: column; gap: 1.5rem; }
    .ph-wrap { flex-direction: column; gap: 1rem; }
}
</style>
""", unsafe_allow_html=True)


# ---- HELPERS ----

def clean_text(text):
    replacements = {
        "’": "'", "‘": "'", "“": '"', "”": '"',
        "–": "-", "—": "-", "…": "...", " ": " ",
        "•": "-", "é": "e", "ä": "a", "ö": "o",
        "å": "a", "Ä": "A", "Ö": "O", "Å": "A",
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text.encode("ascii", errors="ignore").decode("ascii").strip()


def extract_text_from_pdf(file_bytes):
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return clean_text(text)


def extract_text_from_file(uploaded_file):
    if uploaded_file is None:
        return ""
    if uploaded_file.name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file.read())
    raw = uploaded_file.read().decode("utf-8", errors="ignore")
    return clean_text(raw)


def analyze_cv(api_key, cv_text, job_text):
    client = Groq(api_key=api_key.strip())   # .strip() fixes hidden whitespace 401 errors

    prompt = f"""You are an expert recruiter and career coach. Analyze the CV against the job description carefully.

Respond ONLY with a valid JSON object. No markdown, no backticks, no explanation outside the JSON.

JSON structure:
{{
  "score": <integer 0-100 representing match percentage>,
  "verdict": <short verdict string, max 6 words>,
  "summary": <one clear sentence overall assessment>,
  "matched_skills": [<list of skills the candidate has that the job wants, max 10 strings>],
  "missing_skills": [<list of required skills missing or weak in the CV, max 8 strings>],
  "improvements": [<3 to 5 specific actionable strings to improve the application>],
  "strengths": [<2 to 3 strongest points from the CV for this role>]
}}

CV:
{cv_text[:4000]}

Job description:
{job_text[:2500]}"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=900
    )
    raw = response.choices[0].message.content or ""
    cleaned = re.sub(r"```json|```", "", raw).strip()
    return json.loads(cleaned)


def tier(score):
    if score >= 70: return "high"
    if score >= 40: return "mid"
    return "low"

def tier_label(score):
    t = tier(score)
    return {"high": "Strong Match", "mid": "Partial Match", "low": "Weak Match"}[t]

def tier_icon(score):
    t = tier(score)
    return {"high": "ti-circle-check", "mid": "ti-alert-triangle", "low": "ti-circle-x"}[t]

def ring_html(score):
    t = tier(score)
    r = 46
    circ = 2 * 3.14159265 * r
    fill = circ * score / 100
    offset = circ - fill
    return f"""
<div class="ring-outer">
  <svg viewBox="0 0 110 110" xmlns="http://www.w3.org/2000/svg">
    <circle class="ring-bg" cx="55" cy="55" r="{r}"/>
    <circle class="ring-fill {t}" cx="55" cy="55" r="{r}"
      stroke-dasharray="{circ:.2f}" stroke-dashoffset="{offset:.2f}"/>
  </svg>
  <div class="ring-center">
    <div class="ring-num {t}">{score}</div>
    <div class="ring-sub">out of 100</div>
  </div>
</div>"""

def chips(items, cls, icon):
    return '<div class="tag-cloud">' + "".join(
        f'<span class="chip {cls}"><i class="ti {icon}"></i>{s}</span>' for s in items
    ) + "</div>"

def tips_rows(items):
    return "".join(
        f'<div class="tip-row"><div class="tip-idx">{i+1}</div><div class="tip-body">{t}</div></div>'
        for i, t in enumerate(items)
    )

def str_rows(items):
    return "".join(
        f'<div class="str-item"><div class="str-dot"></div><div class="str-text">{s}</div></div>'
        for s in items
    )


# ---- SIDEBAR ----
with st.sidebar:
    st.markdown("""
    <div class="sb-inner">
      <div class="sb-brand">
        <div class="sb-brand-icon"><i class="ti ti-file-cv"></i></div>
        <div>
          <div class="sb-brand-name">CV Screener</div>
          <div class="sb-brand-tag">Powered by Groq</div>
        </div>
      </div>

      <div class="sb-section">
        <div class="sb-section-title">API Key</div>
        <div class="sb-key-label"><i class="ti ti-key"></i> Groq API Key</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    api_key = st.text_input(
        "Groq API key",
        type="password",
        placeholder="gsk_...",
        label_visibility="collapsed",
        key="api_key_input"
    )

    if api_key and api_key.strip().startswith("gsk_"):
        st.success("Key connected")
    elif api_key:
        st.warning("Keys usually start with gsk_")

    st.markdown("""
    <div class="sb-divider"></div>
    <div class="sb-section">
      <div class="sb-section-title">Details</div>
      <div class="sb-info-list">
        <div class="sb-info-item">
          <i class="ti ti-cpu"></i>
          <span>llama-3.1-8b-instant</span>
        </div>
        <div class="sb-info-item">
          <i class="ti ti-coin-off"></i>
          <span>Free via Groq</span>
        </div>
        <div class="sb-info-item">
          <i class="ti ti-file-type-pdf"></i>
          <span>PDF, TXT, MD supported</span>
        </div>
        <div class="sb-info-item">
          <i class="ti ti-external-link"></i>
          <a href="https://console.groq.com" target="_blank">Get your free API key</a>
        </div>
      </div>
    </div>
    <div class="sb-footer">
      <p>Built as a portfolio project using Streamlit and Groq LLM inference.</p>
    </div>
    """, unsafe_allow_html=True)


# ---- MAIN ----
st.markdown("""
<div class="ph-wrap">
  <div class="ph-left">
    <div class="ph-icon"><i class="ti ti-file-search"></i></div>
    <div>
      <h1 class="ph-title">AI CV Screener</h1>
      <p class="ph-sub">Upload your CV and paste a job description.<br>Get an instant match score, skill gaps, and improvement tips.</p>
    </div>
  </div>
  <div class="ph-badge"><i class="ti ti-bolt"></i> Groq &middot; Free</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
    <div class="col-panel-head">
      <div class="panel-head-icon"><i class="ti ti-id-badge-2"></i></div>
      <div>
        <div class="panel-head-title">CV / Resume</div>
        <div class="panel-head-sub">Upload a file or paste text below</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    cv_file = st.file_uploader(
        "Upload CV file",
        type=["pdf", "txt", "md"],
        label_visibility="collapsed"
    )
    st.markdown('<div class="paste-label">Or paste text below</div>', unsafe_allow_html=True)
    cv_text_input = st.text_area(
        "CV paste",
        height=220,
        placeholder="Paste your CV text here if you do not have a file...",
        label_visibility="collapsed"
    )

with col2:
    st.markdown("""
    <div class="col-panel-head">
      <div class="panel-head-icon"><i class="ti ti-briefcase"></i></div>
      <div>
        <div class="panel-head-title">Job Description</div>
        <div class="panel-head-sub">Paste the full job posting</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    job_text_input = st.text_area(
        "Job description",
        height=360,
        placeholder="Paste the complete job description here...",
        label_visibility="collapsed"
    )

st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)
analyze_clicked = st.button(
    "Analyze Match",
    type="primary",
    use_container_width=True
)

if analyze_clicked:
    cv_text = extract_text_from_file(cv_file) if cv_file else cv_text_input.strip()
    job_text = job_text_input.strip()

    if not api_key:
        st.error("Please enter your Groq API key in the sidebar.")
    elif not cv_text:
        st.error("Please upload a file or paste your CV text.")
    elif not job_text:
        st.error("Please paste the job description.")
    else:
        with st.spinner("Analyzing with Groq..."):
            try:
                result = analyze_cv(api_key, cv_text, job_text)

                score     = result.get("score", 0)
                verdict   = result.get("verdict", "Analysis complete")
                summary   = result.get("summary", "")
                matched   = result.get("matched_skills", [])
                missing   = result.get("missing_skills", [])
                improve   = result.get("improvements", [])
                strengths = result.get("strengths", [])
                t         = tier(score)

                st.markdown("<br>", unsafe_allow_html=True)

                # Score hero
                st.markdown(f"""
                <div class="score-hero">
                  <div class="score-hero-accent {t}"></div>
                  {ring_html(score)}
                  <div class="score-info">
                    <div class="score-badge-pill {t}">
                      <i class="ti {tier_icon(score)}"></i> {tier_label(score)}
                    </div>
                    <div class="score-verdict">{verdict}</div>
                    <div class="score-summary">{summary}</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Skills grid
                st.markdown('<div class="results-grid">', unsafe_allow_html=True)

                if matched:
                    st.markdown(f"""
                    <div class="res-card">
                      <div class="res-card-head">
                        <div class="res-card-head-icon green"><i class="ti ti-circle-check"></i></div>
                        <span class="res-card-head-title green">Skills you have</span>
                        <span class="res-card-head-count green">{len(matched)}</span>
                      </div>
                      {chips(matched, "match", "ti-check")}
                    </div>
                    """, unsafe_allow_html=True)

                if missing:
                    st.markdown(f"""
                    <div class="res-card">
                      <div class="res-card-head">
                        <div class="res-card-head-icon red"><i class="ti ti-alert-circle"></i></div>
                        <span class="res-card-head-title red">Skills to add</span>
                        <span class="res-card-head-count red">{len(missing)}</span>
                      </div>
                      {chips(missing, "missing", "ti-x")}
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown('</div>', unsafe_allow_html=True)

                # Strengths + Tips
                col_a, col_b = st.columns(2, gap="large")

                with col_a:
                    if strengths:
                        st.markdown(f"""
                        <div class="res-card">
                          <div class="res-card-head">
                            <div class="res-card-head-icon blue"><i class="ti ti-star"></i></div>
                            <span class="res-card-head-title blue">Your strongest points</span>
                            <span class="res-card-head-count blue">{len(strengths)}</span>
                          </div>
                          {str_rows(strengths)}
                        </div>
                        """, unsafe_allow_html=True)

                with col_b:
                    if improve:
                        st.markdown(f"""
                        <div class="res-card">
                          <div class="res-card-head">
                            <div class="res-card-head-icon blue"><i class="ti ti-bulb"></i></div>
                            <span class="res-card-head-title blue">How to improve</span>
                            <span class="res-card-head-count blue">{len(improve)}</span>
                          </div>
                          {tips_rows(improve)}
                        </div>
                        """, unsafe_allow_html=True)

            except json.JSONDecodeError:
                st.error("The model returned an unexpected format. Try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
