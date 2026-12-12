import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
from pathlib import Path

# Optional dependencies are handled gracefully
try:
    import streamlit.components.v1 as components
except Exception:
    components = None

st.set_page_config(
    page_title="RoadGuard | Accident Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------- GOOGLE MAPS STYLE THEME (light + dark vision) -------------------------
LIGHT_P = dict(
    page="#F8F9FA", card="#FFFFFF", ink="#202124", muted="#5F6368", line="#DADCE0",
    blue="#1A73E8", blue_ink="#FFFFFF", soft="#E8F0FE", input="#FFFFFF", pin="#EA4335", dot="#4285F4", toggle_off="#BDC1C6",
    warn_bg="#FEF7E0", warn_line="#FDE293", err_bg="#FCE8E6", err_line="#F6AEA9", ok_bg="#E6F4EA", ok_line="#A8DAB5", ok_ink="#137333",
    shadow="0 1px 3px rgba(60,64,67,.30),0 4px 8px 3px rgba(60,64,67,.15)", scheme="light",
    scale=["#D2E3FC", "#1A73E8"],
)
DARK_P = dict(
    page="#171717", card="#202124", ink="#E8EAED", muted="#9AA0A6", line="#3C4043",
    blue="#8AB4F8", blue_ink="#202124", soft="#303134", input="#2B2C2F", pin="#F28B82", dot="#8AB4F8", toggle_off="#5F6368",
    warn_bg="#3A3322", warn_line="#5F5426", err_bg="#3C2423", err_line="#6B3431", ok_bg="#1E3A2A", ok_line="#2F6B47", ok_ink="#81C995",
    shadow="0 1px 3px rgba(0,0,0,.6),0 4px 8px 3px rgba(0,0,0,.35)", scheme="dark",
    scale=["#394457", "#8AB4F8"],
)
GOOGLE_SEQ = ["#4285F4", "#EA4335", "#FBBC04", "#34A853", "#A142F4", "#24C1E0", "#FF6D01", "#46BDC6"]

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap');
:root{--page:__page__;--card:__card__;--ink:__ink__;--muted:__muted__;--line:__line__;--blue:__blue__;--blue-ink:__blue_ink__;--soft:__soft__;--input:__input__;--shadow:__shadow__}
html,body,.stApp,iframe{color-scheme:__scheme__!important}
.stApp{background:var(--page)!important;color:var(--ink)!important;font-family:Roboto,Arial,sans-serif}
[data-testid="stHeader"]{background:transparent!important}
[data-testid="stSidebar"]{background:var(--card)!important;border-right:1px solid var(--line)!important}
[data-testid="stSidebar"] *{color:var(--ink)!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--muted)!important}
h1,h2,h3,h4,h5{color:var(--ink)!important;font-weight:500!important;letter-spacing:-.2px}
p,li,label,span,div[data-testid="stMarkdownContainer"]{color:var(--ink)}
[data-testid="stWidgetLabel"] p,[data-testid="stCaptionContainer"] *{color:var(--muted)!important}
[data-testid="stCaptionContainer"] *{font-size:13px}
hr{border-color:var(--line)!important}

/* hero + metrics */
.hero{padding:26px 30px;background:var(--card)!important;border:1px solid var(--line)!important;border-radius:16px;box-shadow:var(--shadow);margin-bottom:22px}
.eyebrow{color:var(--blue)!important;font-size:12px;font-weight:700;letter-spacing:2.5px}
.hero h1{font-size:34px!important;margin:8px 0;color:var(--ink)!important}
.hero p{color:var(--muted)!important;font-size:16px}
[data-testid="stMetric"]{background:var(--card)!important;border:1px solid var(--line)!important;border-radius:14px;padding:16px 18px;box-shadow:var(--shadow)}
[data-testid="stMetricLabel"] *{color:var(--muted)!important}
[data-testid="stMetricValue"] *{color:var(--blue)!important;font-weight:500!important}

/* tabs, slider, toggle, radio */
button[role="tab"]{color:var(--muted)!important}
button[role="tab"][aria-selected="true"]{color:var(--blue)!important}
[data-baseweb="tab-highlight"]{background:var(--blue)!important}
[data-baseweb="tab-border"]{background:var(--line)!important}
[data-testid="stSlider"] [role="slider"],[data-testid="stSlider"] div[style*="position: absolute"][style*="translate"]{background:var(--blue)!important}
[data-testid="stSlider"] div[style*="touch-action"]>div:first-child,[data-testid="stSlider"] [style*="linear-gradient"]{filter:hue-rotate(205deg)}
.react-aria-SelectionIndicator{background:var(--blue)!important}
[data-testid="stCheckbox"] label:not([data-selected="true"])>div:first-of-type{background:__toggle_off__!important}
[data-testid="stMetricDelta"],[data-testid="stMetricDelta"] *{background:transparent!important;color:__ok_ink__!important}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"]{color:var(--blue)!important}
[data-testid="stCheckbox"] label[data-selected="true"]>div:first-of-type{background:var(--blue)!important}
label[data-baseweb="checkbox"]:has(input:checked)>div:first-of-type{background:var(--blue)!important}
[data-baseweb="radio"]>div:first-child{background:var(--input)!important;border:2px solid var(--line)!important}
[data-baseweb="radio"]>div:first-child>div{background:transparent!important}
[data-baseweb="radio"]:has(input:checked)>div:first-child{border-color:var(--blue)!important}
[data-baseweb="radio"]:has(input:checked)>div:first-child>div{background:var(--blue)!important}
[data-testid="stRadioOption"]>div>div:first-child{background:var(--input)!important;border:2px solid var(--line)!important;border-radius:50%!important}
[data-testid="stRadioOption"]:has(input:checked)>div>div:first-child{background:var(--blue)!important;border-color:var(--blue)!important}
[data-testid="stRadioOption"]:has(input:checked)>div>div:first-child *{background:var(--blue-ink)!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p{font-weight:700}
[data-testid="stRadio"] label p{color:var(--ink)!important}

/* step chips, cards, boxes (Report to Repair) */
.rg-steps{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 16px}
.rg-step{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:8px 16px;font-weight:500;color:var(--ink);box-shadow:var(--shadow)}
.rg-step b{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:var(--blue);color:var(--blue-ink)!important;font-size:13px}
[data-testid="stVerticalBlock"]{border-color:var(--line)!important;border-radius:18px!important}
[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card)!important;border:1px solid var(--line)!important;border-radius:18px!important;box-shadow:var(--shadow)}
.rg-note{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin-bottom:14px;color:var(--ink)}
.rg-note b{color:var(--blue)}
.rg-note.rg-warn{background:__warn_bg__;border-color:__warn_line__}
.rg-loc{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:8px 0 12px}
.rg-loc div{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:10px 14px}
.rg-loc small{display:block;color:var(--muted);font-size:12px;letter-spacing:.5px}
.rg-loc strong{color:var(--ink);font-size:16px}
.rg-ok{background:__ok_bg__;border:1px solid __ok_line__;border-radius:14px;padding:16px 18px;margin:10px 0}
.rg-ok h4{margin:0 0 6px;color:__ok_ink__!important}
a.rg-link{color:var(--blue)!important;font-weight:700;text-decoration:none}
.rg-box{border-radius:12px;padding:12px 16px;margin:10px 0;border:1px solid var(--line);background:var(--soft);color:var(--ink)}
.rg-box.warn{background:__warn_bg__;border-color:__warn_line__}
.rg-box.err{background:__err_bg__;border-color:__err_line__}
.rg-box.ok{background:__ok_bg__;border-color:__ok_line__}
.rg-box .pre{white-space:pre-wrap;font-family:ui-monospace,Consolas,monospace;margin-top:8px;font-size:13px;color:var(--ink)}

/* inputs */
input,textarea{background:var(--input)!important;color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important}
[data-baseweb="base-input"],[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="input"]>div,[data-baseweb="textarea"]>div,[data-baseweb="select"]>div{background:var(--input)!important;border-color:var(--line)!important;border-radius:10px!important}
[data-baseweb="select"] div,[data-baseweb="select"] svg{background-color:var(--input)!important;color:var(--ink)!important;fill:var(--blue)!important}
[data-baseweb="popover"] ul,[data-baseweb="popover"] li{background:var(--input)!important;color:var(--ink)!important}
[data-baseweb="popover"] li:hover{background:var(--soft)!important}
[data-testid="stTextInputRootElement"],[data-testid="stTextAreaRootElement"],[data-testid="stSelectbox"] [role="group"]{background:var(--input)!important;border:1px solid var(--line)!important;border-radius:10px!important}
[data-testid="stSelectbox"] button,[data-testid="stSelectbox"] button svg{background:transparent!important;color:var(--blue)!important;fill:var(--blue)!important}
[data-testid="stSelectbox"] input{background:transparent!important}
[role="listbox"],[role="option"]{background:var(--input)!important;color:var(--ink)!important}
[role="option"]:hover,[role="option"][data-focused="true"]{background:var(--soft)!important}
[data-testid="stFileUploaderDropzone"]{background:var(--soft)!important;border:1.5px dashed var(--blue)!important;border-radius:14px!important}
[data-testid="stFileUploaderDropzone"] *{color:var(--ink)!important}
[data-testid="stCameraInput"]>div{background:var(--soft)!important;border:1px solid var(--line)!important;border-radius:14px!important}
[data-testid="stCameraInput"] *{color:var(--ink)!important}
[data-testid="stForm"]{border:none!important;padding:0!important}
[data-testid="stCustomComponentV1"],[data-testid="stElementContainer"]:has(iframe){background:transparent!important}
[data-testid="stElementContainer"]:has(iframe[title*="js_eval"]){position:absolute;width:0;height:0;overflow:hidden;opacity:0;pointer-events:none;margin:0}

/* buttons: Google-style flat pills */
.stButton>button,[data-testid="stFormSubmitButton"]>button,[data-testid="stDownloadButton"]>button,[data-testid="stCameraInput"] button,[data-testid="stFileUploaderDropzone"] button{
  background:var(--blue)!important;color:var(--blue-ink)!important;border:none!important;border-radius:999px!important;font-weight:500!important;padding:10px 22px!important}
.stButton>button:hover,[data-testid="stFormSubmitButton"]>button:hover,[data-testid="stDownloadButton"]>button:hover{box-shadow:0 1px 3px rgba(60,64,67,.35),0 2px 6px 2px rgba(60,64,67,.2)!important}
.stButton>button *,[data-testid="stFormSubmitButton"]>button *,[data-testid="stDownloadButton"]>button *,[data-testid="stCameraInput"] button *,[data-testid="stFileUploaderDropzone"] button *{color:var(--blue-ink)!important}

/* leftover Streamlit alerts / frames */
div[data-testid="stAlert"]{background:var(--soft)!important;border:1px solid var(--line)!important;border-radius:12px!important}
div[data-testid="stAlert"] *{color:var(--ink)!important}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
__DF_FILTER__
</style>
"""


def streamlit_base_is_dark():
    """True/False = Streamlit's own current theme (follows the browser). None = unknown."""
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return None


def build_theme_css(P, invert_tables):
    css = THEME_CSS
    for k, v in P.items():
        if isinstance(v, str):
            css = css.replace(f"__{k}__", v)
    # st.dataframe is drawn on a canvas that follows Streamlit's base theme, so flip it when it disagrees with Dark vision
    df_filter = '[data-testid="stDataFrame"]{filter:invert(1) hue-rotate(180deg)}' if invert_tables else ""
    return css.replace("__DF_FILTER__", df_filter)


def plotly_style(fig):
    """Apply the Google-style colors to a Plotly chart (works for light and dark)."""
    fig.update_layout(
        paper_bgcolor=P["card"], plot_bgcolor=P["card"],
        font=dict(color=P["ink"], family="Roboto, Arial, sans-serif"),
        title_font=dict(color=P["ink"]), legend=dict(font=dict(color=P["ink"])),
    )
    fig.update_xaxes(gridcolor=P["line"], linecolor=P["line"], zerolinecolor=P["line"])
    fig.update_yaxes(gridcolor=P["line"], linecolor=P["line"], zerolinecolor=P["line"])
    return fig


# ------------------------- DATA -------------------------
def _find(name):
    """Looks in data/ first, then next to app.py (works if files were uploaded without folders)."""
    base = Path(__file__).parent
    for p in (base / "data" / name, base / name, Path("data") / name, Path(name)):
        if p.exists():
            return p
    return base / "data" / name

DATA_PATH = _find("clean_state_accidents.csv")
BLACKSPOT_PATH = _find("meerut_blackspots_geocoded.csv")

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    years = ["2020 Accidents","2021 Accidents","2022 Accidents","2023 Accidents","2024 Accidents"]
    for c in years:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "2024 Ranking" in df.columns:
        df["2024 Ranking"] = pd.to_numeric(df["2024 Ranking"], errors="coerce")
    return df, years

try:
    df, year_cols = load_data()
except Exception as e:
    st.error(f"Dataset load failed: {e}")
    st.info("Expected file: data/clean_state_accidents.csv — keep this CSV beside app.py inside the data folder.")
    st.stop()

# Resolve common column variations
state_col = next((c for c in df.columns if c.lower() in ["state","states","state/ut","state/uts","name"]), df.columns[0])
up_row = df[df[state_col].astype(str).str.contains("uttar pradesh", case=False, na=False)]
up = up_row.iloc[0] if not up_row.empty else df.iloc[0]
latest_col = "2024 Accidents" if "2024 Accidents" in df.columns else year_cols[-1]
prev_col = "2023 Accidents" if "2023 Accidents" in df.columns else year_cols[-2]
latest = float(up.get(latest_col, 0) or 0)
prev = float(up.get(prev_col, 0) or 0)
change = ((latest-prev)/prev*100) if prev else 0

# ------------------------- SIDEBAR / CHAPTER ROUTING -------------------------
st.sidebar.markdown("## 🚦 ROADGUARD")
st.sidebar.caption("ACCIDENT RISK INTELLIGENCE")
page = st.sidebar.radio("MISSION CHAPTERS", [
    "01 | THE DRIVE",
    "02 | CITY RISK MAP",
    "03 | REPORT TO REPAIR",
    "LIVE GPS ALERT",
    "LIVE CAMERA DETECT",
    "04 | FOR THE COUNTRY",
    "DATA EXPLORER"
])
dark = st.sidebar.toggle("🌙 Dark vision", value=False, key="dark_vision",
                         help="Google-Maps-style night look for the whole app")
st.sidebar.divider()
st.sidebar.markdown("**Prototype status**")
st.sidebar.caption("Accident statistics: dataset-backed")
st.sidebar.caption("Meerut hazard pins: user-provided / candidate")
st.sidebar.caption("GPS alerts: browser demo")
st.sidebar.caption("Citizen reports: email complaint (prototype)")

P = DARK_P if dark else LIGHT_P
_base_dark = streamlit_base_is_dark()
st.markdown(build_theme_css(P, invert_tables=(_base_dark is not None and _base_dark != dark)), unsafe_allow_html=True)
st.markdown("""<style>
@media (max-width:640px){
 .block-container{padding:1rem .8rem 3rem!important}
 .hero{padding:18px 16px!important;border-radius:16px!important}
 .hero h1{font-size:26px!important}
 .hero p{font-size:14px!important}
 [data-testid="stMetric"]{padding:12px!important}
}
</style>""", unsafe_allow_html=True)

def hero(chapter, title, subtitle):
    st.markdown(f"""
    <div class="hero">
      <div class="eyebrow">{chapter}</div>
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </div>""", unsafe_allow_html=True)

def metric_row(a,b,c,d):
    cols=st.columns(4)
    for col,(label,val,delta) in zip(cols,[a,b,c,d]):
        col.metric(label,val,delta)

# ------------------------- REPORT TO REPAIR HELPERS -------------------------
import re
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

IST = timezone(timedelta(hours=5, minutes=30))

def rg_box(kind, text):
    """Light-theme message box (kind: info / warn / err). Safe in both dark and light Streamlit themes."""
    import html as _html
    cls = {"warn": " warn", "err": " err", "ok": " ok"}.get(kind, "")
    st.markdown(f'<div class="rg-box{cls}">{_html.escape(text)}</div>', unsafe_allow_html=True)


def email_settings():
    """Reads Streamlit secrets: [email] sender / app_password / receiver.
    Also accepts the three keys written at the top level (without the [email] header)."""
    need = ("sender", "app_password", "receiver")
    for getter in (lambda: st.secrets["email"], lambda: st.secrets):
        try:
            cfg = getter()
            if all(k in cfg for k in need):
                return {k: str(cfg[k]).strip() for k in cfg if isinstance(cfg[k], (str, int))}
        except Exception:
            continue
    return None


def mask_email(addr):
    name, _, domain = str(addr).partition("@")
    return (name[:2] + "***@" + domain) if domain else "***"


def one_line(text, limit=120):
    """Header-safe text: no newlines, trimmed."""
    return re.sub(r"\s+", " ", str(text or "")).strip()[:limit]


@st.cache_data(show_spinner=False, ttl=3600)
def reverse_geocode(lat, lon):
    """Best-effort address from coordinates (free Photon service). Returns '' if unavailable."""
    try:
        from geopy.geocoders import Photon
        res = Photon(user_agent="RoadGuard_Meerut_Project").reverse((lat, lon), timeout=8)
        return res.address if res else ""
    except Exception:
        return ""


def build_complaint_message(cfg, ref_id, hazard, severity, description, landmark, address,
                            lat, lon, accuracy, reporter, img_bytes, img_name, img_mime):
    now = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")
    if lat is not None and lon is not None:
        gps = f"{lat:.6f}, {lon:.6f}" + (f" (accuracy ~{accuracy:.0f} m)" if accuracy else "")
        maps = f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}"
    else:
        gps, maps = "Not available (landmark only)", "-"
    place = one_line(landmark) or one_line(address) or (f"{lat:.4f},{lon:.4f}" if lat is not None else "location not given")

    msg = EmailMessage()
    msg["From"] = cfg["sender"]
    msg["To"] = cfg["receiver"]
    msg["Subject"] = one_line(f"[RoadGuard] {hazard} complaint - {place} ({ref_id})", 150)
    msg.set_content(
        f"RoadGuard - Road Hazard Complaint\n"
        f"{'-' * 40}\n"
        f"Reference   : {ref_id}\n"
        f"Reported at : {now}\n"
        f"Hazard type : {hazard}\n"
        f"Risk level  : {severity}\n"
        f"Landmark    : {landmark or '-'}\n"
        f"Address     : {address or '-'}\n"
        f"GPS         : {gps}\n"
        f"Google Maps : {maps}\n\n"
        f"Description:\n{description or '-'}\n\n"
        f"Reporter    : {reporter or 'Anonymous'}\n\n"
        f"Photo is attached.\n"
        f"-- Sent from the RoadGuard prototype (citizen report)\n"
    )
    maintype, _, subtype = (img_mime or "image/jpeg").partition("/")
    msg.add_attachment(img_bytes, maintype=maintype, subtype=subtype or "jpeg", filename=img_name or "hazard.jpg")
    return msg


def send_complaint_email(cfg, msg):
    host = cfg.get("smtp_host", "smtp.gmail.com")
    port = int(cfg.get("smtp_port", 465))
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=25) as s:
            s.login(cfg["sender"], cfg["app_password"].replace(" ", ""))
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=25) as s:
            s.starttls()
            s.login(cfg["sender"], cfg["app_password"].replace(" ", ""))
            s.send_message(msg)
# ------------------------- END HELPERS -------------------------

with st.sidebar.expander("🛠 System check"):
    import sys, importlib
    _ok = lambda b: "✅" if b else "❌"
    st.write(f"Python {sys.version.split()[0]} · Streamlit {st.__version__}")
    for _mod in ("ultralytics", "torch", "cv2", "streamlit_js_eval", "geopy"):
        try:
            _m = importlib.import_module(_mod)
            st.write(f"✅ {_mod} {getattr(_m, '__version__', '')}")
        except Exception as _e:
            st.write(f"❌ {_mod}: {type(_e).__name__}: {str(_e)[:140]}")
    _base = Path(__file__).parent
    _mp = next((p for p in (_base / "models" / "best.pt", _base / "best.pt") if p.exists()), None)
    st.write(f"{_ok(_mp)} model best.pt" + (f" ({_mp.stat().st_size/1e6:.1f} MB)" if _mp else " not found"))
    st.write(f"{_ok(DATA_PATH.exists())} accident CSV · {_ok(BLACKSPOT_PATH.exists())} hazard CSV")
    st.write(f"{_ok(email_settings())} email secrets configured")
    try:
        _sec = st.secrets["email"]
        _have = sorted(str(k) for k in _sec.keys())
        _need = [k for k in ("sender", "app_password", "receiver") if k not in _have]
        st.write("Secrets [email] found. Keys: " + (", ".join(_have) or "none"))
        if _need:
            st.write("❌ Missing keys: " + ", ".join(_need) + " (names must match exactly, lowercase)")
    except Exception as _e:
        try:
            st.write("Top-level secret keys seen: " + (", ".join(sorted(str(k) for k in st.secrets.keys())) or "none"))
        except Exception:
            st.write("No secrets are visible to the app at all (Secrets box empty or not saved / wrong app).")
        st.write(f"❌ Secrets problem: {type(_e).__name__}: {str(_e)[:160]}")
        st.write("Check: heading must be exactly [email]; use normal straight quotes \" \" (not curly); save, then Reboot app.")

LIVE_HTML = r"""
<!doctype html><html><head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap">
<style>
:root{--card:#FFFFFF;--ink:#202124;--muted:#5F6368;--line:#DADCE0;--blue:#1A73E8;--blue-ink:#FFFFFF;--chip:#E8F0FE;--shadow:0 1px 3px rgba(60,64,67,.3),0 4px 8px 3px rgba(60,64,67,.15)}
:root[data-theme="dark"]{--card:#202124;--ink:#E8EAED;--muted:#9AA0A6;--line:#3C4043;--blue:#8AB4F8;--blue-ink:#202124;--chip:#303134;--shadow:0 1px 3px rgba(0,0,0,.6),0 4px 8px 3px rgba(0,0,0,.35)}
*{box-sizing:border-box}
body{margin:0;background:transparent;color:var(--ink);font-family:Roboto,Arial,sans-serif}
.wrap{position:relative}
#map{height:78vh;min-height:520px;border-radius:14px;box-shadow:var(--shadow);border:1px solid var(--line)}
#map.night .leaflet-tile-pane{filter:invert(100%) hue-rotate(180deg) brightness(92%) contrast(92%) saturate(85%)}
.leaflet-container{font-family:Roboto,Arial,sans-serif}
button{font-family:inherit;font-size:14px;font-weight:500;border-radius:999px;padding:10px 18px;cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--blue)}
button.primary{background:var(--blue);color:var(--blue-ink);border-color:var(--blue)}
button:hover{filter:brightness(.96)}
/* top search-bar style status card */
#top{position:absolute;z-index:1000;top:12px;left:12px;right:12px;display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:28px;background:var(--card);box-shadow:var(--shadow)}
#top .dot{width:12px;height:12px;border-radius:50%;background:#9AA0A6;flex:none}
#top.live .dot{background:#34A853;box-shadow:0 0 0 4px rgba(52,168,83,.25)}
#top .t1{font-weight:500;font-size:15px}
#top .t2{font-size:12.5px;color:var(--muted)}
#top .sp{flex:1}
/* hazard alert banner (Google navigation style) */
#nav{position:absolute;z-index:1000;top:70px;left:12px;right:12px;display:none;align-items:center;gap:14px;padding:12px 16px;border-radius:14px;color:#fff;box-shadow:var(--shadow)}
#nav .ic{font-size:32px;line-height:1}
#nav .big{font-size:28px;font-weight:700;line-height:1.05}
#nav .sub{font-size:14px;opacity:.95}
#nav.l500{background:#F9AB00;color:#202124}
#nav.l300{background:#E8710A}
#nav.l100{background:#D93025;animation:pulse .7s infinite alternate}
@keyframes pulse{from{box-shadow:0 0 0 0 rgba(217,48,37,.6)}to{box-shadow:0 0 0 12px rgba(217,48,37,0)}}
/* bottom sheet */
#sheet{position:absolute;z-index:1000;left:12px;right:12px;bottom:22px;display:flex;gap:10px;align-items:center;padding:12px 16px;border-radius:18px;background:var(--card);box-shadow:var(--shadow);flex-wrap:wrap}
.stat{min-width:78px}.stat b{display:block;font-size:22px;line-height:1.1}.stat small{color:var(--muted);font-size:11.5px}
#sheet .sp{flex:1}
#recenter{position:absolute;z-index:1000;right:12px;bottom:190px;width:46px;height:46px;padding:0;border-radius:50%;font-size:20px;box-shadow:var(--shadow);display:none}
.me{width:48px;height:48px;display:flex;align-items:center;justify-content:center}
.me i{display:block;width:20px;height:20px;border-radius:50%;background:#4285F4;border:3px solid #fff;box-shadow:0 1px 6px rgba(0,0,0,.5);position:relative;z-index:2}
.me:before{content:"";position:absolute;width:48px;height:48px;border-radius:50%;background:rgba(66,133,244,.22);animation:ping 2s infinite}
.me .cone{position:absolute;left:50%;top:50%;width:0;height:0;margin:-30px 0 0 -14px;border-left:14px solid transparent;border-right:14px solid transparent;border-bottom:26px solid rgba(66,133,244,.35);transform-origin:14px 30px;z-index:1;display:none}
@keyframes ping{0%{transform:scale(.6);opacity:1}100%{transform:scale(1.3);opacity:0}}
.hz{position:relative}
.hz .ring{position:absolute;width:60px;height:60px;border-radius:50%;background:rgba(234,67,53,.16);border:2px solid rgba(234,67,53,.5);left:-15px;top:-6px;animation:ping 1.8s infinite}
#toast{position:absolute;z-index:1001;left:50%;bottom:120px;transform:translateX(-50%);background:#202124;color:#fff;padding:9px 18px;border-radius:999px;font-size:14px;display:none;box-shadow:var(--shadow);white-space:nowrap}
</style></head><body>
<div class="wrap">
  <div id="map"></div>
  <div id="top"><span class="dot"></span><div><div class="t1" id="t1">Live GPS is off</div><div class="t2" id="t2">Tap Start, then allow location in the browser</div></div><span class="sp"></span>
    <button class="primary" id="bGo" onclick="toggleLive()">&#9654; Start live GPS</button></div>
  <div id="nav"><div class="ic">&#9888;</div><div><div class="big" id="navBig"></div><div class="sub" id="navSub"></div></div></div>
  <button id="recenter" onclick="follow=true;this.style.display='none';if(last)map.setView(last,map.getZoom())" title="Re-center">&#127919;</button>
  <div id="sheet">
    <div class="stat"><b id="sSpeed">&mdash;</b><small>km/h</small></div>
    <div class="stat"><b id="sNear">&mdash;</b><small id="sNearL">nearest hazard</small></div>
    <div class="stat"><b id="sAcc">&mdash;</b><small>GPS accuracy</small></div>
    <span class="sp"></span>
    <button onclick="toggleDemo()" id="bDemo">&#9654; Demo drive (no GPS needed)</button>
    <button onclick="voiceTest()">&#128266;</button>
  </div>
  <div id="toast"></div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const DARK = __DARK__;
document.documentElement.dataset.theme = DARK ? 'dark' : 'light';
const hazards = __HAZARDS__;
const PIN = DARK ? '#F28B82' : '#EA4335';
const LV = {500:{cls:'l500',txt:'Pothole ahead'},300:{cls:'l300',txt:'Pothole ahead - slow down'},100:{cls:'l100',txt:'Pothole very close - SLOW DOWN!'}};
const $ = id => document.getElementById(id);

const map = L.map('map',{zoomControl:false}).setView([28.9990,77.7635],15);
L.control.zoom({position:'bottomright'}).addTo(map);
const ESRI='https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}';
const OSM='https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const base=L.tileLayer(ESRI,{maxZoom:19,attribution:'Tiles © Esri'}).addTo(map);
if(DARK) $('map').classList.add('night');
let te=0,fb=false;
base.on('tileerror',()=>{if(fb||++te<3)return;fb=true;map.removeLayer(base);L.tileLayer(OSM,{maxZoom:19,attribution:'© OpenStreetMap contributors'}).addTo(map);});

function pin(c){return L.divIcon({className:'',iconSize:[30,42],iconAnchor:[15,42],popupAnchor:[0,-38],
  html:'<div class="hz"><span class="ring"></span><svg width="30" height="42" viewBox="0 0 24 34"><path d="M12 1C5.9 1 1 5.9 1 12c0 8.4 11 21 11 21s11-12.6 11-21C23 5.9 18.1 1 12 1z" fill="'+c+'" stroke="#fff" stroke-width="1.6"/><circle cx="12" cy="12" r="4.4" fill="#fff"/></svg></div>'});}
hazards.forEach(h=>L.marker([h.lat,h.lon],{icon:pin(PIN)}).addTo(map).bindPopup('<b>'+h.id+'</b> • '+h.type+'<br>'+h.name));
// show every hazard on first view
map.fitBounds(L.latLngBounds(hazards.map(h=>[h.lat,h.lon])).pad(0.6));

const meIcon=L.divIcon({html:'<div class="me"><span class="cone" id="cone"></span><i></i></div>',className:'',iconSize:[48,48],iconAnchor:[24,24]});
let me=null, accCircle=null, last=null, prev=null, heading=null, follow=true, watchId=null, demoTimer=null, mode='off';
const already=new Set();

function hav(a,b,c,d){const R=6371000,r=x=>x*Math.PI/180,dl=r(c-a),dn=r(d-b),x=Math.sin(dl/2)**2+Math.cos(r(a))*Math.cos(r(c))*Math.sin(dn/2)**2;return R*2*Math.atan2(Math.sqrt(x),Math.sqrt(1-x));}
function bearing(a,b){const r=x=>x*Math.PI/180,y=Math.sin(r(b[1]-a[1]))*Math.cos(r(b[0])),x=Math.cos(r(a[0]))*Math.sin(r(b[0]))-Math.sin(r(a[0]))*Math.cos(r(b[0]))*Math.cos(r(b[1]-a[1]));return (Math.atan2(y,x)*180/Math.PI+360)%360;}
let ac=null;
function beep(n,f){try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();for(let k=0;k<n;k++){const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=f;o.connect(g);g.connect(ac.destination);const t=ac.currentTime+k*.22;g.gain.setValueAtTime(.18,t);g.gain.exponentialRampToValueAtTime(.001,t+.16);o.start(t);o.stop(t+.17);}}catch(e){}}
function speak(t){if('speechSynthesis' in window){speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance(t));}}
function voiceTest(){beep(2,880);speak('RoadGuard live tracking. Pothole ahead warning test.');}
let tt=null;function toast(t){const e=$('toast');e.textContent=t;e.style.display='block';clearTimeout(tt);tt=setTimeout(()=>e.style.display='none',2500);}
function status(live,t1,t2){$('top').classList.toggle('live',live);$('t1').textContent=t1;$('t2').textContent=t2;}

// ---- ONE pipeline for real GPS and for demo positions ----
function onPosition(lat,lon,acc,hdgRaw,spdMs){
  const p=[lat,lon];
  // heading: use device heading if given, otherwise derive it from movement (>4 m)
  if(typeof hdgRaw==='number'&&!isNaN(hdgRaw)) heading=hdgRaw;
  else if(prev&&hav(prev[0],prev[1],lat,lon)>4){heading=bearing(prev,p);}
  if(!prev||hav(prev[0],prev[1],lat,lon)>4) prev=p;
  last=p;
  if(!me){me=L.marker(p,{icon:meIcon,zIndexOffset:1000}).addTo(map);accCircle=L.circle(p,{radius:acc||20,color:'#4285F4',weight:1,fillColor:'#4285F4',fillOpacity:.12}).addTo(map);}
  me.setLatLng(p);accCircle.setLatLng(p).setRadius(Math.max(acc||10,8));
  const cone=$('cone'); if(cone&&heading!==null){cone.style.display='block';cone.style.transform='rotate('+heading+'deg)';}

  // nearest hazard (ahead of you if heading is known, otherwise nearest overall)
  const cosL=Math.cos(lat*Math.PI/180);
  let nd=1e9,nh=null;
  hazards.forEach(h=>{
    const d=hav(lat,lon,h.lat,h.lon);
    let ahead=true;
    if(heading!==null&&d<600){const dx=(h.lon-lon)*111320*cosL,dy=(h.lat-lat)*110540;ahead=(dx*Math.sin(heading*Math.PI/180)+dy*Math.cos(heading*Math.PI/180))>-15;}
    if(ahead&&d<nd){nd=d;nh=h;}
    [500,300,100].forEach(l=>{const k=h.id+'-'+l;
      if(ahead&&d<=l&&!already.has(k)){already.add(k);beep(l===100?3:l===300?2:1,l===100?1100:880);
        speak('RoadGuard warning. Pothole ahead in '+Math.round(d)+' meters.'+(l<=300?' Slow down.':''));toast('⚠ '+LV[l].txt+' • '+Math.round(d)+' m');}
      if(d>l+40)already.delete(k);});
  });
  const kmh=(typeof spdMs==='number'&&!isNaN(spdMs))?Math.round(spdMs*3.6):null;
  $('sSpeed').textContent=kmh===null?'—':kmh;
  $('sAcc').textContent=acc?('±'+Math.round(acc)+' m'):'—';
  const nav=$('nav');
  if(nh){
    $('sNear').textContent=nd>=1000?(nd/1000).toFixed(1)+' km':Math.round(nd)+' m'; $('sNearL').textContent='nearest hazard • '+nh.id;
    if(nd<=500){const l=nd<=100?100:nd<=300?300:500;nav.className=LV[l].cls;nav.style.display='flex';$('navBig').textContent=Math.round(nd)+' m';$('navSub').textContent=LV[l].txt+' • '+nh.id;}
    else nav.style.display='none';
  }else{$('sNear').textContent='—';$('sNearL').textContent='no hazard ahead';nav.style.display='none';}
  if(mode==='live') status(true,nd<=500?'Hazard alert active':'Live location on',nd<=500?'Drive slowly near the marked point':(nh?'Nearest hazard '+(nd>=1000?(nd/1000).toFixed(1)+' km':Math.round(nd)+' m')+' away':'No hazard ahead')+' • accuracy ±'+Math.round(acc||0)+' m');
  if(follow){const z=(nh&&nd<=150)?18:(nh&&nd<=400)?17:Math.max(map.getZoom(),16);map.setView(p,z,{animate:true,duration:.5});}
}
map.on('dragstart',()=>{follow=false;$('recenter').style.display='block';});

// ---- real GPS ----
function toggleLive(){ if(mode==='live') stopAll(); else startLive(); }
function startLive(){
  stopAll();
  if(!navigator.geolocation){status(false,'GPS not supported','Is browser mein geolocation available nahi hai');return;}
  mode='live'; follow=true; $('bGo').textContent='⏹ Stop'; status(false,'Waiting for GPS…','Browser ka location permission Allow karo');
  watchId=navigator.geolocation.watchPosition(
    pos=>onPosition(pos.coords.latitude,pos.coords.longitude,pos.coords.accuracy,pos.coords.heading,pos.coords.speed),
    err=>{status(false,'GPS unavailable',(err.code===1?'Permission blocked: address bar ke lock icon se Location allow karo. ':'')+err.message);},
    {enableHighAccuracy:true,maximumAge:1000,timeout:20000});
}
// ---- demo drive: fake GPS fed through the SAME pipeline (for presentation away from Meerut) ----
const R0=[28.9969,77.7597],R1=[29.0010,77.7667];
function toggleDemo(){
  if(mode==='demo'){stopAll();return;}
  stopAll(); mode='demo'; follow=true; prev=null; heading=null; already.clear();
  $('bDemo').textContent='⏹ Stop demo'; status(true,'Demo drive (simulated GPS)','Same tracking + warnings as live GPS');
  const total=hav(R0[0],R0[1],R1[0],R1[1]); let s=0; const v=40/3.6, dt=.5;
  demoTimer=setInterval(()=>{ s+=v*dt; if(s>=total){stopAll();status(false,'Demo finished','Live GPS ke liye Start live GPS dabao');return;}
    const t=s/total; onPosition(R0[0]+(R1[0]-R0[0])*t,R0[1]+(R1[1]-R0[1])*t,8,null,v); },dt*1000);
}
function stopAll(){
  if(watchId!==null){navigator.geolocation.clearWatch(watchId);watchId=null;}
  if(demoTimer){clearInterval(demoTimer);demoTimer=null;}
  mode='off'; $('bGo').textContent='▶ Start live GPS'; $('bDemo').textContent='▶ Demo drive (no GPS needed)';
  $('nav').style.display='none'; status(false,'Live GPS is off','Tap Start, then allow location in the browser');
}
</script></body></html>
"""

LIVE_CAM_HTML = r"""<!doctype html><html><head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap">
<style>
:root{--card:#FFFFFF;--ink:#202124;--muted:#5F6368;--line:#DADCE0;--blue:#1A73E8;--blue-ink:#FFFFFF;--chip:#E8F0FE;--shadow:0 1px 3px rgba(60,64,67,.3),0 4px 8px 3px rgba(60,64,67,.15)}
:root[data-theme="dark"]{--card:#202124;--ink:#E8EAED;--muted:#9AA0A6;--line:#3C4043;--blue:#8AB4F8;--blue-ink:#202124;--chip:#303134;--shadow:0 1px 3px rgba(0,0,0,.6),0 4px 8px 3px rgba(0,0,0,.35)}
*{box-sizing:border-box}
body{margin:0;background:transparent;color:var(--ink);font-family:Roboto,Arial,sans-serif}
.stage{position:relative;height:min(74vh,640px);min-height:380px;border-radius:14px;overflow:hidden;background:#101114;box-shadow:var(--shadow)}
video,#img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#101114}
#img{display:none}
#ov{position:absolute;inset:0;width:100%;height:100%}
#top{position:absolute;z-index:5;top:10px;left:10px;right:10px;display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:24px;background:var(--card);box-shadow:var(--shadow)}
#top .dot{width:11px;height:11px;border-radius:50%;background:#9AA0A6;flex:none}
#top.live .dot{background:#34A853;box-shadow:0 0 0 4px rgba(52,168,83,.25)}
#top .t1{font-weight:500;font-size:14px;line-height:1.2}#top .t2{font-size:12px;color:var(--muted)}
#nav{position:absolute;z-index:6;top:62px;left:10px;right:10px;display:none;align-items:center;gap:12px;padding:10px 14px;border-radius:14px;color:#fff;box-shadow:var(--shadow)}
#nav .ic{font-size:30px}#nav .big{font-size:24px;font-weight:700;line-height:1.05}#nav .sub{font-size:13px;opacity:.95}
#nav.z1{background:#F9AB00;color:#202124}#nav.z2{background:#E8710A}#nav.z3{background:#D93025;animation:pulse .6s infinite alternate}
@keyframes pulse{from{box-shadow:0 0 0 0 rgba(217,48,37,.6)}to{box-shadow:0 0 0 12px rgba(217,48,37,0)}}
#idle{position:absolute;inset:0;z-index:4;display:flex;align-items:center;justify-content:center;text-align:center;color:#E8EAED;padding:24px;font-size:15px;line-height:1.5}
.panel{background:var(--card);border-radius:14px;box-shadow:var(--shadow);padding:12px 14px;margin:10px 2px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button,.btn{font-family:inherit;font-size:14px;font-weight:500;border-radius:999px;padding:10px 16px;cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--blue)}
button.primary{background:var(--blue);color:var(--blue-ink);border-color:var(--blue)}
.stat{min-width:70px}.stat b{display:block;font-size:20px;line-height:1.1}.stat small{color:var(--muted);font-size:11.5px}
.sl{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:13px;margin-top:10px}.sl input{flex:1;accent-color:var(--blue)}
.log{margin-top:8px;font-size:13px}.log .it{display:flex;justify-content:space-between;gap:8px;padding:7px 0;border-top:1px solid var(--line)}
.log a{color:var(--blue);text-decoration:none;font-weight:500}.muted{color:var(--muted);font-size:12.5px}
#prog{height:4px;background:var(--line);border-radius:2px;overflow:hidden;margin-top:8px;display:none}#prog i{display:block;height:100%;width:0;background:var(--blue)}
</style></head><body>
<div class="stage">
  <video id="v" playsinline muted autoplay></video><img id="img" alt="">
  <canvas id="ov"></canvas>
  <div id="idle">Camera off.<br>Phone ko holder mein road ki taraf lagao, phir <b>&nbsp;Start camera&nbsp;</b> dabao.</div>
  <div id="top"><span class="dot"></span><div><div class="t1" id="t1">AI hazard detection is off</div><div class="t2" id="t2">Model not loaded yet</div></div></div>
  <div id="nav"><div class="ic">&#9888;</div><div><div class="big" id="nb"></div><div class="sub" id="ns"></div></div></div>
</div>
<div class="panel">
  <div class="row">
    <button class="primary" id="bStart" onclick="toggleCam()">&#9654; Start camera</button>
    <label class="btn" for="file">&#128247; Test with a photo</label><input id="file" type="file" accept="image/*" style="display:none">
    <button id="bSnd" onclick="toggleSound()">&#128266; Sound on</button>
  </div>
  <div id="prog"><i id="pb"></i></div>
  <div class="row" style="margin-top:12px">
    <div class="stat"><b id="sMs">&mdash;</b><small>ms / frame</small></div>
    <div class="stat"><b id="sN">0</b><small>detected now</small></div>
    <div class="stat"><b id="sLog">0</b><small>saved hazards</small></div>
    <div class="stat"><b id="sGps">off</b><small>GPS</small></div>
  </div>
  <div class="sl"><span>Confidence</span><input id="conf" type="range" min="15" max="80" value="40"><b id="cv">0.40</b></div>
  <div class="muted" style="margin-top:8px">Distance zone is an estimate from where the box sits in the frame (lower = closer). Phone ko windshield ke paas fix karke use karo. Drive karte waqt screen ko touch mat karo.</div>
</div>
<div class="panel">
  <div class="row" style="justify-content:space-between"><b>Auto-detected hazards (GPS tagged)</b><span><button onclick="dl()">&#11015; CSV</button> <button onclick="clearLog()">Clear</button></span></div>
  <div class="log" id="log"><div class="muted">Abhi koi hazard save nahi hua.</div></div>
</div>
<script src="https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/ort.all.min.js"></script>
<script>
const DARK=__DARK__, MODEL_BASE="__MODEL_BASE__", S=512;
document.documentElement.dataset.theme=DARK?'dark':'light';
const NAMES=['Pothole','Speed breaker'];
const $=id=>document.getElementById(id);
let sess=null, stream=null, running=false, snd=true, gps=null, wl=null, watchId=null, still=null;
let hist=[], lastAlert={}, lastLogged={}, log=[];
try{log=JSON.parse(localStorage.getItem('rg_log')||'[]')}catch(e){}

/* ---------- model loading (2 parts, cached on the phone) ---------- */
async function fetchPart(name,cache,cb){
  const url=MODEL_BASE+name; let r=cache&&await cache.match(url);
  if(!r){ r=await fetch(url); if(!r.ok) throw new Error('Model download failed: '+url+' ('+r.status+')'); if(cache) await cache.put(url,r.clone()); }
  return new Uint8Array(await r.arrayBuffer());
}
async function loadModel(){
  if(sess) return;
  $('prog').style.display='block'; $('t2').textContent='Downloading AI model (first time only, ~43 MB)...';
  let cache=null; try{cache=await caches.open('roadguard-model-v1')}catch(e){}
  const a=await fetchPart('rg_model.part1',cache); $('pb').style.width='45%';
  const b=await fetchPart('rg_model.part2',cache); $('pb').style.width='80%';
  const buf=new Uint8Array(a.length+b.length); buf.set(a,0); buf.set(b,a.length);
  ort.env.wasm.wasmPaths='https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/';
  let lastErr=null;
  for(const ep of ['webgpu','wasm']){
    try{
      $('t2').textContent='Starting AI ('+ep+')...';
      const s=await ort.InferenceSession.create(buf,{executionProviders:[ep],graphOptimizationLevel:'all'});
      await s.run({[s.inputNames[0]]:new ort.Tensor('float32',new Float32Array(3*S*S),[1,3,S,S])});   // warm-up doubles as a self-test
      s._ep=ep; sess=s; break;
    }catch(e){lastErr=e;sess=null;}
  }
  if(!sess) throw lastErr||new Error('Could not start the AI engine');
  $('pb').style.width='100%'; setTimeout(()=>$('prog').style.display='none',600);
}

/* ---------- inference ---------- */
const work=document.createElement('canvas'); work.width=work.height=S; const wctx=work.getContext('2d',{willReadFrequently:true});
function iou(a,b){const x1=Math.max(a.x1,b.x1),y1=Math.max(a.y1,b.y1),x2=Math.min(a.x2,b.x2),y2=Math.min(a.y2,b.y2);const i=Math.max(0,x2-x1)*Math.max(0,y2-y1);return i/((a.x2-a.x1)*(a.y2-a.y1)+(b.x2-b.x1)*(b.y2-b.y1)-i+1e-9);}
async function detect(src,sw,sh){
  const r=Math.min(S/sw,S/sh), nw=Math.round(sw*r), nh=Math.round(sh*r), ox=Math.floor((S-nw)/2), oy=Math.floor((S-nh)/2);
  wctx.fillStyle='rgb(114,114,114)'; wctx.fillRect(0,0,S,S); wctx.drawImage(src,0,0,sw,sh,ox,oy,nw,nh);
  const px=wctx.getImageData(0,0,S,S).data, n=S*S, f=new Float32Array(3*n);
  for(let i=0,j=0;i<n;i++,j+=4){f[i]=px[j]/255;f[n+i]=px[j+1]/255;f[2*n+i]=px[j+2]/255;}
  const t0=performance.now();
  const out=await sess.run({[sess.inputNames[0]]:new ort.Tensor('float32',f,[1,3,S,S])});
  const d=out[sess.outputNames[0]].data, N=out[sess.outputNames[0]].dims[2], thr=+$('conf').value/100, c=[];
  for(let i=0;i<N;i++){
    const s0=d[4*N+i], s1=d[5*N+i], s=Math.max(s0,s1); if(s<thr) continue;
    const cx=d[i],cy=d[N+i],w=d[2*N+i],h=d[3*N+i];
    c.push({cls:s1>s0?1:0,conf:s,x1:(cx-w/2-ox)/r,y1:(cy-h/2-oy)/r,x2:(cx+w/2-ox)/r,y2:(cy+h/2-oy)/r});
  }
  c.sort((a,b)=>b.conf-a.conf); const keep=[];
  for(const b of c){ if(keep.every(k=>k.cls!==b.cls||iou(k,b)<0.45)) keep.push(b); if(keep.length>=10) break; }
  keep.forEach(b=>{b.x1=Math.max(0,b.x1);b.y1=Math.max(0,b.y1);b.x2=Math.min(sw,b.x2);b.y2=Math.min(sh,b.y2);});
  return {boxes:keep,ms:performance.now()-t0};
}

/* ---------- drawing ---------- */
const ov=$('ov'), octx=ov.getContext('2d');
function draw(boxes,sw,sh){
  const W=ov.clientWidth,H=ov.clientHeight,dpr=window.devicePixelRatio||1; if(ov.width!==W*dpr){ov.width=W*dpr;ov.height=H*dpr;}
  octx.setTransform(dpr,0,0,dpr,0,0); octx.clearRect(0,0,W,H);
  const k=Math.min(W/sw,H/sh), ox=(W-sw*k)/2, oy=(H-sh*k)/2;
  boxes.forEach(b=>{
    const col=b.cls===0?'#EA4335':'#F9AB00', x=ox+b.x1*k,y=oy+b.y1*k,w=(b.x2-b.x1)*k,h=(b.y2-b.y1)*k;
    octx.lineWidth=3;octx.strokeStyle=col;octx.strokeRect(x,y,w,h);
    const t=NAMES[b.cls]+' '+Math.round(b.conf*100)+'%  '+b.zone.label; octx.font='500 13px Roboto,Arial';
    const tw=octx.measureText(t).width+12; octx.fillStyle=col; octx.fillRect(x,Math.max(0,y-22),tw,22);
    octx.fillStyle=b.cls===0?'#fff':'#202124'; octx.fillText(t,x+6,Math.max(15,y-6));
  });
}
function zoneOf(b,sh){const y=b.y2/sh; return y>=0.86?{z:3,label:'VERY CLOSE'}:y>=0.70?{z:2,label:'CLOSE'}:{z:1,label:'AHEAD'};}

/* ---------- alerts ---------- */
let ac=null;
function beep(n,f){if(!snd)return;try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();for(let k=0;k<n;k++){const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=f;o.connect(g);g.connect(ac.destination);const t=ac.currentTime+k*.2;g.gain.setValueAtTime(.2,t);g.gain.exponentialRampToValueAtTime(.001,t+.15);o.start(t);o.stop(t+.16);}}catch(e){}}
function say(t){if(snd&&'speechSynthesis' in window){speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance(t));}}
function toggleSound(){snd=!snd;$('bSnd').innerHTML=snd?'&#128266; Sound on':'&#128263; Sound off';}
let navT=null;
function banner(b){
  const n=$('nav'); n.className='z'+b.zone.z; n.style.display='flex';
  $('nb').textContent=NAMES[b.cls]+' '+b.zone.label.toLowerCase();
  $('ns').textContent=b.zone.z===3?'Slow down now!':b.zone.z===2?'Slow down':'Road par dhyan rakho';
  clearTimeout(navT); navT=setTimeout(()=>n.style.display='none',2200);
}
function handle(boxes){
  hist.push(boxes.map(b=>b.cls)); if(hist.length>3) hist.shift();
  const now=Date.now(); let top=null;
  boxes.forEach(b=>{ const seen=hist.filter(h=>h.includes(b.cls)).length; b.confirmed=seen>=2||running===false; if(b.confirmed&&(!top||b.zone.z>top.zone.z||(b.zone.z===top.zone.z&&b.conf>top.conf))) top=b; });
  if(!top) return;
  banner(top);
  const key=top.cls+'-'+top.zone.z;
  if(!lastAlert[key]||now-lastAlert[key]>4000){
    lastAlert[key]=now; beep(top.zone.z,top.zone.z===3?1100:880);
    say((top.cls===0?'Pothole':'Speed breaker')+' ahead.'+(top.zone.z>=2?' Slow down.':'')); if(navigator.vibrate) navigator.vibrate(top.zone.z===3?[200,100,200]:120);
  }
  // save a GPS-tagged record (once per hazard: same class, >25 m from the last saved one, or 20 s apart)
  if(running&&gps){
    const lg=lastLogged[top.cls];
    if(!lg||dist(lg.lat,lg.lon,gps.lat,gps.lon)>25||now-lg.t>20000){
      lastLogged[top.cls]={lat:gps.lat,lon:gps.lon,t:now};
      log.unshift({t:new Date().toISOString(),cls:NAMES[top.cls],conf:+top.conf.toFixed(2),lat:+gps.lat.toFixed(6),lon:+gps.lon.toFixed(6),acc:Math.round(gps.acc||0),kmh:gps.kmh}); log=log.slice(0,200); saveLog();
    }
  }
}
function dist(a,b,c,d){const R=6371000,r=x=>x*Math.PI/180,dl=r(c-a),dn=r(d-b),x=Math.sin(dl/2)**2+Math.cos(r(a))*Math.cos(r(c))*Math.sin(dn/2)**2;return R*2*Math.atan2(Math.sqrt(x),Math.sqrt(1-x));}
function saveLog(){try{localStorage.setItem('rg_log',JSON.stringify(log))}catch(e){} renderLog();}
function renderLog(){
  $('sLog').textContent=log.length; const el=$('log');
  el.innerHTML=log.length?log.slice(0,8).map(x=>'<div class="it"><span>'+(x.cls==='Pothole'?'&#128308;':'&#128993;')+' <b>'+x.cls+'</b> <span class="muted">'+Math.round(x.conf*100)+'% &bull; '+new Date(x.t).toLocaleTimeString()+'</span></span>'+(x.lat?'<a target="_blank" href="https://www.google.com/maps?q='+x.lat+','+x.lon+'">Map &#8599;</a>':'<span class="muted">no GPS</span>')+'</div>').join(''):'<div class="muted">Abhi koi hazard save nahi hua.</div>';
}
function clearLog(){log=[];lastLogged={};saveLog();}
function dl(){const rows=['time,type,confidence,lat,lon,accuracy_m,speed_kmh'].concat(log.map(x=>[x.t,x.cls,x.conf,x.lat,x.lon,x.acc,x.kmh].join(',')));const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\n')],{type:'text/csv'}));a.download='roadguard_detected_hazards.csv';a.click();}

/* ---------- GPS ---------- */
function startGPS(){ if(!navigator.geolocation||watchId!==null) return;
  watchId=navigator.geolocation.watchPosition(p=>{gps={lat:p.coords.latitude,lon:p.coords.longitude,acc:p.coords.accuracy,kmh:p.coords.speed!=null?Math.round(p.coords.speed*3.6):null};$('sGps').textContent=gps.kmh!=null?gps.kmh+' km/h':'on';},e=>{$('sGps').textContent='blocked';},{enableHighAccuracy:true,maximumAge:1000,timeout:20000});}
function stopGPS(){if(watchId!==null){navigator.geolocation.clearWatch(watchId);watchId=null;} gps=null; $('sGps').textContent='off';}

/* ---------- camera loop ---------- */
function status(live,a,b){$('top').classList.toggle('live',live);$('t1').textContent=a;$('t2').textContent=b;}
async function toggleCam(){ if(running){stopCam();return;} await startCam(); }
async function startCam(){
  try{
    $('bStart').disabled=true; await loadModel();
    stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:720}},audio:false});
    const v=$('v'); v.srcObject=stream; await v.play(); $('img').style.display='none'; v.style.display='block'; $('idle').style.display='none';
    try{wl=await navigator.wakeLock.request('screen')}catch(e){}
    running=true; hist=[]; startGPS(); $('bStart').innerHTML='&#9209; Stop camera'; $('bStart').disabled=false;
    status(true,'AI detection is ON','Engine: '+sess._ep+' • looking for potholes and speed breakers'); loop();
  }catch(e){
    $('bStart').disabled=false; status(false,'Could not start',(e.name==='NotAllowedError'?'Camera permission blocked: browser mein Camera allow karo. ':'')+(e.message||e));
  }
}
function stopCam(){ running=false; if(stream){stream.getTracks().forEach(t=>t.stop());stream=null;} try{wl&&wl.release()}catch(e){} stopGPS();
  octx.clearRect(0,0,ov.width,ov.height); $('nav').style.display='none'; $('idle').style.display='flex'; $('bStart').innerHTML='&#9654; Start camera'; status(false,'AI hazard detection is off','Camera stopped'); }
async function loop(){
  const v=$('v'); while(running){
    if(v.readyState>=2&&v.videoWidth){
      let r; try{ r=await detect(v,v.videoWidth,v.videoHeight);}catch(e){status(false,'AI error',e.message||String(e));running=false;break;}
      r.boxes.forEach(b=>b.zone=zoneOf(b,v.videoHeight)); draw(r.boxes,v.videoWidth,v.videoHeight); handle(r.boxes);
      $('sMs').textContent=Math.round(r.ms); $('sN').textContent=r.boxes.length;
    }
    await new Promise(res=>setTimeout(res,30));
  }
}
$('conf').oninput=e=>{$('cv').textContent=(e.target.value/100).toFixed(2); if(!running&&still) runStill();};
$('file').onchange=async e=>{
  const f=e.target.files[0]; if(!f) return;
  try{ if(running) stopCam(); await loadModel(); const im=$('img'); im.src=URL.createObjectURL(f); await im.decode(); still=im;
    $('v').style.display='none'; im.style.display='block'; $('idle').style.display='none'; await runStill(); }catch(err){status(false,'Could not test photo',err.message||err);}
};
async function runStill(){
  const im=still; const r=await detect(im,im.naturalWidth,im.naturalHeight); r.boxes.forEach(b=>b.zone=zoneOf(b,im.naturalHeight));
  draw(r.boxes,im.naturalWidth,im.naturalHeight); $('sMs').textContent=Math.round(r.ms); $('sN').textContent=r.boxes.length;
  status(false,'Photo test',r.boxes.length?(r.boxes.length+' hazard(s) found'):'Nothing detected • confidence kam karke dekho');
  if(r.boxes.length){const b=r.boxes[0]; banner(b);}
}
renderLog();
</script></body></html>
"""

MODEL_BASE_URL = "https://raw.githubusercontent.com/utkarshadley/Roadguard/main/"   # repo folder holding rg_model.part1 / rg_model.part2

# ------------------------- CHAPTER 1 -------------------------
if page == "01 | THE DRIVE":
    hero("CHAPTER 01 • DRIVER EXPERIENCE","THE DRIVE","Know the road ahead. RoadGuard turns road-risk information into timely driver awareness.")
    metric_row(
        ("ROAD AWARENESS","ON","GPS demo"),
        ("ALERT RANGE","600 m","Prototype radius"),
        ("HAZARD MARKERS","Meerut","User-supplied points"),
        ("MISSION","SAFER DRIVE","Stay alert")
    )
    st.subheader("Journey Control")
    st.markdown("Start the browser GPS demo to view your approximate position and nearby RoadGuard hazard pins.")
    rg_box("warn", "GPS and hazard alerts are a prototype. Pins are not independently verified official accident blackspots. Do not use this demo while driving.")
    if BLACKSPOT_PATH.exists():
        hazards=pd.read_csv(BLACKSPOT_PATH)
        st.caption(f"Loaded {len(hazards)} hazard/map records from {BLACKSPOT_PATH.as_posix()}")
        st.dataframe(hazards.head(12), width="stretch")
    else:
        rg_box("info", "Meerut hazard coordinate file not found yet. Chapter 2 can still show dataset analytics.")
    st.markdown("#### Browser GPS status panel")
    if components:
        components.html("""<meta name="color-scheme" content="__SCHEME__"><style>html,body{margin:0;background:transparent}</style>
        <div style="font-family:Roboto,Arial,sans-serif;background:__CARD__;color:__INK__;padding:20px;border-radius:14px;border:1px solid __LINE__;box-shadow:__SHADOW__">
          <div style="color:__BLUE__;font-weight:700;letter-spacing:2px;font-size:13px">LIVE JOURNEY SIGNAL</div>
          <p id="gpsstatus">GPS not started</p><p id="gpspos">Position: —</p>
          <button onclick="startGPS()" style="padding:10px 20px;background:__BLUE__;color:__BLUEINK__;border:0;border-radius:999px;font-weight:600;cursor:pointer">Enable GPS</button>
          <button onclick="stopGPS()" style="padding:10px 20px;background:__CARD__;color:__BLUE__;border:1px solid __LINE__;border-radius:999px;font-weight:600;cursor:pointer">Stop</button>
          <script>
          let wid=null;
          function startGPS(){
            let s=document.getElementById('gpsstatus'),p=document.getElementById('gpspos');
            if(!navigator.geolocation){s.innerText='Geolocation not supported';return;}
            s.innerText='Requesting browser permission...';
            wid=navigator.geolocation.watchPosition(pos=>{
              s.innerText='GPS signal active';
              p.innerText='Latitude: '+pos.coords.latitude.toFixed(5)+' | Longitude: '+pos.coords.longitude.toFixed(5)+' | Accuracy: '+Math.round(pos.coords.accuracy)+' m';
            },err=>{s.innerText='GPS unavailable: '+err.message;},{enableHighAccuracy:true,maximumAge:5000});
          }
          function stopGPS(){if(wid!==null)navigator.geolocation.clearWatch(wid);wid=null;document.getElementById('gpsstatus').innerText='GPS stopped';}
          </script>
        </div>""".replace("__CARD__", P["card"]).replace("__INK__", P["ink"]).replace("__LINE__", P["line"]).replace("__SHADOW__", P["shadow"]).replace("__BLUE__", P["blue"]).replace("__BLUEINK__", P["blue_ink"]).replace("__SCHEME__", P["scheme"]), height=230)
    st.subheader("AI Road Hazard Scan (pothole detection)")
    st.caption("Upload a road photo to detect potholes. Image-based demo, not continuous live camera monitoring. Speed breaker detection is planned as future work.")

    MODEL_PATH = next((p for p in (Path(__file__).parent / "models" / "best.pt", Path(__file__).parent / "best.pt") if p.exists()), Path(__file__).parent / "models" / "best.pt")

    @st.cache_resource
    def load_model():
        from ultralytics import YOLO
        return YOLO(str(MODEL_PATH))

    conf_thr = st.slider("Detection confidence", 0.10, 0.90, 0.25, 0.05)
    img = st.file_uploader("Upload road image", type=["jpg", "jpeg", "png"], key="drive_image")

    if img:
        st.image(img, caption="Uploaded road image", width="stretch")
        if st.button("Run AI Detection"):
            if not MODEL_PATH.exists():
                rg_box("err", f"Model file not found: {MODEL_PATH}")
            else:
                try:
                    from PIL import Image
                    from collections import Counter
                    model = load_model()
                    from PIL import ImageOps
                    image = ImageOps.exif_transpose(Image.open(img)).convert("RGB")   # phone photos: fix rotation
                    image.thumbnail((1280, 1280))                                      # big phone photos: save memory
                    with st.spinner("Detecting potholes..."):
                        result = model(image, conf=conf_thr, imgsz=640, verbose=False)
                    plotted = result[0].plot()[:, :, ::-1]  # BGR to RGB
                    st.image(plotted, caption="Detections", width="stretch")
                    names = result[0].names
                    classes = [names[int(c)] for c in result[0].boxes.cls]
                    if classes:
                        summary = ", ".join(f"{k} x{v}" for k, v in Counter(classes).items())
                        rg_box("ok", "Detected: " + summary)
                    else:
                        rg_box("warn", "No pothole detected. Try lowering the confidence slider.")
                except Exception as e:
                    import traceback
                    rg_box("err", f"Detection failed: {type(e).__name__}: {e}")
                    with st.expander("Technical details (send this to the developer)"):
                        st.code(traceback.format_exc())
# ------------------------- CHAPTER 2 -------------------------
elif page == "02 | CITY RISK MAP":
    hero("CHAPTER 02 • RISK INTELLIGENCE","CITY RISK MAP","Explore accident patterns, compare states and inspect mapped Meerut hazard candidates.")
    tab1,tab2,tab3=st.tabs(["Meerut Hazard Map","State Comparison","Accident Ranking"])
    with tab1:
        st.subheader("Meerut Road Hazard Intelligence")
        if BLACKSPOT_PATH.exists():
            mdf=pd.read_csv(BLACKSPOT_PATH)
            st.dataframe(mdf,width="stretch")
            lat=next((c for c in mdf.columns if "lat" in c.lower()),None)
            lon=next((c for c in mdf.columns if "lon" in c.lower()),None)
            name=next((c for c in mdf.columns if c.lower() in ["location","name","place"]),None)
            if lat and lon:
                mdf[lat]=pd.to_numeric(mdf[lat],errors="coerce")
                mdf[lon]=pd.to_numeric(mdf[lon],errors="coerce")
                plotdf=mdf.dropna(subset=[lat,lon])
                if not plotdf.empty:
                    _new_map = hasattr(px, "scatter_map")  # newer Plotly removed scatter_mapbox
                    fig=(px.scatter_map if _new_map else px.scatter_mapbox)(plotdf,lat=lat,lon=lon,hover_name=name if name else None,zoom=10,height=520)
                    fig.update_traces(marker=dict(size=14, color=P["pin"]))
                    # Esri street map = Google-Maps-like look, no API key. Dark vision uses Esri Dark Gray.
                    _tile = ("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
                             if dark else "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}")
                    _mk = "map" if _new_map else "mapbox"
                    fig.update_layout(**{f"{_mk}_style": "white-bg",
                                         f"{_mk}_layers": [dict(below="traces", sourcetype="raster", sourceattribution="Tiles © Esri", source=[_tile])]},
                                      paper_bgcolor=P["card"], font_color=P["ink"], margin={"l":0,"r":0,"t":0,"b":0})
                    st.plotly_chart(fig,width="stretch")
            rg_box("warn", "Map records are user-provided / candidate hazard locations, not certified police or MoRTH crash blackspots.")
        else:
            rg_box("info", "Expected data/meerut_blackspots_geocoded.csv. State-level accident dataset is available in other tabs.")
    with tab2:
        st.subheader("State-wise Accident Trend")
        chosen=[c for c in year_cols if c in df.columns]
        if chosen:
            long=df.melt(id_vars=[state_col],value_vars=chosen,var_name="Year",value_name="Accidents")
            fig=px.line(long,x="Year",y="Accidents",color=state_col,markers=True,title="Accidents by state across years",color_discrete_sequence=GOOGLE_SEQ)
            plotly_style(fig)
            st.plotly_chart(fig,width="stretch")
            selected=st.multiselect("Choose states to compare",df[state_col].astype(str).tolist(),default=([str(up[state_col])] if str(up[state_col]) in df[state_col].astype(str).tolist() else []))
            comp=df[df[state_col].astype(str).isin(selected)]
            if not comp.empty:
                fig2=px.bar(comp,x=state_col,y=chosen[-1],title=f"{chosen[-1]} comparison",color_discrete_sequence=[P["blue"]])
                plotly_style(fig2)
                st.plotly_chart(fig2,width="stretch")
        else:
            rg_box("warn", "Accident year columns are missing.")
    with tab3:
        st.subheader("2024 Accident Ranking")
        rank_col="2024 Ranking" if "2024 Ranking" in df.columns else None
        if rank_col:
            ranked=df.sort_values(rank_col)
        elif latest_col in df.columns:
            ranked=df.sort_values(latest_col,ascending=False)
        else:
            ranked=df
        st.dataframe(ranked,width="stretch")
        if latest_col in df.columns:
            top=ranked.head(10)
            fig=px.bar(top,x=state_col,y=latest_col,color=latest_col,title="Top 10 states / UTs by accident count",color_continuous_scale=P["scale"])
            plotly_style(fig)
            st.plotly_chart(fig,width="stretch")

# ------------------------- CHAPTER 3 -------------------------
elif page == "03 | REPORT TO REPAIR":
    hero("CHAPTER 03 • CITIZEN ACTION", "REPORT TO REPAIR",
         "Click a photo of the hazard. RoadGuard captures your location and emails the complaint with photo and map link.")

    cfg = email_settings()
    if cfg:
        st.markdown(f'<div class="rg-note">📧 Complaints are emailed to <b>{mask_email(cfg["receiver"])}</b>. '
                    f'This prototype does not forward them to any municipal authority automatically.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="rg-note rg-warn">⚠️ Email is not set up yet, so complaints will only show a preview. '
                    'Add your email in <b>.streamlit/secrets.toml</b> (steps are in the setup guide).</div>', unsafe_allow_html=True)

    st.markdown("""<div class="rg-steps">
      <div class="rg-step"><b>1</b>Click photo</div>
      <div class="rg-step"><b>2</b>Location auto-detects</div>
      <div class="rg-step"><b>3</b>Send complaint</div></div>""", unsafe_allow_html=True)

    # ---- Step 1: photo ----
    with st.container(border=True):
        st.markdown("#### 📷 Step 1 · Click a photo of the hazard")
        cam = st.camera_input("Open camera", key="rg_cam", label_visibility="collapsed")
        gal = st.file_uploader("Or upload a photo (on a phone this also opens the camera)",
                               type=["jpg", "jpeg", "png"], key="rg_gal")
        photo = cam if cam is not None else gal

    # ---- Step 2: location (turns on automatically once a photo exists) ----
    lat = lon = acc = None
    address = ""
    with st.container(border=True):
        st.markdown("#### 📍 Step 2 · Location")
        if photo is None:
            st.caption("Location switches on automatically as soon as you add a photo.")
        else:
            try:
                from streamlit_js_eval import get_geolocation
            except ImportError:
                get_geolocation = None
                rg_box("err", "Missing package. Run: pip install streamlit-js-eval")
            if get_geolocation:
                geo = get_geolocation(component_key="rg_geo")
                coords = (geo or {}).get("coords") if isinstance(geo, dict) else None
                if coords and coords.get("latitude") is not None:
                    lat, lon = float(coords["latitude"]), float(coords["longitude"])
                    acc = coords.get("accuracy")
                    address = reverse_geocode(round(lat, 4), round(lon, 4))
                elif isinstance(geo, dict) and geo.get("error"):
                    rg_box("warn", "Location was blocked. Allow location for this site in the browser (lock icon in the address bar) "
                                 "and reload, or type the landmark in Step 3.")
                else:
                    st.caption("Waiting for location… tap **Allow** in the browser prompt.")
        if lat is not None:
            maps_url = f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}"
            st.markdown(f"""<div class="rg-loc">
              <div><small>LATITUDE</small><strong>{lat:.5f}</strong></div>
              <div><small>LONGITUDE</small><strong>{lon:.5f}</strong></div>
              <div><small>ACCURACY</small><strong>{'~%d m' % acc if acc else 'n/a'}</strong></div></div>
              <a class="rg-link" href="{maps_url}" target="_blank">Open in Google Maps ↗</a>""", unsafe_allow_html=True)
            if address:
                st.caption(f"Nearby: {address}")
            st.map(pd.DataFrame({"lat": [lat], "lon": [lon]}), zoom=16, size=12, color=P["dot"])

    # ---- Step 3: details + send ----
    with st.container(border=True):
        st.markdown("#### ✉️ Step 3 · Details and send")
        with st.form("rg_report_form", clear_on_submit=False):
            landmark = st.text_input("Landmark / nearby place", placeholder="e.g. Ganga Nagar, near IIMT University gate")
            hazard = st.selectbox("Hazard type", ["Pothole", "Broken road surface", "Unmarked speed breaker",
                                                  "Poor street lighting", "Dangerous turn", "Waterlogging", "Other"])
            severity = st.radio("Risk level", ["Low", "Moderate", "High", "Critical"], index=2, horizontal=True)
            description = st.text_area("Describe the hazard", placeholder="Road direction, approximate size, visibility…")
            reporter = st.text_input("Your name / phone (optional)")
            submit = st.form_submit_button("Send complaint")

    if submit:
        if photo is None:
            rg_box("err", "Please click or upload a photo first.")
        elif lat is None and not landmark.strip():
            rg_box("err", "Location not detected. Allow location in the browser, or type the landmark.")
        else:
            now = datetime.now(IST)
            ref_id = "RG-" + now.strftime("%Y%m%d-%H%M%S")
            mime = getattr(photo, "type", None) or "image/jpeg"
            ext = "png" if "png" in mime else "jpg"
            msg = build_complaint_message(cfg or {"sender": "", "receiver": ""}, ref_id, hazard, severity, description,
                                          landmark, address, lat, lon, acc, reporter,
                                          photo.getvalue(), f"{ref_id}.{ext}", mime)
            if not cfg:
                import html as _html
                st.markdown('<div class="rg-box warn"><b>Preview only:</b> email is not configured, so nothing was sent.'
                            f'<div class="pre">{_html.escape(msg.get_body(preferencelist=("plain",)).get_content()).replace(chr(10), "<br>")}</div></div>',
                            unsafe_allow_html=True)
            else:
                try:
                    with st.spinner("Sending complaint…"):
                        send_complaint_email(cfg, msg)
                    st.markdown(f"""<div class="rg-ok"><h4>✅ Complaint sent</h4>
                        Reference <b>{ref_id}</b> was emailed to <b>{mask_email(cfg['receiver'])}</b> with the photo
                        {'and location link.' if lat is not None else 'and landmark.'}</div>""", unsafe_allow_html=True)
                except Exception as e:
                    rg_box("err", f"Email could not be sent: {e}. Check sender, app password and receiver in .streamlit/secrets.toml.")

# ------------------------- LIVE GPS ALERT -------------------------
elif page == "LIVE GPS ALERT":
    hero("LIVE TRACKING • DRIVER ALERTS","LIVE GPS ALERT",
         "Real-time location on the map. RoadGuard warns you as you approach a reported road hazard.")
    _hz = []
    if BLACKSPOT_PATH.exists():
        try:
            _m = pd.read_csv(BLACKSPOT_PATH)
            _la = next((c for c in _m.columns if "lat" in c.lower()), None)
            _lo = next((c for c in _m.columns if "lon" in c.lower()), None)
            _nm = next((c for c in _m.columns if c.lower() in ["location", "name", "place"]), None)
            if _la and _lo:
                _m[_la] = pd.to_numeric(_m[_la], errors="coerce"); _m[_lo] = pd.to_numeric(_m[_lo], errors="coerce")
                for i, r in enumerate(_m.dropna(subset=[_la, _lo]).itertuples(index=False), 1):
                    rr = r._asdict() if hasattr(r, "_asdict") else {}
                    _hz.append({"id": f"RG-{i:03d}", "name": str(rr.get(_nm, f"Hazard Point {i}")) if _nm else f"Hazard Point {i}",
                                "lat": float(rr[_la]), "lon": float(rr[_lo]), "type": "Reported Hazard"})
        except Exception:
            _hz = []
    if not _hz:
        _hz = [{"id": "RG-001", "name": "Hazard Point 1", "lat": 28.998283, "lon": 77.765311, "type": "Reported Hazard"},
               {"id": "RG-002", "name": "Hazard Point 2", "lat": 28.998052, "lon": 77.764946, "type": "Reported Hazard"},
               {"id": "RG-003", "name": "Hazard Point 3", "lat": 29.000046, "lon": 77.761645, "type": "Reported Hazard"},
               {"id": "RG-004", "name": "Hazard Point 4", "lat": 28.999516, "lon": 77.762796, "type": "Reported Hazard"}]
    st.caption(f"{len(_hz)} hazard points loaded. Tap **Start live GPS** and allow location. Away from Meerut? Use **Demo drive**. "
               "Prototype: do not use while driving.")
    components.html(LIVE_HTML.replace("__DARK__", "true" if dark else "false").replace("__HAZARDS__", json.dumps(_hz)),
                    height=700, scrolling=False)

# ------------------------- LIVE CAMERA DETECT -------------------------
elif page == "LIVE CAMERA DETECT":
    hero("AUTO DETECTION • CAMERA","LIVE CAMERA DETECT",
         "Mount the phone on the dashboard. RoadGuard watches the road and warns you before a pothole or speed breaker.")
    rg_box("warn", "Prototype: fix the phone in a holder before driving and do not touch the screen while the vehicle is moving. "
                   "First start downloads the AI model once (about 43 MB) and keeps it on the phone.")
    components.html(LIVE_CAM_HTML.replace("__DARK__", "true" if dark else "false").replace("__MODEL_BASE__", MODEL_BASE_URL),
                    height=1250, scrolling=True)

# ------------------------- CHAPTER 4 -------------------------
elif page == "04 | FOR THE COUNTRY":
    hero("CHAPTER 04 • NATIONAL IMPACT","FOR THE COUNTRY","Accident intelligence can help turn historical data into awareness, prevention priorities and safer journeys.")
    st.markdown("### Uttar Pradesh • Road Accident Snapshot")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("2024 accidents",f"{latest:,.0f}")
    c2.metric("2023 accidents",f"{prev:,.0f}")
    c3.metric("Year-over-year change",f"{change:+.1f}%")
    c4.metric("Dataset coverage","2020–2024")
    if year_cols:
        vals=[float(up.get(c,0) or 0) for c in year_cols if c in df.columns]
        labs=[c.replace(" Accidents","") for c in year_cols if c in df.columns]
        fig=px.area(x=labs,y=vals,markers=True,title="Uttar Pradesh accident trend",color_discrete_sequence=[P["blue"]])
        plotly_style(fig)
        st.plotly_chart(fig,width="stretch")
    st.markdown("### A prevention-first mission")
    st.write("• Make risk information easier to understand")
    st.write("• Encourage drivers to slow down near hazards")
    st.write("• Support evidence-led road safety planning")
    st.write("• Help citizens flag road hazards for review")
    st.caption("Statistics shown are from the loaded state-level dataset. They do not establish individual Meerut road risk.")

# ------------------------- DATA EXPLORER -------------------------
elif page == "DATA EXPLORER":
    hero("DATA LAB • EXPLORE THE SOURCE","DATA EXPLORER","Inspect the dataset, filter records and export a clean table for further analysis.")
    st.caption(f"Source: {DATA_PATH.as_posix()} | Rows: {len(df)} | Columns: {len(df.columns)}")
    search=st.text_input("Search state / record")
    view=df.copy()
    if search:
        view=view[view.astype(str).apply(lambda row: row.str.contains(search,case=False,na=False)).any(axis=1)]
    st.dataframe(view,width="stretch",height=520)
    st.download_button("Download filtered CSV",view.to_csv(index=False).encode("utf-8"),"roadguard_filtered_data.csv","text/csv")
    st.subheader("Dataset profile")
    st.write({"rows":len(df),"columns":len(df.columns),"missing_cells":int(df.isna().sum().sum())})
    st.bar_chart(df.isna().sum(), color=P["blue"])