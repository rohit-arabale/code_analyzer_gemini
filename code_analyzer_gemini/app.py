import html
import os
import re

import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

DEFAULT_MODEL = "gemini-2.5-flash"
FALLBACK_MODELS = ("gemini-2.0-flash",)


EXAMPLES = {
    "-- pick one --": "",
    "Python - Fibonacci": """\
def fibonacci(n):
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq

print(fibonacci(10))""",
    "Python - Bubble Sort": """\
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

print(bubble_sort([64, 34, 25, 12, 22, 11, 90]))""",
    "JavaScript - Fetch API": """\
async function getUser(id) {
  try {
    const res = await fetch(`https://api.example.com/users/${id}`);
    if (!res.ok) throw new Error('Network response was not ok');
    const data = await res.json();
    return data;
  } catch (err) {
    console.error('Fetch failed:', err);
  }
}""",
    "SQL - Join Query": """\
SELECT orders.id, customers.name, orders.total
FROM orders
INNER JOIN customers ON orders.customer_id = customers.id
WHERE orders.total > 100
ORDER BY orders.total DESC;""",
}


st.set_page_config(
    page_title="CodeLens - AI Code Analyzer",
    page_icon="🔍",
    layout="wide",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0d0d0d 0%, #111827 50%, #0d1117 100%);
    color: #e2e8f0;
}
header[data-testid="stHeader"] { background: transparent !important; }

.hero-title {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}
.hero-sub {
    color: #94a3b8;
    font-size: 1.1rem;
    margin-top: 0.3rem;
}
.section-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(10px);
}
.section-title {
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}
.tag-explain { color: #38bdf8; }
.tag-logic { color: #a78bfa; }
.tag-improve { color: #34d399; }

.tip-box {
    background: rgba(56,189,248,0.06);
    border-left: 3px solid #38bdf8;
    border-radius: 0 8px 8px 0;
    padding: 0.6rem 1rem;
    margin: 0.5rem 0;
    font-size: 0.95rem;
    color: #cbd5e1;
}
.stButton > button {
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    color: #0d0d0d;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 2.5rem;
    transition: opacity 0.2s;
    width: 100%;
}
.stButton > button:hover { opacity: 0.85; }
.stTextArea textarea {
    background: #0f172a !important;
    color: #e2e8f0 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
}
.stSelectbox > div > div {
    background: #0f172a !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
hr { border-color: rgba(255,255,255,0.07) !important; }
</style>
""",
    unsafe_allow_html=True,
)


def extract_section(raw: str, header: str) -> str:
    pattern = rf"## {re.escape(header)}\s*\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, raw, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""


def analyze_code(code: str, language: str) -> dict:
    """Send code to Gemini and return parsed analysis sections."""
    prompt = f"""You are an expert code reviewer. A beginner pasted the following {language} code.

```{language.lower()}
{code}
```

Reply in EXACTLY this format and use the exact section headers:

## EXPLANATION
Write 3-5 sentences explaining what this code does in simple, plain English.
Avoid jargon. Imagine you are explaining to someone who just started coding.

## KEY LOGIC
List 3-6 bullet points. Each bullet should highlight one important logic step or concept in the code.
Format each bullet as: - [short label]: one sentence explanation.

## IMPROVEMENTS
List 3-5 concrete suggestions to make the code better, safer, or more readable.
Format each as: - [short label]: one sentence suggestion.

## SCORE
Give a quality score out of 10 and one sentence reason. Format: Score: X/10 - reason.
"""

    preferred_model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip()
    model_names = [preferred_model]
    model_names.extend(name for name in FALLBACK_MODELS if name != preferred_model)

    last_error = None
    for model_name in model_names:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            break
        except Exception as exc:
            last_error = exc
            error_text = str(exc).lower()
            if "not found" not in error_text and "not supported" not in error_text:
                raise
    else:
        raise RuntimeError(
            "None of the configured Gemini models are available. "
            f"Tried: {', '.join(model_names)}. Last error: {last_error}"
        ) from last_error

    raw = getattr(response, "text", "").strip()
    if not raw:
        raise RuntimeError("Gemini returned an empty response. Try again with different code.")

    return {
        "explanation": extract_section(raw, "EXPLANATION"),
        "key_logic": extract_section(raw, "KEY LOGIC"),
        "improvements": extract_section(raw, "IMPROVEMENTS"),
        "score": extract_section(raw, "SCORE"),
        "raw": raw,
    }


def render_lines_as_tip_boxes(text: str, border_color: str = "#38bdf8") -> str:
    background = "rgba(56,189,248,0.06)"
    if border_color == "#34d399":
        background = "rgba(52,211,153,0.06)"

    return "".join(
        (
            f'<div class="tip-box" style="border-color:{border_color}; '
            f'background:{background};">{html.escape(line.strip())}</div>'
        )
        for line in text.splitlines()
        if line.strip()
    )


st.markdown('<div class="hero-title">CodeLens</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Paste any code and get a plain-English breakdown in seconds. Powered by Google Gemini.</div>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

if not api_key:
    st.warning("GEMINI_API_KEY not found. Create a .env file with your key. See README for instructions.")

if "code_input" not in st.session_state:
    st.session_state.code_input = ""

left, right = st.columns([2, 1], gap="large")

with right:
    st.markdown("### Options")
    language = st.selectbox(
        "Programming Language",
        [
            "Python",
            "JavaScript",
            "TypeScript",
            "Java",
            "C",
            "C++",
            "C#",
            "Go",
            "Rust",
            "SQL",
            "Bash",
            "Ruby",
            "PHP",
            "Other",
        ],
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Try an example:**")
    chosen = st.selectbox("Load example", list(EXAMPLES.keys()))
    if chosen != "-- pick one --" and st.session_state.code_input != EXAMPLES[chosen]:
        st.session_state.code_input = EXAMPLES[chosen]
        if "JavaScript" in chosen:
            language = "JavaScript"
        elif "SQL" in chosen:
            language = "SQL"

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("Analyze Code", use_container_width=True)

with left:
    st.markdown("### Paste Your Code")
    user_code = st.text_area(
        label="code_input",
        key="code_input",
        label_visibility="collapsed",
        placeholder="# Paste your Python, JavaScript, Java, C++, SQL, or other code here",
        height=320,
    )

st.markdown("---")

if analyze_btn:
    if not api_key:
        st.error("No API key found. Add GEMINI_API_KEY to your .env file first.")
    elif not user_code.strip():
        st.warning("Please paste some code first.")
    else:
        with st.spinner("Analyzing your code with Gemini AI..."):
            try:
                result = analyze_code(user_code, language)

                if result["score"]:
                    st.markdown(
                        (
                            '<div class="section-card" style="text-align:center; '
                            'font-size:1.2rem; font-weight:700; color:#f472b6;">'
                            f'{html.escape(result["score"])}</div>'
                        ),
                        unsafe_allow_html=True,
                    )

                col1, col2, col3 = st.columns(3, gap="medium")

                with col1:
                    explanation = html.escape(result["explanation"]).replace("\n", "<br>")
                    st.markdown(
                        '<div class="section-card">'
                        '<div class="section-title tag-explain">What it does</div>'
                        + explanation
                        + "</div>",
                        unsafe_allow_html=True,
                    )

                with col2:
                    st.markdown(
                        '<div class="section-card">'
                        '<div class="section-title tag-logic">Key Logic</div>'
                        + render_lines_as_tip_boxes(result["key_logic"])
                        + "</div>",
                        unsafe_allow_html=True,
                    )

                with col3:
                    st.markdown(
                        '<div class="section-card">'
                        '<div class="section-title tag-improve">Improvements</div>'
                        + render_lines_as_tip_boxes(result["improvements"], "#34d399")
                        + "</div>",
                        unsafe_allow_html=True,
                    )

                with st.expander("View raw Gemini response"):
                    st.code(result["raw"], language="markdown")

            except Exception as exc:
                err = str(exc)
                if "API_KEY_INVALID" in err or "api key" in err.lower():
                    st.error("Invalid Gemini API key. Check your .env file.")
                else:
                    st.error(f"Something went wrong: {err}")

st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    '<p style="text-align:center; color:#475569; font-size:0.8rem;">Built with Streamlit + Google Gemini - CodeLens</p>',
    unsafe_allow_html=True,
)
