import streamlit as st
import pandas as pd
import json, io, uuid, math
from datetime import date, datetime, timedelta
from html import escape

st.set_page_config(page_title="CivilAI Nepal Professional Edition — Phase 6", page_icon="🏗️", layout="wide", initial_sidebar_state="expanded")

# Keep authentication across a browser refresh using encrypted browser cookies.
# Set COOKIE_PASSWORD in Streamlit Secrets to a long, random private value.
try:
    from streamlit_cookies_manager import EncryptedCookieManager
except ImportError:
    st.error("Missing dependency: streamlit-cookies-manager. Add it to requirements.txt and reboot the app.")
    st.stop()

cookie_password = st.secrets.get("COOKIE_PASSWORD", "")
if not cookie_password:
    st.error("Login persistence is not configured yet. Add COOKIE_PASSWORD to Streamlit Secrets.")
    st.code('COOKIE_PASSWORD = "PASTE_A_LONG_RANDOM_PRIVATE_VALUE_HERE"', language="toml")
    st.stop()

civilai_cookies = EncryptedCookieManager(
    prefix="civilai_nepal/",
    password=cookie_password
)
if not civilai_cookies.ready():
    st.stop()

def save_auth_cookies(access_token, refresh_token):
    civilai_cookies["access_token"] = access_token or ""
    civilai_cookies["refresh_token"] = refresh_token or ""
    civilai_cookies.save()

def clear_auth_cookies():
    civilai_cookies["access_token"] = ""
    civilai_cookies["refresh_token"] = ""
    civilai_cookies.save()
APP_RELEASE = "CivilAI Nepal Professional Edition — Combined Phase 5C + 5D + 6"

# ----------------------------- THEME ---------------------------------
# Choose System to follow the device/browser appearance preference.
appearance = st.sidebar.selectbox(
    "🎨 Appearance",
    ["System", "Light", "Dark"],
    index=0,
    key="civilai_appearance",
    help="System follows your device appearance setting when supported by your browser."
)

if appearance == "Dark":
    page_bg, panel_bg, panel_alt = "#0b1220", "#111c2e", "#17263b"
    text_color, muted_color, border_color = "#e7eef8", "#a9bad0", "#2a3b52"
    input_bg, metric_value, table_bg = "#17263b", "#f3f7fc", "#111c2e"
elif appearance == "System":
    page_bg, panel_bg, panel_alt = ("var(--civilai-page-bg)", "var(--civilai-panel-bg)", "var(--civilai-panel-alt)")
    text_color, muted_color, border_color = ("var(--civilai-text)", "var(--civilai-muted)", "var(--civilai-border)")
    input_bg, metric_value, table_bg = ("var(--civilai-input)", "var(--civilai-metric)", "var(--civilai-table)")
else:
    page_bg, panel_bg, panel_alt = "#f4f8fc", "#ffffff", "#edf3f8"
    text_color, muted_color, border_color = "#18324a", "#60758a", "#dce7f0"
    input_bg, metric_value, table_bg = "#ffffff", "#123653", "#ffffff"

st.markdown(f"""<style>
:root {{
  --civilai-page-bg:#f4f8fc; --civilai-panel-bg:#ffffff;
  --civilai-panel-alt:#edf3f8; --civilai-text:#18324a;
  --civilai-muted:#60758a; --civilai-border:#dce7f0;
  --civilai-input:#ffffff; --civilai-metric:#123653; --civilai-table:#ffffff;
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --civilai-page-bg:#0b1220; --civilai-panel-bg:#111c2e;
    --civilai-panel-alt:#17263b; --civilai-text:#e7eef8;
    --civilai-muted:#a9bad0; --civilai-border:#2a3b52;
    --civilai-input:#17263b; --civilai-metric:#f3f7fc; --civilai-table:#111c2e;
  }}
}}
:root {{--navy:#10243a;--blue:#1769aa;--cyan:#12a6a6;--gold:#f0ad4e;--page-bg:{page_bg};--panel-bg:{panel_bg};--text-color:{text_color};--muted-color:{muted_color};--border-color:{border_color};--input-bg:{input_bg};}}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"] {{background:{page_bg};color:{text_color};}}
[data-testid="stHeader"] {{background:transparent;}}
.block-container,.stMarkdown,.stMarkdown p,.stMarkdown li,.stText,label,[data-testid="stWidgetLabel"] p {{color:{text_color};}}
[data-testid="stCaptionContainer"] {{color:{muted_color};}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,#10243a,#173e5d);color:white;}}
[data-testid="stSidebar"] * {{color:white;}}
.hero {{padding:22px 26px;border-radius:18px;background:linear-gradient(115deg,#10243a,#1769aa,#12a6a6);color:white;margin-bottom:18px;}}
.hero h1 {{color:white;margin:0;font-size:30px;}} .hero p {{color:#e8f5ff;margin:6px 0 0;}}
.kpi {{background:{panel_bg};border:1px solid {border_color};border-radius:14px;padding:16px;box-shadow:0 3px 12px rgba(0,0,0,.10);}}
.kpi small {{color:{muted_color};}} .kpi strong {{display:block;font-size:25px;color:{metric_value};margin-top:4px;}}
.section {{color:{text_color};border-bottom:2px solid #12a6a6;padding-bottom:6px;margin-top:10px;}}
.stButton>button,[data-testid="stFormSubmitButton"] button {{border-radius:9px;border:0;background:linear-gradient(90deg,#1769aa,#12a6a6);color:white;font-weight:600;}}
div[data-testid="stMetric"] {{background:{panel_bg};color:{text_color};padding:12px;border-radius:12px;border:1px solid {border_color};}}
div[data-testid="stMetric"] label,div[data-testid="stMetric"] [data-testid="stMetricLabel"] {{color:{muted_color}!important;}}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {{color:{metric_value}!important;}}
.stTextInput input,.stNumberInput input,.stTextArea textarea,[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div {{background-color:{input_bg}!important;color:{text_color}!important;border-color:{border_color}!important;}}
[data-baseweb="popover"],[role="listbox"] {{background-color:{panel_bg}!important;color:{text_color}!important;}}
.stTabs [data-baseweb="tab"] {{color:{text_color};}}
[data-testid="stExpander"] {{background:{panel_bg};border:1px solid {border_color};border-radius:10px;}}
[data-testid="stDataFrame"],[data-testid="stTable"] {{background:{table_bg};color:{text_color};border:1px solid {border_color};border-radius:8px;}}
hr {{border-color:{border_color};}}

/* Premium CivilAI visual layer */
html, body, [class*="css"] {{
  font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
}}
.block-container {{
  max-width: 1500px;
  padding-top: 1.5rem;
  padding-bottom: 3rem;
}}
.hero {{
  position: relative;
  overflow: hidden;
  padding: 30px 32px;
  border: 1px solid rgba(255,255,255,.16);
  box-shadow: 0 12px 30px rgba(10,35,60,.18);
}}
.hero:after {{
  content: "🏗️";
  position: absolute;
  right: 34px;
  top: 8px;
  font-size: 76px;
  opacity: .14;
  transform: rotate(-9deg);
}}
.hero h1 {{ letter-spacing: -.6px; font-weight: 800; }}
.hero p {{ font-size: 14px; letter-spacing: .2px; }}
.section {{
  font-size: 1.16rem;
  font-weight: 750;
  letter-spacing: -.2px;
  padding: 0 0 9px 2px;
  margin: 1.4rem 0 .9rem;
}}
.kpi {{
  min-height: 104px;
  transition: transform .18s ease, box-shadow .18s ease;
}}
.kpi:hover {{
  transform: translateY(-2px);
  box-shadow: 0 9px 22px rgba(10,35,60,.14);
}}
.kpi small {{
  text-transform: uppercase;
  font-size: 11px;
  letter-spacing: .8px;
  font-weight: 700;
}}
.kpi strong {{ font-size: clamp(20px, 2vw, 27px); }}
[data-testid="stSidebar"] {{
  border-right: 1px solid rgba(255,255,255,.12);
}}
[data-testid="stSidebar"] [data-testid="stRadio"] > div {{
  gap: 5px;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label {{
  padding: 7px 9px;
  border-radius: 8px;
  transition: background .15s ease;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
  background: rgba(255,255,255,.13);
}}
.stButton > button, [data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button {{
  min-height: 42px;
  padding: 0 16px;
  border-radius: 10px;
  box-shadow: 0 3px 9px rgba(23,105,170,.16);
  transition: transform .15s ease, filter .15s ease, box-shadow .15s ease;
}}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {{
  filter: brightness(1.08);
  transform: translateY(-1px);
  box-shadow: 0 6px 15px rgba(23,105,170,.22);
}}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {{
  border-radius: 13px;
}}
[data-testid="stMetric"] {{
  box-shadow: 0 3px 12px rgba(0,0,0,.07);
}}
[data-testid="stTabs"] [data-baseweb="tab-list"] {{
  gap: 7px;
}}
[data-testid="stTabs"] [data-baseweb="tab"] {{
  border-radius: 9px 9px 0 0;
  padding: 9px 14px;
  font-weight: 650;
}}
[data-testid="stExpander"] summary {{
  font-weight: 650;
}}
[data-testid="stDataFrame"], [data-testid="stTable"] {{
  overflow: hidden;
}}
[data-testid="stDataFrame"] [role="grid"],
[data-testid="stDataFrame"] canvas {{
  border-radius: 8px;
}}
input, textarea {{
  border-radius: 8px !important;
}}
[data-baseweb="select"] > div {{
  border-radius: 8px !important;
}}
[data-testid="stAlert"] {{
  border-radius: 10px;
}}
a {{ text-decoration-thickness: 1px; text-underline-offset: 3px; }}
@media (max-width: 700px) {{
  .block-container {{ padding: 1rem .8rem 2rem; }}
  .hero {{ padding: 22px 18px; }}
  .hero h1 {{ font-size: 24px; }}
  .hero:after {{ right: 12px; top: 12px; font-size: 48px; }}
  .kpi {{ padding: 12px; min-height: 88px; }}
}}
</style>""", unsafe_allow_html=True)

# ---------------------- SUPABASE AUTH & CLOUD WORKSPACE ----------------------
# Configure SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.
# Use the Supabase publishable/anon key only; never put a service-role key here.
def get_supabase_client():
    try:
        from supabase import create_client
        url = st.secrets.get("SUPABASE_URL", "")
        key = st.secrets.get("SUPABASE_KEY", "")
    except Exception:
        url, key = "", ""
    if not url or not key:
        return None
    try:
        return create_client(url, key)
    except Exception as exc:
        st.error(f"Could not connect to Supabase: {exc}")
        return None

supabase = get_supabase_client()
if supabase is None:
    st.error("Supabase is not configured. Add SUPABASE_URL and SUPABASE_KEY in Streamlit App → Settings → Secrets.")
    st.code('[supabase]\nSUPABASE_URL = "https://YOUR_PROJECT.supabase.co"\nSUPABASE_KEY = "YOUR_PUBLISHABLE_OR_ANON_KEY"', language="toml")
    st.stop()

# Restore tokens from encrypted browser cookies after a full page refresh.
if not st.session_state.get("civilai_access_token") or not st.session_state.get("civilai_refresh_token"):
    cookie_access = civilai_cookies.get("access_token", "")
    cookie_refresh = civilai_cookies.get("refresh_token", "")
    if cookie_access and cookie_refresh:
        st.session_state.civilai_access_token = cookie_access
        st.session_state.civilai_refresh_token = cookie_refresh

# Validate/refresh the Supabase session and persist any rotated tokens.
if st.session_state.get("civilai_access_token") and st.session_state.get("civilai_refresh_token"):
    try:
        supabase.auth.set_session(
            st.session_state.civilai_access_token,
            st.session_state.civilai_refresh_token
        )
        active_session = supabase.auth.get_session()
        if active_session:
            st.session_state.civilai_access_token = active_session.access_token
            st.session_state.civilai_refresh_token = active_session.refresh_token
            save_auth_cookies(active_session.access_token, active_session.refresh_token)
        if not st.session_state.get("civilai_user"):
            active_user = supabase.auth.get_user()
            if active_user and active_user.user:
                st.session_state.civilai_user = {
                    "id": active_user.user.id,
                    "email": active_user.user.email
                }
    except Exception:
        st.session_state.pop("civilai_access_token", None)
        st.session_state.pop("civilai_refresh_token", None)
        st.session_state.pop("civilai_user", None)
        clear_auth_cookies()

if not st.session_state.get("civilai_user"):
    st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Secure cloud workspace • Sign in or create an account</p></div>', unsafe_allow_html=True)
    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("civilai_login_form"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Sign in", use_container_width=True)
        if login_submit:
            try:
                result = supabase.auth.sign_in_with_password({"email": login_email.strip(), "password": login_password})
                if result.user and result.session:
                    st.session_state.civilai_user = {"id": result.user.id, "email": result.user.email}
                    st.session_state.civilai_access_token = result.session.access_token
                    st.session_state.civilai_refresh_token = result.session.refresh_token
                    save_auth_cookies(result.session.access_token, result.session.refresh_token)
                    st.rerun()
            except Exception as exc:
                st.error(f"Sign in failed: {exc}")
    with signup_tab:
        with st.form("civilai_signup_form"):
            signup_name = st.text_input("Your name")
            signup_company = st.text_input("Company / consultancy name", value="My Civil Engineering Company")
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input("Create password (minimum 8 characters)", type="password", key="signup_password")
            signup_submit = st.form_submit_button("Create secure account", use_container_width=True)
        if signup_submit:
            if not signup_name.strip() or not signup_company.strip() or not signup_email.strip() or len(signup_password) < 8:
                st.error("Please complete all fields. Password must contain at least 8 characters.")
            else:
                try:
                    result = supabase.auth.sign_up({"email": signup_email.strip(), "password": signup_password,
                                                    "options": {"data": {"full_name": signup_name.strip()}}})
                    if result.user and result.session:
                        st.session_state.civilai_user = {"id": result.user.id, "email": result.user.email}
                        st.session_state.civilai_access_token = result.session.access_token
                        st.session_state.civilai_refresh_token = result.session.refresh_token
                        save_auth_cookies(result.session.access_token, result.session.refresh_token)
                        st.session_state.civilai_new_company = signup_company.strip()
                        st.rerun()
                    else:
                        st.success("Account created. Check your email to confirm it, then return here and sign in.")
                except Exception as exc:
                    st.error(f"Account creation failed: {exc}")
    st.info("Your projects and company workspace are stored in your Supabase cloud database. Each signed-in user can access only companies they belong to.")
    st.stop()

# Resolve the user's company memberships; first-time users create their own company.
user_id = st.session_state.civilai_user["id"]
try:
    membership_response = (
        supabase.table("company_members")
        .select("company_id, role, companies(name)")
        .eq("user_id", user_id)
        .execute()
    )
    memberships = getattr(membership_response, "data", None) if membership_response is not None else None
    memberships = memberships or []
except Exception as exc:
    st.error(f"Could not load company memberships. Run supabase_setup.sql first. Details: {exc}")
    st.stop()

if not memberships:
    st.markdown('<div class="hero"><h1>Set up your company workspace</h1><p>Create your company space to begin saving projects in the cloud.</p></div>', unsafe_allow_html=True)
    first_company = st.text_input("Company / consultancy name", value=st.session_state.get("civilai_new_company", "CivilAI Nepal"))
    if st.button("Create company workspace", type="primary"):
        try:
            supabase.rpc("create_civilai_company", {"company_name": first_company.strip()}).execute()
            st.success("Company workspace created.")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not create company. Check that supabase_setup.sql has been run. Details: {exc}")
    if st.button("Sign out"):
        try: supabase.auth.sign_out()
        except Exception: pass
        clear_auth_cookies()
        for k in ["civilai_user", "civilai_access_token", "civilai_refresh_token"]: st.session_state.pop(k, None)
        st.rerun()
    st.stop()

membership_labels = []
for m in memberships:
    company_data = m.get("companies") or {}
    membership_labels.append((m["company_id"], company_data.get("name", "Company"), m.get("role", "member")))
if len(membership_labels) == 1:
    selected_company_id, selected_company_name, selected_role = membership_labels[0]
else:
    labels = {f"{name} ({role})": (cid, name, role) for cid, name, role in membership_labels}
    chosen_label = st.sidebar.selectbox("Company workspace", list(labels.keys()))
    selected_company_id, selected_company_name, selected_role = labels[chosen_label]
st.session_state.civilai_company_id = selected_company_id
st.session_state.civilai_company_name = selected_company_name
st.sidebar.caption(f"Signed in: {st.session_state.civilai_user.get('email', '')}")
st.sidebar.caption(f"Workspace: {selected_company_name} • {selected_role}")
if st.sidebar.button("Sign out", key="civilai_signout"):
    try: supabase.auth.sign_out()
    except Exception: pass
    clear_auth_cookies()
    for k in ["civilai_user", "civilai_access_token", "civilai_refresh_token", "civilai_company_id", "cloud_workspace_loaded"]:
        st.session_state.pop(k, None)
    st.rerun()

# ----------------------------- STATE ---------------------------------
def init_state():
    defaults = {
        "projects": [], "boq": [], "expenses": [], "quotes": [], "company": {"name":"CivilAI Nepal", "address":"Nepal", "phone":"", "email":""},
        "rates": [
            {"Item":"Cement (50 kg bag)","Unit":"bag","Rate":900.0,"Category":"Material"},
            {"Item":"Sand","Unit":"m³","Rate":2200.0,"Category":"Material"},
            {"Item":"Aggregate","Unit":"m³","Rate":2600.0,"Category":"Material"},
            {"Item":"Reinforcement steel","Unit":"kg","Rate":115.0,"Category":"Material"},
            {"Item":"Bricks","Unit":"piece","Rate":18.0,"Category":"Material"},
            {"Item":"Skilled labour","Unit":"day","Rate":1500.0,"Category":"Labour"},
            {"Item":"Unskilled labour","Unit":"day","Rate":1000.0,"Category":"Labour"},
            {"Item":"Excavation","Unit":"m³","Rate":450.0,"Category":"Work"},
            {"Item":"PCC 1:4:8","Unit":"m³","Rate":9500.0,"Category":"Work"},
            {"Item":"RCC 1:2:4","Unit":"m³","Rate":14500.0,"Category":"Work"},
        ],
        "schedule": [], "drawings": [], "drawing_measurements": [], "water_items": [], "drain_items": [],
        "building_items": [], "irrigation_items": [], "workforce": [], "equipment": [],
        "procurement": [], "quality_logs": [], "safety_logs": [], "tender_records": [],
        "risk_register": [], "rfi_register": [], "variation_orders": [], "document_register": [], "daily_site_diary": [], "engineering_calculations": []
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init_state()

# Load the selected company's persistent workspace after defaults are initialized.
workspace_keys = ["projects", "boq", "expenses", "quotes", "company", "rates", "schedule", "drawings", "drawing_measurements", "water_items", "drain_items", "building_items", "irrigation_items", "workforce", "equipment", "procurement", "quality_logs", "safety_logs", "tender_records", "risk_register", "rfi_register", "variation_orders", "document_register", "daily_site_diary", "engineering_calculations"]
load_key = f"{st.session_state.civilai_company_id}"
if st.session_state.get("cloud_workspace_loaded") != load_key:
    try:
        # Avoid maybe_single(): some client/server combinations return None for an
        # empty result, which makes chaining .data raise the reported NoneType error.
        workspace_response = (
            supabase.table("civilai_workspaces")
            .select("workspace_data")
            .eq("company_id", st.session_state.civilai_company_id)
            .limit(1)
            .execute()
        )
        workspace_rows = getattr(workspace_response, "data", None) if workspace_response is not None else None
        saved = workspace_rows[0] if isinstance(workspace_rows, list) and workspace_rows else None
        if saved and isinstance(saved.get("workspace_data"), dict):
            for key in workspace_keys:
                if key in saved["workspace_data"]:
                    st.session_state[key] = saved["workspace_data"][key]
        else:
            # A new company has no saved workspace row yet; initialize it locally.
            st.session_state.company["name"] = st.session_state.civilai_company_name
        st.session_state.cloud_workspace_loaded = load_key
    except Exception as exc:
        st.error(f"Could not load cloud workspace: {exc}")
        st.caption("Check that the civilai_workspaces table exists and that the signed-in user is a member of this company.")
        st.stop()

# ----------------------------- HELPERS ---------------------------------
def money(x):
    try: return f"NPR {float(x):,.2f}"
    except: return "NPR 0.00"
def df_download(df, name):
    data = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Download CSV", data, file_name=name, mime="text/csv", key=f"csv_{name}_{len(data)}")
def add_boq(item, unit, qty, rate, category="General", project=""):
    qty=float(qty); rate=float(rate)
    st.session_state.boq.append({"ID":str(uuid.uuid4())[:8],"Project":project,"Category":category,"Description":item,"Unit":unit,"Quantity":qty,"Rate (NPR)":rate,"Amount (NPR)":qty*rate})
def show_boq():
    if not st.session_state.boq:
        st.info("No BOQ items added yet."); return
    df=pd.DataFrame(st.session_state.boq)
    st.dataframe(df, use_container_width=True, hide_index=True)
    total=float(df["Amount (NPR)"].sum())
    st.metric("BOQ Total",money(total))
    c1,c2=st.columns(2)
    with c1: df_download(df,"civilai_boq.csv")
    with c2:
        if st.button("Clear BOQ", key="clear_boq"):
            st.session_state.boq=[]; st.rerun()
def pdf_bytes(title, paragraphs, table_df=None):
    """Build a PDF report and return its bytes; errors are shown in the app."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        )

        buffer = io.BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )
        styles = getSampleStyleSheet()
        company_name = st.session_state.company.get("name", "CivilAI Nepal")
        story = [
            Paragraph(escape(str(company_name)), styles["Title"]),
            Paragraph(escape(str(title)), styles["Heading2"]),
            Spacer(1, 8),
        ]
        for paragraph in paragraphs:
            story.append(Paragraph(escape(str(paragraph)), styles["BodyText"]))
            story.append(Spacer(1, 5))

        if table_df is not None and not table_df.empty:
            table_data = [list(map(str, table_df.columns))]
            table_data.extend(table_df.astype(str).values.tolist())
            report_table = Table(table_data, repeatRows=1)
            report_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1769aa")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(report_table)

        document.build(story)
        return buffer.getvalue()
    except Exception as exc:
        st.error(
            f"PDF generation failed: {exc}. "
            "Check that requirements.txt includes reportlab."
        )
        return None

def rate_lookup(item):
    for r in st.session_state.rates:
        if r["Item"].lower()==item.lower(): return float(r["Rate"])
    return 0.0

def section(title, help_text=None):
    st.markdown(f'<h3 class="section">{escape(title)}</h3>',unsafe_allow_html=True)
    if help_text: st.caption(help_text)

# ----------------------------- SIDEBAR ---------------------------------
DEPARTMENT_PAGES = {
    "🏠 Building & House Construction": ["Building & House Construction", "RCC Calculator", "Material Calculators", "Drawing Takeoff"],
    "🛣️ Road & Highway": ["Road & Highway Estimation", "Surveying Tools", "Drainage & Sewerage"],
    "🌉 Bridge & Structures": ["Bridge Estimation", "RCC Calculator", "Surveying Tools"],
    "💧 Water Supply & Irrigation": ["Water Supply Estimation", "Irrigation Estimation", "Drainage & Sewerage"],
    "📐 Surveying & GIS": ["Surveying Tools", "Drawing Takeoff"],
    "👷 Construction & Site Management": ["Project Management", "Project Schedule", "Contractor & Workforce", "Equipment Management", "Quality & Safety", "Material Procurement", "Expense Management"],
    "💰 Estimation, Finance & Tender": ["BOQ Generator", "Project Cost Estimator", "Nepal Rate Library", "Quotation Generator", "Tender & Contract", "PDF Reports", "Advanced Reports"],
    "🏢 Company & Administration": ["Dashboard", "Professional Dashboard", "Company Settings", "AI Assistant"],
    "🚀 Phase 5C / 5D / Phase 6": ["Phase 6 Portfolio Control", "Engineering Calculators Pro", "Risk & Issue Register", "RFI & Technical Queries", "Variation & Change Orders", "Document Register", "Daily Site Diary"]
}
MODULES = sorted(set(x for pages in DEPARTMENT_PAGES.values() for x in pages) | {"Dashboard", "Project Management", "BOQ Generator", "Project Cost Estimator", "Material Calculators", "Nepal Rate Library", "PDF Reports", "Quotation Generator", "Drawing Takeoff", "Project Schedule", "Expense Management", "Company Settings", "RCC Calculator", "Road & Highway Estimation", "Bridge Estimation", "Surveying Tools", "Water Supply Estimation", "Drainage & Sewerage", "Advanced Reports", "Professional Dashboard", "AI Assistant"})
st.sidebar.markdown("# 🏗️ CivilAI Nepal")
st.sidebar.caption("Integrated Construction Engineering & Management Platform")
PORTFOLIO_HOME = "🏠 Portfolio Home"
DEPARTMENT_ICONS = {
    "🏠 Building & House Construction": ("🏠", "Building design, RCC, materials and drawing takeoff"),
    "🛣️ Road & Highway": ("🛣️", "Road estimation, surveying and drainage"),
    "🌉 Bridge & Structures": ("🌉", "Bridge works, structural estimation and RCC"),
    "💧 Water Supply & Irrigation": ("💧", "Water supply, irrigation and sewerage systems"),
    "📐 Surveying & GIS": ("📐", "Survey tools, measurements and drawing quantities"),
    "👷 Construction & Site Management": ("👷", "Projects, schedules, workforce, equipment and site controls"),
    "💰 Estimation, Finance & Tender": ("💰", "BOQ, cost estimates, Nepal rates, quotations and tenders"),
    "🏢 Company & Administration": ("🏢", "Company workspace, dashboards, settings and AI assistant"),
    "🚀 Phase 5C / 5D / Phase 6": ("🚀", "Portfolio control, engineering tools, risks, RFIs and site diary"),
}

DEPARTMENT_OVERVIEW = "📌 Department Overview"

def open_portfolio_department(dept):
    st.session_state["civilai_department_selector_v2"] = dept
    st.session_state["civilai_department_module_selector_v2"] = DEPARTMENT_OVERVIEW

def open_department_module(module, dept=None):
    if dept:
        st.session_state["civilai_department_selector_v2"] = dept
    st.session_state["civilai_department_module_selector_v2"] = module

st.sidebar.markdown("# 🏗️ CivilAI Nepal")
st.sidebar.caption("Integrated Construction Engineering & Management Platform")
nav_options = [PORTFOLIO_HOME] + list(DEPARTMENT_PAGES.keys())
# Start every new Streamlit session on the main portfolio home.
# Department navigation remains available after the user clicks a department card.
if "civilai_department_selector_v2" not in st.session_state:
    st.session_state["civilai_department_selector_v2"] = PORTFOLIO_HOME
department = st.sidebar.selectbox("PORTFOLIO / DEPARTMENT", nav_options, key="civilai_department_selector_v2")
if department == PORTFOLIO_HOME:
    page = "Portfolio Home"
else:
    page_options = [DEPARTMENT_OVERVIEW] + list(dict.fromkeys(DEPARTMENT_PAGES[department]))
    current_module = st.session_state.get("civilai_department_module_selector_v2", DEPARTMENT_OVERVIEW)
    module_index = page_options.index(current_module) if current_module in page_options else 0
    page = st.sidebar.radio("DEPARTMENT MODULES", page_options, index=module_index, key="civilai_department_module_selector_v2")
with st.sidebar.expander("All platform modules"):
    st.caption("Choose a department above to open its modules.")
    st.write(" • ".join(MODULES))
st.sidebar.markdown("---")
st.sidebar.caption("Combined Phase 5C + 5D + 6 • Nepal construction workspace")

st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Professional Civil Engineering • Project Delivery • Construction Management</p></div>',unsafe_allow_html=True)

# ----------------------------- PORTFOLIO HOME -----------------------------
if page == "Portfolio Home":
    section("Your Engineering Portfolio", "Choose a major department below. Each card opens its dedicated workspace and tools.")
    projects_home = pd.DataFrame(st.session_state.get("projects", []))
    boq_home = pd.DataFrame(st.session_state.get("boq", []))
    expenses_home = pd.DataFrame(st.session_state.get("expenses", []))
    def home_sum(df, col):
        return float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum()) if col in df.columns else 0.0
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Total Projects", len(projects_home))
    h2.metric("BOQ Items", len(boq_home))
    h3.metric("BOQ Value", money(home_sum(boq_home, "Amount (NPR)")))
    h4.metric("Recorded Expenses", money(home_sum(expenses_home, "Amount")))
    st.markdown("### Explore Departments")
    dept_items = list(DEPARTMENT_PAGES.items())
    for start in range(0, len(dept_items), 3):
        cols = st.columns(3, gap="large")
        for col, (dept, module_list) in zip(cols, dept_items[start:start+3]):
            icon, description = DEPARTMENT_ICONS[dept]
            with col:
                with st.container(border=True):
                    st.markdown(f"<div style='font-size:38px;line-height:1.2'>{icon}</div>", unsafe_allow_html=True)
                    st.markdown(f"#### {escape(dept.split(' ', 1)[1])}")
                    st.caption(description)
                    st.caption(f"{len(module_list)} available modules")
                    st.button("Open department  →", key=f"portfolio_open_{start}_{dept}", use_container_width=True,
                              on_click=open_portfolio_department, args=(dept,))
    st.markdown("### Quick Access")
    quick_items = [
        ("📁 Project Management", "Construction project register", "Construction & Site Management", "Project Management"),
        ("🧾 BOQ Generator", "Quantities, rates and item totals", "Estimation, Finance & Tender", "BOQ Generator"),
        ("💵 Project Cost Estimator", "Estimate project costs", "Estimation, Finance & Tender", "Project Cost Estimator"),
        ("📐 Drawing Takeoff", "Measure drawings and transfer quantities", "Building & House Construction", "Drawing Takeoff"),
        ("📊 Portfolio Control", "Project-wide performance and controls", "🚀 Phase 5C / 5D / Phase 6", "Phase 6 Portfolio Control"),
        ("📄 PDF Reports", "Prepare project reports", "Estimation, Finance & Tender", "PDF Reports"),
    ]
    qcols = st.columns(3, gap="large")
    for i, (label, desc, dept, module) in enumerate(quick_items):
        with qcols[i % 3]:
            with st.container(border=True):
                st.markdown(f"#### {label}")
                st.caption(desc)
                def _open_quick(d=dept, m=module):
                    st.session_state["civilai_department_selector_v2"] = d
                    st.session_state["civilai_department_module_selector_v2"] = m
                st.button("Open tool  →", key=f"portfolio_quick_{i}", use_container_width=True, on_click=_open_quick)
    if not projects_home.empty:
        st.markdown("### Recent Projects")
        cols = [c for c in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if c in projects_home.columns]
        st.dataframe(projects_home[cols] if cols else projects_home, use_container_width=True, hide_index=True)
    st.caption("Portfolio cards are navigation shortcuts. Project records and calculations remain in their existing company workspace.")

# -------------------------- DEPARTMENT OVERVIEW --------------------------
elif page == DEPARTMENT_OVERVIEW:
    dept_icon, dept_description = DEPARTMENT_ICONS[department]
    dept_title = department.split(" ", 1)[1]
    section(f"{dept_icon} {dept_title} — Department Dashboard", dept_description)

    projects_dept = pd.DataFrame(st.session_state.get("projects", []))
    boq_dept = pd.DataFrame(st.session_state.get("boq", []))
    expenses_dept = pd.DataFrame(st.session_state.get("expenses", []))
    schedule_dept = pd.DataFrame(st.session_state.get("schedule", []))
    quality_dept = pd.DataFrame(st.session_state.get("quality_logs", []))
    diary_dept = pd.DataFrame(st.session_state.get("daily_diary", []))

    def _sum_col(frame, column):
        return float(pd.to_numeric(frame[column], errors="coerce").fillna(0).sum()) if column in frame.columns else 0.0

    a, b, c, d = st.columns(4)
    a.metric("Projects", len(projects_dept))
    b.metric("BOQ items", len(boq_dept))
    c.metric("BOQ value", money(_sum_col(boq_dept, "Amount (NPR)")))
    d.metric("Expenses", money(_sum_col(expenses_dept, "Amount")))

    st.markdown("### Department workspace")
    st.caption("Choose a module below to open its full working screen. Your existing company workspace and records are retained.")
    modules_here = list(dict.fromkeys(DEPARTMENT_PAGES[department]))
    for start in range(0, len(modules_here), 3):
        cards = st.columns(3, gap="large")
        for col, module in zip(cards, modules_here[start:start+3]):
            with col:
                with st.container(border=True):
                    st.markdown("#### " + escape(module))
                    descriptions = {
                        "Building & House Construction": "Building project quantity and cost planning.",
                        "RCC Calculator": "Preliminary reinforced concrete calculations.",
                        "Material Calculators": "Construction material quantity calculations.",
                        "Drawing Takeoff": "Record drawing measurements and prepare BOQ quantities.",
                        "Road & Highway Estimation": "Road works and highway cost estimation.",
                        "Surveying Tools": "Survey calculations and measurement utilities.",
                        "Drainage & Sewerage": "Drainage and sewerage quantity planning.",
                        "Bridge Estimation": "Bridge and structural work estimation.",
                        "Water Supply Estimation": "Water supply system estimation.",
                        "Irrigation Estimation": "Irrigation work planning and estimation.",
                        "Project Management": "Manage project records and status.",
                        "Project Schedule": "Plan activities and project dates.",
                        "Contractor & Workforce": "Track labour and contractor records.",
                        "Equipment Management": "Manage construction equipment.",
                        "Quality & Safety": "Quality inspections and site safety logs.",
                        "Material Procurement": "Track material purchasing and procurement.",
                        "Expense Management": "Record and review project expenses.",
                        "BOQ Generator": "Prepare bills of quantities and item rates.",
                        "Project Cost Estimator": "Estimate project costs and totals.",
                        "Nepal Rate Library": "Maintain local construction rates.",
                        "Quotation Generator": "Prepare client quotations.",
                        "Tender & Contract": "Track tenders and contract records.",
                        "PDF Reports": "Generate downloadable project reports.",
                        "Advanced Reports": "Review detailed project reporting.",
                        "Dashboard": "Company workspace overview.",
                        "Professional Dashboard": "Project performance and financial intelligence.",
                        "Company Settings": "Manage company details and preferences.",
                        "AI Assistant": "Optional AI-supported engineering explanations.",
                        "Phase 6 Portfolio Control": "Portfolio-wide project and delivery controls.",
                        "Engineering Calculators Pro": "Advanced preliminary engineering calculators.",
                        "Risk & Issue Register": "Track project risks, issues and actions.",
                        "RFI & Technical Queries": "Manage requests for information.",
                        "Variation & Change Orders": "Record scope and contract changes.",
                        "Document Register": "Track project document references and revisions.",
                        "Daily Site Diary": "Record daily site progress and events.",
                    }
                    st.caption(descriptions.get(module, "Open this department tool and manage its records."))
                    st.button("Open module  →", key=f"dept_module_{department}_{module}", use_container_width=True,
                              on_click=open_department_module, args=(module, department))

    st.markdown("### Recent project activity")
    if not projects_dept.empty:
        preferred = [x for x in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if x in projects_dept.columns]
        st.dataframe(projects_dept[preferred] if preferred else projects_dept, use_container_width=True, hide_index=True)
    else:
        st.info("No projects have been added yet. Open Project Management to create your first project.")
    with st.expander("Workspace activity snapshot"):
        st.write(f"Schedule records: {len(schedule_dept)}")
        st.write(f"Quality / safety records: {len(quality_dept)}")
        st.write(f"Site diary records: {len(diary_dept)}")
        st.write(f"BOQ records: {len(boq_dept)}")
    st.button("← Back to main portfolio", key="dept_back_home", on_click=lambda: st.session_state.update({"civilai_department_selector_v2": PORTFOLIO_HOME}))

# ----------------------------- 1 DASHBOARD -----------------------------
elif page=="Professional Dashboard":
    section("Professional Project Intelligence", "Phase 5A • Portfolio overview using existing workspace records. No database migration or new tables are required.")

    projects = pd.DataFrame(st.session_state.get("projects", []))
    boq = pd.DataFrame(st.session_state.get("boq", []))
    expenses = pd.DataFrame(st.session_state.get("expenses", []))

    def _num(series):
        return pd.to_numeric(series, errors="coerce").fillna(0) if series is not None else pd.Series(dtype=float)

    project_count = len(projects)
    budget_total = float(_num(projects["Budget (NPR)"] if "Budget (NPR)" in projects else None).sum())
    boq_total = float(_num(boq["Amount (NPR)"] if "Amount (NPR)" in boq else None).sum())
    expense_total = float(_num(expenses["Amount"] if "Amount" in expenses else None).sum())
    committed_total = boq_total + expense_total
    remaining_budget = budget_total - committed_total

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Active workspace projects", f"{project_count:,}")
    k2.metric("Portfolio budget", money(budget_total))
    k3.metric("BOQ value", money(boq_total))
    k4.metric("Recorded expenses", money(expense_total))

    st.markdown("#### Portfolio financial snapshot")
    f1, f2 = st.columns(2)
    with f1:
        st.metric("Budget less BOQ and recorded expenses", money(remaining_budget),
                  help="Indicative only: BOQ and expenses may overlap and should be reconciled before financial decisions.")
    with f2:
        utilization = (committed_total / budget_total * 100) if budget_total > 0 else 0
        st.metric("Indicative budget utilization", f"{utilization:.1f}%",
                  help="(BOQ total + recorded expenses) / total project budget. Review for double counting.")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Projects by status")
        if not projects.empty and "Status" in projects.columns:
            status_counts = projects["Status"].fillna("Unspecified").astype(str).value_counts()
            st.bar_chart(status_counts)
        else:
            st.info("Project status information will appear after projects are created.")
    with right:
        st.markdown("#### Project budget register")
        if not projects.empty:
            display_cols = [c for c in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if c in projects.columns]
            if display_cols:
                budget_view = projects[display_cols].copy()
                if "Budget (NPR)" in budget_view:
                    budget_view["Budget (NPR)"] = _num(budget_view["Budget (NPR)"])
                st.dataframe(budget_view, use_container_width=True, hide_index=True)
            else:
                st.dataframe(projects, use_container_width=True, hide_index=True)
        else:
            st.info("No project records are available yet.")

    st.markdown("#### Data quality checks")
    checks = []
    if not projects.empty and "Project" in projects.columns:
        missing_names = int(projects["Project"].fillna("").astype(str).str.strip().eq("").sum())
        checks.append(("Projects with missing names", missing_names))
    if not projects.empty and "Budget (NPR)" in projects.columns:
        invalid_budgets = int((_num(projects["Budget (NPR)"]) < 0).sum())
        checks.append(("Projects with negative budgets", invalid_budgets))
    if not boq.empty and "Quantity" in boq.columns:
        invalid_qty = int((_num(boq["Quantity"]) < 0).sum())
        checks.append(("BOQ lines with negative quantities", invalid_qty))
    if checks:
        qc = pd.DataFrame(checks, columns=["Check", "Records"])
        st.dataframe(qc, use_container_width=True, hide_index=True)
        if any(value > 0 for _, value in checks):
            st.warning("Review the flagged records before issuing estimates or reports.")
        else:
            st.success("Basic data checks passed. This does not verify engineering correctness.")
    else:
        st.info("Add project and BOQ records to enable basic data checks.")

    st.caption("Phase 5A is a management overview, not an accounting system or engineering approval. Verify source records, tax treatment, rate dates and project-specific assumptions before relying on totals.")

elif page=="Dashboard":
    section("Project Dashboard","Overview of your current working session.")
    total_projects=len(st.session_state.projects); boq_total=sum(x.get("Amount (NPR)",0) for x in st.session_state.boq); exp_total=sum(x.get("Amount",0) for x in st.session_state.expenses)
    a,b,c,d=st.columns(4)
    for col,label,val in [(a,"Projects",total_projects),(b,"BOQ Items",len(st.session_state.boq)),(c,"BOQ Value",money(boq_total)),(d,"Recorded Expenses",money(exp_total))]:
        with col: st.markdown(f'<div class="kpi"><small>{label}</small><strong>{val}</strong></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.2,1])
    with left:
        section("Recent Projects")
        if st.session_state.projects: st.dataframe(pd.DataFrame(st.session_state.projects).tail(8),use_container_width=True,hide_index=True)
        else: st.info("Create your first project in Project Management.")
    with right:
        section("Quick Actions")
        for label,target in [("➕ Create Project","Project Management"),("🧾 Add BOQ Item","BOQ Generator"),("🧱 Open Material Calculators","Material Calculators"),("📄 Generate PDF Report","PDF Reports")]:
            if st.button(label,key=f"quick_{target}"): st.session_state["quick_target"]=target; st.rerun()
        if st.session_state.get("quick_target"): st.info("Select **"+st.session_state["quick_target"]+"** from the navigation menu.")

# ----------------------------- 2 PROJECT MANAGEMENT -----------------------------
elif page=="Project Management":
    section("Project Management","Create and track construction projects.")
    with st.form("project_form"):
        c1,c2=st.columns(2); name=c1.text_input("Project name *"); client=c2.text_input("Client / Owner")
        c3,c4=st.columns(2); location=c3.text_input("Location",value="Nepal"); ptype=c4.selectbox("Project type",["Building","Road","Bridge","Water Supply","Drainage","Other"])
        c5,c6=st.columns(2); start=c5.date_input("Start date",date.today()); end=c6.date_input("Target completion",date.today()+timedelta(days=180))
        budget=st.number_input("Estimated budget (NPR)",min_value=0.0,step=10000.0)
        submitted=st.form_submit_button("Save Project")
        if submitted:
            if not name.strip(): st.error("Project name is required.")
            else:
                st.session_state.projects.append({"Project ID":str(uuid.uuid4())[:8],"Project":name,"Client":client,"Location":location,"Type":ptype,"Start":str(start),"Target End":str(end),"Budget (NPR)":budget,"Status":"Planning"}); st.success("Project saved.")
    if st.session_state.projects:
        section("Project Register"); st.dataframe(pd.DataFrame(st.session_state.projects),use_container_width=True,hide_index=True)
        df_download(pd.DataFrame(st.session_state.projects),"projects.csv")

# ----------------------------- 3 BOQ GENERATOR -----------------------------
elif page=="BOQ Generator":
    section("BOQ Generator","Add measured work items and calculate amounts in Nepalese Rupees.")
    projects=["General"]+[p["Project"] for p in st.session_state.projects]
    with st.form("boq_form"):
        c1,c2=st.columns(2); project=c1.selectbox("Project",projects); category=c2.selectbox("Category",["Earthwork","Concrete","Masonry","Steel","Finishing","Roadwork","Water Supply","Drainage","Other"])
        item=st.text_input("Description",placeholder="e.g. RCC M20 in footing"); c3,c4,c5=st.columns(3); unit=c3.selectbox("Unit",["m³","m²","m","kg","tonne","bag","piece","day","L.S."]); qty=c4.number_input("Quantity",min_value=0.0,step=0.1); rate=c5.number_input("Rate (NPR)",min_value=0.0,step=100.0)
        if st.form_submit_button("Add BOQ Item"):
            if item.strip(): add_boq(item,unit,qty,rate,category,project); st.success("BOQ item added.")
            else: st.error("Enter item description.")
    show_boq()

# ----------------------------- 4 COST ESTIMATOR -----------------------------
elif page=="Project Cost Estimator":
    section("Project Cost Estimator","Estimate direct cost, overhead, contingency and VAT. Enter values appropriate to your project.")
    c1,c2=st.columns(2); direct=c1.number_input("Direct construction cost (NPR)",min_value=0.0,value=float(sum(x.get("Amount (NPR)",0) for x in st.session_state.boq)),step=10000.0); overhead=c2.number_input("Overhead (%)",0.0,100.0,10.0)
    c3,c4=st.columns(2); profit=c3.number_input("Contractor profit (%)",0.0,100.0,10.0); contingency=c4.number_input("Contingency (%)",0.0,100.0,5.0)
    vat_on=st.checkbox("Include VAT",value=False); vat=st.number_input("VAT (%)",0.0,100.0,13.0,disabled=not vat_on)
    overhead_amt=direct*overhead/100; profit_amt=(direct+overhead_amt)*profit/100; cont_amt=direct*contingency/100; subtotal=direct+overhead_amt+profit_amt+cont_amt; vat_amt=subtotal*vat/100 if vat_on else 0; total=subtotal+vat_amt
    rows=[("Direct cost",direct),("Overhead",overhead_amt),("Profit",profit_amt),("Contingency",cont_amt),("Subtotal",subtotal),("VAT",vat_amt),("Estimated project total",total)]
    st.dataframe(pd.DataFrame(rows,columns=["Cost component","Amount (NPR)"]),use_container_width=True,hide_index=True); st.metric("Estimated Total",money(total))

# ----------------------------- 5 MATERIAL CALCULATORS -----------------------------
elif page=="Material Calculators":
    section("Material Calculators","Preliminary quantity calculations. Confirm specifications, wastage and local standards before procurement.")
    tab1,tab2,tab3,tab4=st.tabs(["Concrete","Brickwork","Plaster","Excavation"])
    with tab1:
        st.subheader("Concrete material estimate")
        vol=st.number_input("Wet concrete volume (m³)",min_value=0.0,value=1.0,step=.1,key="mc_vol"); ratio=st.selectbox("Mix ratio",["1:1.5:3","1:2:4","1:3:6","1:4:8"],index=1); waste=st.number_input("Wastage (%)",0.0,30.0,2.0,key="mc_waste")
        parts=list(map(float,ratio.split(":"))); dry=vol*1.54*(1+waste/100); total=sum(parts); cement_vol=dry*parts[0]/total; sand=dry*parts[1]/total; agg=dry*parts[2]/total; bags=cement_vol/0.0347
        st.dataframe(pd.DataFrame([("Cement",f"{bags:.2f} bags"),("Sand",f"{sand:.3f} m³"),("Coarse aggregate",f"{agg:.3f} m³")],columns=["Material","Estimated quantity"]),hide_index=True,use_container_width=True)
    with tab2:
        st.subheader("Brickwork estimate")
        length=st.number_input("Wall length (m)",min_value=0.0,value=5.0,key="bw_l"); height=st.number_input("Wall height (m)",min_value=0.0,value=3.0,key="bw_h"); thick=st.selectbox("Wall thickness (m)",[0.10,0.115,0.20,0.23],index=3); brick_factor=st.number_input("Bricks per m³",min_value=1.0,value=500.0); mortar=st.number_input("Mortar fraction (%)",0.0,50.0,25.0)
        masonry=length*height*thick; bricks=masonry*brick_factor; mortar_vol=masonry*mortar/100
        st.metric("Wall volume",f"{masonry:.3f} m³"); st.metric("Bricks (approx.)",f"{bricks:,.0f} pieces"); st.metric("Wet mortar volume",f"{mortar_vol:.3f} m³")
    with tab3:
        st.subheader("Plaster quantity")
        area=st.number_input("Plaster area (m²)",min_value=0.0,value=20.0); thickness=st.number_input("Thickness (mm)",min_value=1.0,value=12.0); pratio=st.selectbox("Cement:sand ratio",["1:3","1:4","1:5","1:6"]); dry_factor=st.number_input("Dry volume factor",1.0,2.0,1.33)
        wet=area*thickness/1000; dryv=wet*dry_factor; p=list(map(float,pratio.split(":"))); st.write(f"Wet mortar: **{wet:.3f} m³** • Cement: **{dryv*p[0]/sum(p)/.0347:.1f} bags** • Sand: **{dryv*p[1]/sum(p):.3f} m³**")
    with tab4:
        st.subheader("Excavation")
        el=st.number_input("Length (m)",min_value=0.0,value=10.0); ew=st.number_input("Width (m)",min_value=0.0,value=1.0); ed=st.number_input("Depth (m)",min_value=0.0,value=1.0); swell=st.number_input("Bulking / swell (%)",0.0,100.0,20.0)
        ev=el*ew*ed; st.metric("In-situ volume",f"{ev:.3f} m³"); st.metric("Loose excavated volume",f"{ev*(1+swell/100):.3f} m³")

# ----------------------------- 6 RATE LIBRARY -----------------------------
elif page=="Nepal Rate Library":
    section("Nepal Rate Library","Editable starter rates only. Replace with the latest approved district, municipal or project rates.")
    rdf=pd.DataFrame(st.session_state.rates); edited=st.data_editor(rdf,num_rows="dynamic",use_container_width=True,key="rate_editor")
    if st.button("Save Rate Library"):
        st.session_state.rates=edited.fillna("").to_dict("records"); st.success("Rates saved for this session.")
    df_download(edited,"nepal_rate_library.csv")

# ----------------------------- 7 PDF REPORTS -----------------------------
elif page=="PDF Reports":
    section("PDF Reports","Generate a PDF report from project and BOQ information.")
    title=st.text_input("Report title",value="CivilAI Nepal BOQ and Cost Report"); note=st.text_area("Report notes",value="Preliminary estimate. Verify quantities, specifications and applicable rates before construction.")
    source=st.selectbox("Report content",["BOQ","Projects","Expenses","Rate Library"])
    mapping={"BOQ":pd.DataFrame(st.session_state.boq),"Projects":pd.DataFrame(st.session_state.projects),"Expenses":pd.DataFrame(st.session_state.expenses),"Rate Library":pd.DataFrame(st.session_state.rates)}
    df=mapping[source]
    if st.button("Generate PDF"):
        data=pdf_bytes(title,[f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",note],df)
        if data: st.download_button("⬇️ Download PDF",data,"civilai_report.pdf","application/pdf")
    if not df.empty: st.dataframe(df,use_container_width=True,hide_index=True)
    else: st.info("No data available for this report yet.")

# ----------------------------- 8 QUOTATION -----------------------------
elif page=="Quotation Generator":
    section("Quotation Generator","Prepare a preliminary client quotation using BOQ values.")
    client=st.text_input("Client name"); project=st.text_input("Project / Work name"); validity=st.number_input("Validity (days)",min_value=1,value=30); discount=st.number_input("Discount (%)",0.0,100.0,0.0); tax=st.number_input("Tax / VAT (%)",0.0,100.0,0.0)
    qdf=pd.DataFrame(st.session_state.boq); base=float(qdf["Amount (NPR)"].sum()) if not qdf.empty else 0; disc=base*discount/100; taxable=base-disc; taxamt=taxable*tax/100; grand=taxable+taxamt
    st.metric("Quotation Total",money(grand)); st.write(f"Client: **{client or '—'}** • Project: **{project or '—'}** • Valid for: **{validity} days**")
    if st.button("Build Quotation PDF"):
        summary=pd.DataFrame([("BOQ subtotal",base),("Discount",-disc),("Taxable amount",taxable),("Tax / VAT",taxamt),("Grand total",grand)],columns=["Description","Amount (NPR)"])
        pdf=pdf_bytes("Quotation",[f"Client: {client}",f"Project: {project}",f"Validity: {validity} days"],qdf if not qdf.empty else summary)
        if pdf: st.download_button("Download Quotation PDF",pdf,"quotation.pdf","application/pdf")

# ----------------------------- 9 DRAWING TAKEOFF -----------------------------
elif page=="Drawing Takeoff":
    section("Advanced Drawing & PDF Quantity Takeoff", "Phase 5B • Upload a drawing, calibrate its scale, record measurements and prepare quantities for BOQ review.")
    st.info("Measurements are manually entered from the displayed drawing. This release does not automatically recognize walls, symbols, dimensions or CAD geometry. Verify scale, page rotation and drawing revision before using quantities.")
    drawing_file = st.file_uploader("Upload architectural / structural / civil drawing", type=["pdf", "png", "jpg", "jpeg", "webp"], key="phase5b_drawing_upload", help="Maximum recommended size: 20 MB. Uploaded files are processed in this session and are not stored as permanent cloud documents.")
    page_number = 1
    if drawing_file is not None:
        raw = drawing_file.getvalue()
        st.caption(f"File: {drawing_file.name} • {len(raw)/1024/1024:.2f} MB")
        if len(raw) > 20*1024*1024:
            st.error("File exceeds 20 MB. Please compress it or upload a smaller page image.")
        elif drawing_file.type == "application/pdf" or drawing_file.name.lower().endswith(".pdf"):
            try:
                import fitz
                pdf_doc = fitz.open(stream=raw, filetype="pdf")
                page_number = st.number_input("PDF page number", min_value=1, max_value=len(pdf_doc), value=1, step=1, key="phase5b_pdf_page")
                pix = pdf_doc[int(page_number)-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5), alpha=False)
                from PIL import Image
                preview = Image.frombytes("RGB", [pix.width,pix.height], pix.samples)
                st.image(preview, caption=f"Preview: {drawing_file.name} — page {page_number}", use_container_width=True)
            except ImportError:
                st.warning("PDF preview needs PyMuPDF. Add `pymupdf` from the supplied requirements file and redeploy. You can still use the manual dimension calculator below.")
            except Exception as exc:
                st.error(f"Could not preview this PDF: {exc}")
        else:
            try:
                from PIL import Image
                preview = Image.open(io.BytesIO(raw)).convert("RGB")
                st.image(preview, caption=drawing_file.name, use_container_width=True)
            except Exception as exc:
                st.error(f"Could not open this image: {exc}")

    st.markdown("#### 1. Calibrate drawing scale")
    st.caption("Measure a known line on the displayed drawing using a pixel ruler / image editor, then enter its pixel length and the real-world length. Use the same displayed page/zoom for subsequent measurements.")
    c1,c2,c3 = st.columns(3)
    with c1: known_px = st.number_input("Known line on screen (pixels)", min_value=0.0, value=100.0, step=1.0, key="p5b_known_px")
    with c2: known_real = st.number_input("Actual known length (metres)", min_value=0.001, value=1.0, step=0.1, key="p5b_known_real")
    with c3: st.metric("Scale", f"{known_px/known_real:.3f} px/m" if known_real>0 else "—")
    scale_ok = known_px > 0 and known_real > 0

    st.markdown("#### 2. Add measured quantities")
    with st.form("phase5b_measurement_form", clear_on_submit=True):
        m1,m2 = st.columns(2)
        with m1:
            item_desc = st.text_input("Description", value="Wall centreline")
            project_name = st.text_input("Project name / reference", value="")
            kind = st.selectbox("Measurement type", ["Length", "Area", "Volume", "Count"])
            source_ref = st.text_input("Drawing reference / grid / floor", value="")
        with m2:
            px_length = st.number_input("Length (pixels)", min_value=0.0, value=0.0, step=1.0, disabled=(kind=="Count"))
            px_width = st.number_input("Width (pixels)", min_value=0.0, value=0.0, step=1.0, disabled=(kind in ["Length","Count"]))
            depth_m = st.number_input("Depth / thickness (metres)", min_value=0.0, value=0.0, step=0.05, disabled=(kind!="Volume"))
            repetitions = st.number_input("Count / repetitions", min_value=1, value=1, step=1)
        note = st.text_input("Notes / assumptions", value="")
        submitted = st.form_submit_button("Calculate and add measurement", type="primary")
    if submitted:
        if not item_desc.strip():
            st.error("Enter a measurement description.")
        elif kind != "Count" and not scale_ok:
            st.error("Enter a valid known pixel length and actual length for calibration.")
        else:
            metres_per_px = known_real/known_px if scale_ok else 0
            length_m = px_length*metres_per_px
            width_m = px_width*metres_per_px
            if kind == "Length": quantity,unit = length_m*int(repetitions),"m"
            elif kind == "Area": quantity,unit = length_m*width_m*int(repetitions),"m²"
            elif kind == "Volume": quantity,unit = length_m*width_m*depth_m*int(repetitions),"m³"
            else: quantity,unit = float(repetitions),"no."
            record = {"Description":item_desc.strip(),"Project":project_name.strip(),"Drawing Reference":source_ref.strip(),"Type":kind,"Pixel Length":px_length,"Pixel Width":px_width,"Scale (px/m)":(known_px/known_real if scale_ok else None),"Depth (m)":depth_m,"Count":int(repetitions),"Quantity":round(quantity,4),"Unit":unit,"Notes":note,"File":drawing_file.name if drawing_file else "Manual entry","Page":int(page_number)}
            st.session_state.drawing_measurements.append(record)
            st.success(f"Added {quantity:,.4f} {unit}. Review the result before using it in a BOQ.")

    if st.session_state.get("drawing_measurements"):
        measurements = pd.DataFrame(st.session_state.drawing_measurements)
        st.markdown("#### 3. Measurement register")
        st.dataframe(measurements, use_container_width=True, hide_index=True)
        selected = st.selectbox("Select a measurement to transfer to BOQ", list(range(len(measurements))), format_func=lambda i: f"{measurements.iloc[i]['Description']} — {measurements.iloc[i]['Quantity']} {measurements.iloc[i]['Unit']}", key="p5b_boq_pick")
        rate_default = 0.0
        if st.button("Add selected verified quantity to BOQ", key="p5b_add_boq"):
            row = measurements.iloc[int(selected)].to_dict()
            rate_default = rate_lookup(row["Description"])
            st.session_state.boq.append({"ID":str(uuid.uuid4())[:8],"Project":row.get("Project",""),"Category":"Drawing Takeoff","Description":row["Description"],"Unit":row["Unit"],"Quantity":float(row["Quantity"]),"Rate (NPR)":float(rate_default),"Amount (NPR)":float(row["Quantity"])*float(rate_default),"Drawing Reference":row.get("Drawing Reference","")})
            st.success("Quantity copied to BOQ. Review and enter the correct rate in BOQ before estimating.")
            st.rerun()
        csv_data = measurements.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download measurement register (Excel-compatible CSV)", csv_data, "civilai_phase5b_drawing_takeoff.csv", "text/csv")
        report = pdf_bytes("Phase 5B Drawing Quantity Takeoff", [f"Project: {selected_company_name}", f"Drawing: {drawing_file.name if drawing_file else 'Manual measurements'}", "All quantities are preliminary and require independent verification."], measurements)
        if report:
            st.download_button("Download drawing takeoff PDF", report, "civilai_phase5b_takeoff.pdf", "application/pdf")
        if st.button("Clear Phase 5B measurement register", key="p5b_clear_measurements"):
            st.session_state.drawing_measurements = []
            st.rerun()
    else:
        st.info("No Phase 5B measurements yet. Upload a drawing, calibrate scale and add your first measurement.")

# ----------------------------- 10 SCHEDULE -----------------------------
elif page=="Project Schedule":
    section("Project Schedule","Basic activity register and planned dates.")
    with st.form("schedule_form"):
        activity=st.text_input("Activity"); responsible=st.text_input("Responsible person"); sdate=st.date_input("Start",date.today()); edate=st.date_input("Finish",date.today()+timedelta(days=7)); progress=st.slider("Progress (%)",0,100,0)
        if st.form_submit_button("Add Activity"):
            if activity.strip(): st.session_state.schedule.append({"Activity":activity,"Responsible":responsible,"Start":str(sdate),"Finish":str(edate),"Duration (days)":(edate-sdate).days+1,"Progress (%)":progress})
    if st.session_state.schedule: st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True,hide_index=True); df_download(pd.DataFrame(st.session_state.schedule),"project_schedule.csv")

# ----------------------------- 11 EXPENSE MANAGEMENT -----------------------------
elif page=="Expense Management":
    section("Expense Management","Record actual project expenditure.")
    with st.form("expense_form"):
        desc=st.text_input("Expense description"); category=st.selectbox("Category",["Material","Labour","Equipment","Transport","Administration","Other"]); amount=st.number_input("Amount (NPR)",min_value=0.0); paid_to=st.text_input("Paid to / Supplier"); edate=st.date_input("Date",date.today())
        if st.form_submit_button("Record Expense"):
            if desc.strip(): st.session_state.expenses.append({"Date":str(edate),"Description":desc,"Category":category,"Paid to":paid_to,"Amount":amount})
    if st.session_state.expenses:
        edf=pd.DataFrame(st.session_state.expenses); st.dataframe(edf,use_container_width=True,hide_index=True); st.metric("Total Expenses",money(edf["Amount"].sum())); df_download(edf,"expenses.csv")

# ----------------------------- 12 COMPANY SETTINGS -----------------------------
elif page=="Company Settings":
    section("Company Settings","Company information used in generated reports.")
    with st.form("company_form"):
        name=st.text_input("Company / Consultant name",st.session_state.company.get("name","")); address=st.text_area("Address",st.session_state.company.get("address","")); phone=st.text_input("Phone",st.session_state.company.get("phone","")); email=st.text_input("Email",st.session_state.company.get("email",""))
        if st.form_submit_button("Save Company Settings"):
            st.session_state.company={"name":name,"address":address,"phone":phone,"email":email}; st.success("Company settings saved for this session.")

# ----------------------------- 13 RCC CALCULATOR -----------------------------
elif page=="RCC Calculator":
    section("RCC Calculator","Preliminary RCC quantity and reinforcement-weight tools. Not a structural design or safety certification.")
    tab1,tab2,tab3=st.tabs(["Beam","Column","Slab"])
    with tab1:
        l=st.number_input("Beam length (m)",min_value=0.0,value=4.0,key="rbl"); b=st.number_input("Beam width (m)",min_value=0.0,value=.23,key="rbb"); h=st.number_input("Beam depth (m)",min_value=0.0,value=.45,key="rbh"); st.metric("Concrete volume",f"{l*b*h:.3f} m³")
    with tab2:
        n=st.number_input("Number of columns",min_value=1,value=4); cb=st.number_input("Column width (m)",min_value=0.0,value=.30); cd=st.number_input("Column depth (m)",min_value=0.0,value=.30); ch=st.number_input("Column height (m)",min_value=0.0,value=3.0); st.metric("Total concrete volume",f"{n*cb*cd*ch:.3f} m³")
    with tab3:
        sl=st.number_input("Slab length (m)",min_value=0.0,value=5.0); sw=st.number_input("Slab width (m)",min_value=0.0,value=4.0); stt=st.number_input("Slab thickness (mm)",min_value=0.0,value=125.0); st.metric("Concrete volume",f"{sl*sw*stt/1000:.3f} m³")
    section("Reinforcement weight calculator")
    dia=st.number_input("Bar diameter (mm)",min_value=1.0,value=12.0); length=st.number_input("Total bar length (m)",min_value=0.0,value=100.0); st.metric("Approx. steel weight",f"{dia*dia/162*length:.2f} kg")
    st.warning("Member sizing, reinforcement design, load combinations, detailing and code compliance must be checked by a qualified structural engineer under the applicable Nepal standards.")

# ----------------------------- 14 ROAD & HIGHWAY -----------------------------
elif page=="Road & Highway Estimation":
    section("Road & Highway Estimation","Preliminary geometric quantities for road works.")
    length=st.number_input("Road length (m)",min_value=0.0,value=1000.0); width=st.number_input("Formation width (m)",min_value=0.0,value=6.0); sub=st.number_input("Sub-base thickness (mm)",min_value=0.0,value=150.0); base=st.number_input("Base thickness (mm)",min_value=0.0,value=150.0); surf=st.number_input("Surfacing thickness (mm)",min_value=0.0,value=50.0)
    vals=[("Sub-base",length*width*sub/1000),("Base course",length*width*base/1000),("Surfacing",length*width*surf/1000),("Road surface area",length*width)]
    st.dataframe(pd.DataFrame(vals,columns=["Work item","Quantity (m³ except area m²)"]),use_container_width=True,hide_index=True)
    st.caption("Does not calculate pavement design, drainage design, earthwork cut/fill balance or traffic loading.")
    if st.button("Add road quantities to BOQ"):
        for item,qty in vals[:3]: add_boq(item,"m³",qty,rate_lookup(item),"Roadwork")
        st.success("Road quantities added using available rate-library matches (zero if no matching rate).")

# ----------------------------- 15 BRIDGE ESTIMATION -----------------------------
elif page=="Bridge Estimation":
    section("Bridge Estimation","Preliminary component quantity worksheet. Engineering design and detailed bridge estimates require drawings and specifications.")
    st.subheader("Deck slab"); dl=st.number_input("Deck length (m)",min_value=0.0,value=20.0); dw=st.number_input("Deck width (m)",min_value=0.0,value=7.5); dt=st.number_input("Deck thickness (m)",min_value=0.0,value=.25)
    st.subheader("Abutments / piers"); count=st.number_input("Number of similar supports",min_value=0,value=2); al=st.number_input("Support length (m)",min_value=0.0,value=7.5); aw=st.number_input("Support width (m)",min_value=0.0,value=1.0); ah=st.number_input("Support height (m)",min_value=0.0,value=4.0)
    deck=dl*dw*dt; supports=count*al*aw*ah; st.metric("Deck concrete",f"{deck:.3f} m³"); st.metric("Support concrete",f"{supports:.3f} m³"); st.metric("Total listed concrete",f"{deck+supports:.3f} m³")
    st.warning("Not a bridge design tool. Hydrology, geotechnical, seismic, scour, load rating, bearings, foundations and code checks are not included.")

# ----------------------------- 16 SURVEYING TOOLS -----------------------------
elif page=="Surveying Tools":
    section("Surveying Tools","Basic field calculations for preliminary checking.")
    tab1,tab2,tab3=st.tabs(["Slope","Coordinates","Levelling"])
    with tab1:
        rise=st.number_input("Vertical rise (m)",value=1.0); run=st.number_input("Horizontal run (m)",min_value=.0001,value=20.0); st.metric("Gradient",f"1 in {run/rise:.2f}" if rise else "Undefined"); st.metric("Slope",f"{rise/run*100:.2f}%"); st.metric("Angle",f"{math.degrees(math.atan(rise/run)):.3f}°")
    with tab2:
        e0=st.number_input("Easting E₀",value=0.0); n0=st.number_input("Northing N₀",value=0.0); dist=st.number_input("Distance",min_value=0.0,value=100.0); bearing=st.number_input("Bearing clockwise from north (degrees)",min_value=0.0,max_value=360.0,value=45.0); rad=math.radians(bearing); st.write(f"E₁ = **{e0+dist*math.sin(rad):.3f}**; N₁ = **{n0+dist*math.cos(rad):.3f}**")
    with tab3:
        bs=st.number_input("Back sight (m)",value=1.5); fs=st.number_input("Fore sight (m)",value=1.2); rl=st.number_input("Known RL (m)",value=100.0); st.metric("New reduced level",f"{rl+bs-fs:.3f} m")

# ----------------------------- 17 WATER SUPPLY -----------------------------
elif page=="Water Supply Estimation":
    section("Water Supply Estimation","Preliminary demand and pipe-volume calculations; verify design criteria with the responsible authority.")
    population=st.number_input("Design population",min_value=0,value=1000); demand=st.number_input("Per capita demand (L/person/day)",min_value=0.0,value=100.0); peak=st.number_input("Peak factor",min_value=1.0,value=2.5); days=st.number_input("Storage duration (days)",min_value=0.0,value=1.0)
    daily=population*demand/1000; peakday=daily*peak; storage=daily*days; st.metric("Average daily demand",f"{daily:.2f} m³/day"); st.metric("Peak demand (factor applied)",f"{peakday:.2f} m³/day"); st.metric("Storage volume",f"{storage:.2f} m³")
    st.subheader("Pipe internal volume"); dia=st.number_input("Internal diameter (mm)",min_value=0.0,value=100.0); plen=st.number_input("Pipe length (m)",min_value=0.0,value=500.0); pv=math.pi*(dia/1000)**2/4*plen; st.metric("Water volume in pipe",f"{pv:.3f} m³")

# ----------------------------- 18 DRAINAGE & SEWERAGE -----------------------------
elif page=="Drainage & Sewerage":
    section("Drainage & Sewerage","Basic runoff and channel flow estimation; not a hydraulic design certification.")
    tab1,tab2=st.tabs(["Rational runoff","Rectangular channel"])
    with tab1:
        area=st.number_input("Catchment area (ha)",min_value=0.0,value=5.0); coeff=st.number_input("Runoff coefficient C",0.0,1.0,.6); intensity=st.number_input("Rainfall intensity (mm/hr)",min_value=0.0,value=75.0); q=.00278*coeff*intensity*area; st.metric("Peak runoff Q",f"{q:.4f} m³/s")
    with tab2:
        width=st.number_input("Channel bottom width (m)",min_value=0.0,value=.5); depth=st.number_input("Flow depth (m)",min_value=0.0,value=.5); slope=st.number_input("Bed slope (m/m)",min_value=0.0,value=.001,format="%.5f"); n=st.number_input("Manning n",min_value=.001,value=.015,format="%.3f"); area2=width*depth; perimeter=width+2*depth; rh=area2/perimeter if perimeter else 0; vel=(1/n)*(rh**(2/3))*math.sqrt(slope) if rh and slope else 0; st.metric("Manning velocity",f"{vel:.3f} m/s"); st.metric("Discharge",f"{area2*vel:.3f} m³/s")
    st.warning("Check freeboard, sediment, self-cleansing velocity, tailwater, flood levels, structural stability and local design standards.")

# ----------------------------- 19 ADVANCED REPORTS -----------------------------
elif page=="Advanced Reports":
    section("Advanced Reports","Combine project, BOQ and expenditure information.")
    boqdf=pd.DataFrame(st.session_state.boq); expdf=pd.DataFrame(st.session_state.expenses); projdf=pd.DataFrame(st.session_state.projects)
    btotal=float(boqdf["Amount (NPR)"].sum()) if not boqdf.empty else 0; etotal=float(expdf["Amount"].sum()) if not expdf.empty else 0
    a,b,c=st.columns(3); a.metric("Project count",len(projdf)); b.metric("BOQ total",money(btotal)); c.metric("Expenses",money(etotal))
    if not expdf.empty:
        st.subheader("Expenses by category"); st.bar_chart(expdf.groupby("Category")["Amount"].sum())
    if not boqdf.empty:
        st.subheader("BOQ by category"); st.bar_chart(boqdf.groupby("Category")["Amount (NPR)"].sum())
    summary=pd.DataFrame([("BOQ value",btotal),("Recorded expenses",etotal),("Difference (BOQ less expenses)",btotal-etotal)],columns=["Indicator","Amount (NPR)"])
    st.dataframe(summary,use_container_width=True,hide_index=True)
    df_download(summary,"advanced_summary.csv")

# ----------------------- BUILDING & HOUSE CONSTRUCTION -----------------------
elif page=="Building & House Construction":
    section("Building & House Construction Department", "Preliminary building quantity takeoff and cost planning. This is not an architectural approval or structural design service.")
    tab1,tab2,tab3=st.tabs(["Room & floor planning", "Wall / plaster quantities", "Building concrete quantities"])
    with tab1:
        st.subheader("Room schedule")
        room_name=st.text_input("Room name", "Bedroom", key="b_room_name")
        room_l=st.number_input("Room length (m)", min_value=0.0, value=4.0, key="b_room_l")
        room_w=st.number_input("Room width (m)", min_value=0.0, value=3.5, key="b_room_w")
        floor_count=st.number_input("Number of similar rooms", min_value=1, value=1, key="b_room_count")
        room_area=room_l*room_w*floor_count
        st.metric("Total floor area", f"{room_area:.2f} m²")
        if st.button("Save room schedule", key="b_save_room"):
            st.session_state.building_items.append({"Type":"Room", "Description":room_name, "Quantity":floor_count, "Unit":"room", "Floor Area (m²)":room_area})
            st.success("Room schedule saved.")
    with tab2:
        wall_len=st.number_input("Total wall length (m)", min_value=0.0, value=30.0, key="b_wall_len")
        wall_h=st.number_input("Wall height (m)", min_value=0.0, value=3.0, key="b_wall_h")
        openings=st.number_input("Total door/window opening area (m²)", min_value=0.0, value=5.0, key="b_openings")
        plaster_sides=st.selectbox("Plaster sides", ["One side", "Both sides"], key="b_plaster_sides")
        gross=wall_len*wall_h*(2 if plaster_sides=="Both sides" else 1)
        net=max(0.0,gross-openings*(2 if plaster_sides=="Both sides" else 1))
        st.metric("Net plaster area", f"{net:.2f} m²")
        thickness=st.number_input("Plaster thickness (mm)", min_value=0.0, value=12.0, key="b_plaster_t")
        st.metric("Approx. wet plaster volume", f"{net*thickness/1000:.3f} m³")
    with tab3:
        st.caption("Enter member dimensions from approved drawings; these are quantity calculations only.")
        footing_n=st.number_input("Number of footings", min_value=0, value=4, key="b_fn")
        fl=st.number_input("Footing length (m)", min_value=0.0, value=1.5, key="b_fl")
        fw=st.number_input("Footing width (m)", min_value=0.0, value=1.5, key="b_fw")
        ft=st.number_input("Footing thickness (m)", min_value=0.0, value=.45, key="b_ft")
        footing_vol=footing_n*fl*fw*ft
        st.metric("Footing concrete volume", f"{footing_vol:.3f} m³")
        st.metric("Footing concrete incl. 5% allowance", f"{footing_vol*1.05:.3f} m³")
    if st.session_state.building_items:
        st.subheader("Saved building schedule")
        st.dataframe(pd.DataFrame(st.session_state.building_items), use_container_width=True, hide_index=True)
    st.warning("Structural sizing, reinforcement design, seismic design, foundation adequacy, fire/egress and municipal code compliance must be completed and checked by qualified professionals.")

# ----------------------- IRRIGATION ESTIMATION -----------------------
elif page=="Irrigation Estimation":
    section("Irrigation & Canal Estimation", "Preliminary quantities for canal lining, excavation and water conveyance.")
    tab1,tab2=st.tabs(["Canal section", "Lining quantities"])
    with tab1:
        canal_len=st.number_input("Canal length (m)", min_value=0.0, value=500.0, key="ir_len")
        bed=st.number_input("Bed width (m)", min_value=0.0, value=1.0, key="ir_bed")
        depth=st.number_input("Water depth (m)", min_value=0.0, value=.8, key="ir_depth")
        side_h=st.number_input("Side slope horizontal:vertical (H:1V)", min_value=0.0, value=1.0, key="ir_side")
        top=bed+2*side_h*depth
        area=(bed+top)*depth/2
        st.metric("Top width", f"{top:.3f} m")
        st.metric("Approx. excavation volume", f"{area*canal_len:.3f} m³")
    with tab2:
        lining_t=st.number_input("Lining thickness (m)", min_value=0.0, value=.075, key="ir_t")
        wetted=bed+2*depth*math.sqrt(1+side_h**2)
        lining_vol=wetted*canal_len*lining_t
        st.metric("Approx. lining concrete volume", f"{lining_vol:.3f} m³")
        if st.button("Add canal lining to BOQ", key="ir_add_boq"):
            add_boq("Canal lining concrete", "m³", lining_vol, rate_lookup("RCC 1:2:4"), "Irrigation")
            st.success("Canal lining quantity added to BOQ. Check rate and specification.")
    st.warning("Hydraulic capacity, sediment, freeboard, seepage, geotechnical stability and authority criteria are not designed by this estimator.")

# ----------------------- CONTRACTOR & WORKFORCE -----------------------
elif page=="Contractor & Workforce":
    section("Contractor & Workforce Management", "Register contractors, subcontractors and labour teams for the selected company workspace.")
    with st.form("workforce_form"):
        person=st.text_input("Worker / contractor / subcontractor name")
        trade=st.selectbox("Trade / role", ["Mason", "Carpenter", "Steel fixer", "Electrician", "Plumber", "Operator", "Site engineer", "Subcontractor", "Other"])
        workers=st.number_input("Number of persons", min_value=1, value=1)
        daily_rate=st.number_input("Daily rate (NPR/person)", min_value=0.0, value=1500.0)
        contact=st.text_input("Contact (optional)")
        if st.form_submit_button("Save workforce record"):
            if person.strip():
                st.session_state.workforce.append({"Name":person.strip(),"Trade":trade,"Persons":int(workers),"Daily Rate (NPR)":daily_rate,"Contact":contact})
                st.success("Workforce record saved.")
            else: st.error("Enter a name.")
    if st.session_state.workforce: st.dataframe(pd.DataFrame(st.session_state.workforce), use_container_width=True, hide_index=True)

# ----------------------- EQUIPMENT MANAGEMENT -----------------------
elif page=="Equipment Management":
    section("Equipment & Machinery Management", "Track equipment availability, hire rates and operating hours.")
    with st.form("equipment_form"):
        eq_name=st.text_input("Equipment name", "Excavator")
        eq_id=st.text_input("Equipment ID / plate (optional)")
        eq_qty=st.number_input("Quantity", min_value=1, value=1)
        eq_rate=st.number_input("Hire rate (NPR/hour)", min_value=0.0, value=4500.0)
        eq_hours=st.number_input("Planned hours", min_value=0.0, value=8.0)
        if st.form_submit_button("Save equipment"):
            st.session_state.equipment.append({"Equipment":eq_name,"ID":eq_id,"Quantity":int(eq_qty),"Rate (NPR/hour)":eq_rate,"Planned Hours":eq_hours,"Estimated Cost (NPR)":eq_qty*eq_rate*eq_hours})
            st.success("Equipment record saved.")
    if st.session_state.equipment: st.dataframe(pd.DataFrame(st.session_state.equipment), use_container_width=True, hide_index=True)

# ----------------------- MATERIAL PROCUREMENT -----------------------
elif page=="Material Procurement":
    section("Material Procurement & Inventory", "Record material requests, suppliers, quantities and purchase values.")
    with st.form("procurement_form"):
        mat=st.text_input("Material name", "Cement")
        supplier=st.text_input("Supplier")
        qty=st.number_input("Quantity", min_value=0.0, value=100.0)
        unit=st.text_input("Unit", "bag")
        unit_rate=st.number_input("Unit rate (NPR)", min_value=0.0, value=900.0)
        status=st.selectbox("Status", ["Requested", "Quoted", "Ordered", "Received", "Paid"])
        if st.form_submit_button("Save procurement record"):
            st.session_state.procurement.append({"Material":mat,"Supplier":supplier,"Quantity":qty,"Unit":unit,"Rate (NPR)":unit_rate,"Total (NPR)":qty*unit_rate,"Status":status})
            st.success("Procurement record saved.")
    if st.session_state.procurement: st.dataframe(pd.DataFrame(st.session_state.procurement), use_container_width=True, hide_index=True)

# ----------------------- QUALITY & SAFETY -----------------------
elif page=="Quality & Safety":
    section("Quality Control & Site Safety", "Maintain inspection and safety observation logs. This is a recordkeeping aid, not a substitute for a project-specific QA/QC or HSE plan.")
    t1,t2=st.tabs(["Quality inspection", "Safety observation"])
    with t1:
        with st.form("quality_form"):
            qdate=st.date_input("Inspection date", date.today())
            activity=st.text_input("Activity / work item")
            location=st.text_input("Location / chainage / floor")
            result=st.selectbox("Inspection result", ["Accepted", "Accepted with comments", "Rejected / rework required", "Pending test"])
            remarks=st.text_area("Remarks / test reference")
            if st.form_submit_button("Save quality log"):
                st.session_state.quality_logs.append({"Date":str(qdate),"Activity":activity,"Location":location,"Result":result,"Remarks":remarks})
                st.success("Quality log saved.")
        if st.session_state.quality_logs: st.dataframe(pd.DataFrame(st.session_state.quality_logs), use_container_width=True, hide_index=True)
    with t2:
        with st.form("safety_form"):
            sdate=st.date_input("Observation date", date.today(), key="safety_date")
            hazard=st.text_input("Hazard / observation")
            risk=st.selectbox("Risk level", ["Low", "Medium", "High", "Critical"])
            action=st.text_area("Corrective action / responsible person")
            if st.form_submit_button("Save safety observation"):
                st.session_state.safety_logs.append({"Date":str(sdate),"Hazard":hazard,"Risk":risk,"Action":action})
                st.success("Safety observation saved.")
        if st.session_state.safety_logs: st.dataframe(pd.DataFrame(st.session_state.safety_logs), use_container_width=True, hide_index=True)

# ----------------------- TENDER & CONTRACT -----------------------
elif page=="Tender & Contract":
    section("Tender & Contract Management", "Prepare a simple tender register and track submission / award status.")
    with st.form("tender_form"):
        tender_name=st.text_input("Tender / contract title")
        client=st.text_input("Client / employer")
        reference=st.text_input("Tender reference number")
        bid_amount=st.number_input("Bid amount (NPR)", min_value=0.0, value=0.0)
        deadline=st.date_input("Submission / milestone date", date.today())
        tender_status=st.selectbox("Status", ["Preparing", "Submitted", "Under evaluation", "Awarded", "Not awarded", "On hold"])
        if st.form_submit_button("Save tender record"):
            st.session_state.tender_records.append({"Tender":tender_name,"Client":client,"Reference":reference,"Bid Amount (NPR)":bid_amount,"Date":str(deadline),"Status":tender_status})
            st.success("Tender record saved.")
    if st.session_state.tender_records: st.dataframe(pd.DataFrame(st.session_state.tender_records), use_container_width=True, hide_index=True)

# ----------------------------- AI ASSISTANT -----------------------------
elif page=="AI Assistant":
    section("AI Civil Engineering Assistant","Optional AI support. Add API credits and configure OPENAI_API_KEY in Streamlit Secrets to enable live answers.")
    st.info("The AI service is optional. All non-AI modules remain available without API credits.")
    prompt=st.text_area("Ask a civil engineering question",placeholder="Example: Explain the material calculation for 10 m³ of 1:2:4 concrete.",height=130)
    if st.button("Ask AI"):
        try:
            api_key=st.secrets.get("OPENAI_API_KEY","")
        except Exception:
            api_key=""
        if not api_key: st.warning("OPENAI_API_KEY is not configured in Streamlit Secrets.")
        elif not prompt.strip(): st.warning("Please enter a question.")
        else:
            try:
                from openai import OpenAI
                client=OpenAI(api_key=api_key)
                with st.spinner("Generating response..."):
                    response=client.chat.completions.create(model="gpt-4o-mini",messages=[{"role":"system","content":"You are a helpful civil engineering education assistant. Explain assumptions and calculations step by step. Use Nepal context where relevant. Do not certify structural safety, replace licensed engineering review, or invent code clauses. State when current local standards must be verified."},{"role":"user","content":prompt}],temperature=.2)
                st.markdown(response.choices[0].message.content)
            except Exception as e: st.error(f"AI request failed: {e}. Check API key, billing and model access.")

# ----------------------------- PHASE 5C / 5D / PHASE 6 MODULES -----------------------------
elif page == "Engineering Calculators Pro":
    section("Engineering Calculators Pro", "Phase 5C • Preliminary quantity calculations. Confirm design assumptions and applicable Nepal standards before construction.")
    calc_tab1, calc_tab2, calc_tab3 = st.tabs(["Concrete & materials", "Reinforcement steel", "Earthwork"])
    with calc_tab1:
        st.markdown("#### Concrete volume and material estimate")
        c1,c2,c3=st.columns(3)
        length=c1.number_input("Length (m)",min_value=0.0,value=5.0,key="p6_conc_l")
        width=c2.number_input("Width (m)",min_value=0.0,value=3.0,key="p6_conc_w")
        depth=c3.number_input("Depth / thickness (m)",min_value=0.0,value=0.15,key="p6_conc_d")
        waste=st.number_input("Wastage (%)",min_value=0.0,max_value=30.0,value=3.0,key="p6_conc_waste")
        wet=length*width*depth
        dry=wet*(1+waste/100)*1.54
        st.metric("Wet concrete volume",f"{wet:,.3f} m³")
        st.metric("Estimated dry volume incl. wastage",f"{dry:,.3f} m³")
        st.caption("Material split depends on the selected mix design. Do not treat nominal ratios as a substitute for a specified mix design or laboratory-approved design mix.")
        ratio=st.selectbox("Illustrative nominal mix ratio (cement : sand : aggregate)",["1:2:4","1:1.5:3","1:3:6"],key="p6_mix")
        a,b,c=map(float,ratio.split(':')); total=a+b+c
        cement_bags=dry*a/total*1440/50
        sand=dry*b/total
        aggregate=dry*c/total
        st.write({"Cement (approx. 50 kg bags)":round(cement_bags,2),"Sand (m³, loose-volume approximation)":round(sand,3),"Aggregate (m³, loose-volume approximation)":round(aggregate,3)})
    with calc_tab2:
        st.markdown("#### Reinforcement bar theoretical weight")
        dia=st.number_input("Bar diameter (mm)",min_value=4.0,max_value=50.0,value=12.0,key="p6_bar_d")
        bar_length=st.number_input("Total bar length (m)",min_value=0.0,value=100.0,key="p6_bar_l")
        bars=st.number_input("Number of bars / repetitions",min_value=1,value=1,key="p6_bar_n")
        unit_weight=dia*dia/162.0
        total_weight=unit_weight*bar_length*bars
        st.metric("Theoretical unit weight",f"{unit_weight:.3f} kg/m")
        st.metric("Total theoretical weight",f"{total_weight:,.2f} kg")
        st.caption("Formula: d²/162 kg/m. Actual procurement quantities must account for bar schedule, bends, laps, hooks, wastage and approved drawings.")
    with calc_tab3:
        st.markdown("#### Average end-area earthwork estimate")
        a1,a2,a3=st.columns(3)
        area1=a1.number_input("End area 1 (m²)",min_value=0.0,value=2.0,key="p6_ea1")
        area2=a2.number_input("End area 2 (m²)",min_value=0.0,value=3.0,key="p6_ea2")
        distance=a3.number_input("Distance between sections (m)",min_value=0.0,value=20.0,key="p6_ed")
        earth=(area1+area2)*0.5*distance
        st.metric("Estimated earthwork volume",f"{earth:,.3f} m³")
        st.caption("Average end-area method; use additional cross-sections and approved measurement rules where terrain changes materially.")
    if st.button("Save calculation summary to workspace",key="p6_save_calc"):
        st.session_state.engineering_calculations.append({"Date":str(date.today()),"Concrete wet volume (m3)":round(locals().get('wet',0),3),"Rebar weight (kg)":round(locals().get('total_weight',0),2),"Earthwork (m3)":round(locals().get('earth',0),3)})
        st.success("Calculation summary saved to this company workspace.")

elif page == "Risk & Issue Register":
    section("Risk & Issue Register", "Phase 5D • Record, assign and monitor project risks and issues. This is an operational register, not an automated safety certification.")
    with st.form("p6_risk_form"):
        cols=st.columns(2)
        risk_title=cols[0].text_input("Risk / issue title")
        project=cols[1].text_input("Project")
        description=st.text_area("Description / potential impact")
        cols=st.columns(3)
        likelihood=cols[0].selectbox("Likelihood",["Low","Medium","High"])
        impact=cols[1].selectbox("Impact",["Low","Medium","High"])
        status=cols[2].selectbox("Status",["Open","Mitigating","Monitoring","Closed"])
        owner=st.text_input("Responsible person")
        mitigation=st.text_area("Mitigation / corrective action")
        submitted=st.form_submit_button("Add risk / issue")
    if submitted:
        if risk_title.strip():
            st.session_state.risk_register.append({"Date":str(date.today()),"Title":risk_title.strip(),"Project":project,"Description":description,"Likelihood":likelihood,"Impact":impact,"Status":status,"Owner":owner,"Mitigation":mitigation})
            st.success("Risk / issue added.")
        else: st.warning("Enter a risk or issue title.")
    if st.session_state.risk_register:
        rdf=pd.DataFrame(st.session_state.risk_register); st.dataframe(rdf,use_container_width=True,hide_index=True); df_download(rdf,"civilai_risk_register.csv")
        if st.button("Export risk register PDF",key="p6_risk_pdf"):
            report=pdf_bytes("Risk and Issue Register",[f"Company: {selected_company_name}",f"Generated: {date.today()}"],rdf)
            if report: st.download_button("Download risk register PDF",report,"civilai_risk_register.pdf","application/pdf")

elif page == "RFI & Technical Queries":
    section("RFI & Technical Queries", "Phase 5D • Track requests for information, design clarifications and technical responses.")
    with st.form("p6_rfi_form"):
        title=st.text_input("RFI subject")
        project=st.text_input("Project")
        drawing=st.text_input("Drawing / specification reference")
        raised_by=st.text_input("Raised by")
        due=st.date_input("Response required by",value=date.today()+timedelta(days=7))
        question=st.text_area("Technical query")
        response=st.text_area("Response / instruction (if received)")
        state=st.selectbox("Status",["Draft","Submitted","Under review","Responded","Closed"])
        ok=st.form_submit_button("Save RFI")
    if ok:
        if title.strip() and question.strip():
            st.session_state.rfi_register.append({"RFI":f"RFI-{len(st.session_state.rfi_register)+1:04d}","Subject":title,"Project":project,"Reference":drawing,"Raised By":raised_by,"Due":str(due),"Query":question,"Response":response,"Status":state,"Created":str(date.today())})
            st.success("RFI saved.")
        else: st.warning("Subject and technical query are required.")
    if st.session_state.rfi_register:
        qdf=pd.DataFrame(st.session_state.rfi_register); st.dataframe(qdf,use_container_width=True,hide_index=True); df_download(qdf,"civilai_rfi_register.csv")

elif page == "Variation & Change Orders":
    section("Variation & Change Orders", "Phase 5D • Maintain a record of proposed changes and their cost/time effects. Approval must follow the contract and employer procedures.")
    with st.form("p6_vo_form"):
        subject=st.text_input("Change / variation description")
        project=st.text_input("Project")
        reference=st.text_input("Instruction / drawing reference")
        amount=st.number_input("Estimated cost impact (NPR)",value=0.0)
        days=st.number_input("Estimated time impact (days)",value=0,min_value=-3650,max_value=3650)
        reason=st.text_area("Reason and scope")
        state=st.selectbox("Approval status",["Proposed","Under review","Approved","Rejected","Implemented"])
        ok=st.form_submit_button("Add change order")
    if ok:
        if subject.strip():
            st.session_state.variation_orders.append({"VO":f"VO-{len(st.session_state.variation_orders)+1:04d}","Date":str(date.today()),"Project":project,"Description":subject,"Reference":reference,"Cost Impact (NPR)":amount,"Time Impact (days)":days,"Reason":reason,"Status":state})
            st.success("Change order recorded.")
        else: st.warning("Enter a change description.")
    if st.session_state.variation_orders:
        vdf=pd.DataFrame(st.session_state.variation_orders); st.dataframe(vdf,use_container_width=True,hide_index=True); st.metric("Total proposed cost impact",money(pd.to_numeric(vdf["Cost Impact (NPR)"],errors="coerce").fillna(0).sum())); df_download(vdf,"civilai_variations.csv")

elif page == "Document Register":
    section("Document Register", "Phase 5D • Track drawing, specification, method statement and correspondence revisions. Files themselves are not uploaded to permanent cloud storage in this release.")
    with st.form("p6_doc_form"):
        name=st.text_input("Document title")
        dtype=st.selectbox("Document type",["Drawing","Specification","Method Statement","Inspection Request","Correspondence","Other"])
        ref=st.text_input("Document number / reference")
        revision=st.text_input("Revision",value="A")
        project=st.text_input("Project")
        status=st.selectbox("Status",["Draft","For Review","Approved","Superseded","Rejected"])
        remarks=st.text_area("Remarks")
        ok=st.form_submit_button("Add document record")
    if ok:
        if name.strip() and ref.strip():
            st.session_state.document_register.append({"Title":name,"Type":dtype,"Reference":ref,"Revision":revision,"Project":project,"Status":status,"Remarks":remarks,"Registered":str(date.today())})
            st.success("Document record added.")
        else: st.warning("Document title and reference are required.")
    if st.session_state.document_register:
        ddf=pd.DataFrame(st.session_state.document_register); st.dataframe(ddf,use_container_width=True,hide_index=True); df_download(ddf,"civilai_document_register.csv")

elif page == "Daily Site Diary":
    section("Daily Site Diary", "Phase 6 • Record daily progress, labour, equipment, weather and site instructions.")
    with st.form("p6_diary_form"):
        project=st.text_input("Project")
        work_date=st.date_input("Work date",value=date.today())
        weather=st.selectbox("Weather",["Clear","Cloudy","Rain","Heavy rain","Other"])
        workers=st.number_input("Workers on site",min_value=0,value=0)
        equipment_note=st.text_input("Equipment deployed")
        progress=st.text_area("Work completed / progress")
        constraints=st.text_area("Delays, constraints or safety observations")
        instructions=st.text_area("Site instructions / visitors")
        ok=st.form_submit_button("Save daily site diary")
    if ok:
        if project.strip() and progress.strip():
            st.session_state.daily_site_diary.append({"Date":str(work_date),"Project":project,"Weather":weather,"Workers":workers,"Equipment":equipment_note,"Progress":progress,"Constraints":constraints,"Instructions":instructions})
            st.success("Daily diary saved.")
        else: st.warning("Project and progress description are required.")
    if st.session_state.daily_site_diary:
        sdf=pd.DataFrame(st.session_state.daily_site_diary); st.dataframe(sdf,use_container_width=True,hide_index=True); df_download(sdf,"civilai_daily_site_diary.csv")

elif page == "Phase 6 Portfolio Control":
    section("Phase 6 Portfolio Control", "Combined portfolio dashboard • Uses the records in the selected company workspace.")
    projects=pd.DataFrame(st.session_state.projects); boq=pd.DataFrame(st.session_state.boq); expenses=pd.DataFrame(st.session_state.expenses)
    risks=pd.DataFrame(st.session_state.risk_register); rfis=pd.DataFrame(st.session_state.rfi_register); variations=pd.DataFrame(st.session_state.variation_orders); diaries=pd.DataFrame(st.session_state.daily_site_diary)
    def nsum(df,col):
        return float(pd.to_numeric(df[col],errors="coerce").fillna(0).sum()) if col in df else 0.0
    pbudget=nsum(projects,"Budget (NPR)"); btotal=nsum(boq,"Amount (NPR)"); etotal=nsum(expenses,"Amount")
    k=st.columns(4); k[0].metric("Projects",len(projects)); k[1].metric("Portfolio budget",money(pbudget)); k[2].metric("BOQ total",money(btotal)); k[3].metric("Expenses",money(etotal))
    k=st.columns(4); k[0].metric("Open risks / issues",sum(1 for x in st.session_state.risk_register if x.get("Status")!="Closed")); k[1].metric("Open RFIs",sum(1 for x in st.session_state.rfi_register if x.get("Status") not in ["Closed","Responded"])); k[2].metric("Change orders",len(variations)); k[3].metric("Daily site records",len(diaries))
    if not projects.empty: st.markdown("#### Project portfolio"); st.dataframe(projects,use_container_width=True,hide_index=True)
    if not risks.empty: st.markdown("#### Risk summary"); st.dataframe(risks,use_container_width=True,hide_index=True)
    if not diaries.empty: st.markdown("#### Recent site diary"); st.dataframe(diaries.tail(10),use_container_width=True,hide_index=True)
    st.info("Financial indicators are summaries of recorded data only. They are not certified valuations, forecasts or contractual payment certificates.")

# Save the complete workspace to Supabase on each app run. RLS enforces company membership.
try:
    workspace_payload = {k: st.session_state.get(k) for k in workspace_keys}
    supabase.table("civilai_workspaces").upsert({
        "company_id": st.session_state.civilai_company_id,
        "workspace_data": workspace_payload,
        "updated_by": user_id,
        "updated_at": datetime.utcnow().isoformat()
    }, on_conflict="company_id").execute()
    st.session_state.cloud_save_status = "Saved to cloud"
except Exception as cloud_exc:
    st.session_state.cloud_save_status = f"Cloud save issue: {cloud_exc}"
    st.warning(f"Your current changes may not have reached the cloud. Please check your connection and database policies. Details: {cloud_exc}")

# ----------------------------- FOOTER / DATA -----------------------------
st.markdown("---")
st.caption("CivilAI Nepal Professional Edition — Combined Phase 5C + 5D + 6 • Department-based construction platform • Supabase cloud workspace enabled • Preliminary engineering and project-management support. Verify all rates, quantities, designs and statutory requirements with qualified professionals and the relevant Nepal authority.")
with st.sidebar.expander("Workspace data"):
    st.caption('Workspace data is synchronized with your selected Supabase company workspace. Keep downloading backups periodically.')
    export={k:st.session_state[k] for k in ["projects","boq","expenses","quotes","company","rates","schedule","drawings","drawing_measurements","water_items","drain_items","building_items","irrigation_items","workforce","equipment","procurement","quality_logs","safety_logs","tender_records","risk_register","rfi_register","variation_orders","document_register","daily_site_diary","engineering_calculations"]}
    st.download_button("Download workspace backup (JSON)",json.dumps(export,indent=2,default=str),"civilai_workspace_backup.json","application/json")
    uploaded=st.file_uploader("Restore workspace backup",type=["json"])
    if uploaded is not None and st.button("Restore backup"):
        try:
            data=json.load(uploaded)
            for k in export:
                if k in data: st.session_state[k]=data[k]
            st.success("Workspace restored for this session."); st.rerun()
        except Exception as e: st.error(f"Invalid backup file: {e}")


On Sat, 19 Dec 2026, 21:38 Kiran Nyaupane, <kiran1115n@gmail.com> wrote:
import streamlit as st
import pandas as pd
import json, io, uuid, math
from datetime import date, datetime, timedelta
from html import escape

st.set_page_config(page_title="CivilAI Nepal Professional Edition — Phase 6", page_icon="🏗️", layout="wide", initial_sidebar_state="expanded")
APP_RELEASE = "CivilAI Nepal Professional Edition — Combined Phase 5C + 5D + 6"

# ----------------------------- THEME ---------------------------------
# Choose System to follow the device/browser appearance preference.
appearance = st.sidebar.selectbox(
    "🎨 Appearance",
    ["System", "Light", "Dark"],
    index=0,
    key="civilai_appearance",
    help="System follows your device appearance setting when supported by your browser."
)

if appearance == "Dark":
    page_bg, panel_bg, panel_alt = "#0b1220", "#111c2e", "#17263b"
    text_color, muted_color, border_color = "#e7eef8", "#a9bad0", "#2a3b52"
    input_bg, metric_value, table_bg = "#17263b", "#f3f7fc", "#111c2e"
elif appearance == "System":
    page_bg, panel_bg, panel_alt = ("var(--civilai-page-bg)", "var(--civilai-panel-bg)", "var(--civilai-panel-alt)")
    text_color, muted_color, border_color = ("var(--civilai-text)", "var(--civilai-muted)", "var(--civilai-border)")
    input_bg, metric_value, table_bg = ("var(--civilai-input)", "var(--civilai-metric)", "var(--civilai-table)")
else:
    page_bg, panel_bg, panel_alt = "#f4f8fc", "#ffffff", "#edf3f8"
    text_color, muted_color, border_color = "#18324a", "#60758a", "#dce7f0"
    input_bg, metric_value, table_bg = "#ffffff", "#123653", "#ffffff"

st.markdown(f"""<style>
:root {{
  --civilai-page-bg:#f4f8fc; --civilai-panel-bg:#ffffff;
  --civilai-panel-alt:#edf3f8; --civilai-text:#18324a;
  --civilai-muted:#60758a; --civilai-border:#dce7f0;
  --civilai-input:#ffffff; --civilai-metric:#123653; --civilai-table:#ffffff;
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --civilai-page-bg:#0b1220; --civilai-panel-bg:#111c2e;
    --civilai-panel-alt:#17263b; --civilai-text:#e7eef8;
    --civilai-muted:#a9bad0; --civilai-border:#2a3b52;
    --civilai-input:#17263b; --civilai-metric:#f3f7fc; --civilai-table:#111c2e;
  }}
}}
:root {{--navy:#10243a;--blue:#1769aa;--cyan:#12a6a6;--gold:#f0ad4e;--page-bg:{page_bg};--panel-bg:{panel_bg};--text-color:{text_color};--muted-color:{muted_color};--border-color:{border_color};--input-bg:{input_bg};}}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"] {{background:{page_bg};color:{text_color};}}
[data-testid="stHeader"] {{background:transparent;}}
.block-container,.stMarkdown,.stMarkdown p,.stMarkdown li,.stText,label,[data-testid="stWidgetLabel"] p {{color:{text_color};}}
[data-testid="stCaptionContainer"] {{color:{muted_color};}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,#10243a,#173e5d);color:white;}}
[data-testid="stSidebar"] * {{color:white;}}
.hero {{padding:22px 26px;border-radius:18px;background:linear-gradient(115deg,#10243a,#1769aa,#12a6a6);color:white;margin-bottom:18px;}}
.hero h1 {{color:white;margin:0;font-size:30px;}} .hero p {{color:#e8f5ff;margin:6px 0 0;}}
.kpi {{background:{panel_bg};border:1px solid {border_color};border-radius:14px;padding:16px;box-shadow:0 3px 12px rgba(0,0,0,.10);}}
.kpi small {{color:{muted_color};}} .kpi strong {{display:block;font-size:25px;color:{metric_value};margin-top:4px;}}
.section {{color:{text_color};border-bottom:2px solid #12a6a6;padding-bottom:6px;margin-top:10px;}}
.stButton>button,[data-testid="stFormSubmitButton"] button {{border-radius:9px;border:0;background:linear-gradient(90deg,#1769aa,#12a6a6);color:white;font-weight:600;}}
div[data-testid="stMetric"] {{background:{panel_bg};color:{text_color};padding:12px;border-radius:12px;border:1px solid {border_color};}}
div[data-testid="stMetric"] label,div[data-testid="stMetric"] [data-testid="stMetricLabel"] {{color:{muted_color}!important;}}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {{color:{metric_value}!important;}}
.stTextInput input,.stNumberInput input,.stTextArea textarea,[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div {{background-color:{input_bg}!important;color:{text_color}!important;border-color:{border_color}!important;}}
[data-baseweb="popover"],[role="listbox"] {{background-color:{panel_bg}!important;color:{text_color}!important;}}
.stTabs [data-baseweb="tab"] {{color:{text_color};}}
[data-testid="stExpander"] {{background:{panel_bg};border:1px solid {border_color};border-radius:10px;}}
[data-testid="stDataFrame"],[data-testid="stTable"] {{background:{table_bg};color:{text_color};border:1px solid {border_color};border-radius:8px;}}
hr {{border-color:{border_color};}}

/* Premium CivilAI visual layer */
html, body, [class*="css"] {{
  font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
}}
.block-container {{
  max-width: 1500px;
  padding-top: 1.5rem;
  padding-bottom: 3rem;
}}
.hero {{
  position: relative;
  overflow: hidden;
  padding: 30px 32px;
  border: 1px solid rgba(255,255,255,.16);
  box-shadow: 0 12px 30px rgba(10,35,60,.18);
}}
.hero:after {{
  content: "🏗️";
  position: absolute;
  right: 34px;
  top: 8px;
  font-size: 76px;
  opacity: .14;
  transform: rotate(-9deg);
}}
.hero h1 {{ letter-spacing: -.6px; font-weight: 800; }}
.hero p {{ font-size: 14px; letter-spacing: .2px; }}
.section {{
  font-size: 1.16rem;
  font-weight: 750;
  letter-spacing: -.2px;
  padding: 0 0 9px 2px;
  margin: 1.4rem 0 .9rem;
}}
.kpi {{
  min-height: 104px;
  transition: transform .18s ease, box-shadow .18s ease;
}}
.kpi:hover {{
  transform: translateY(-2px);
  box-shadow: 0 9px 22px rgba(10,35,60,.14);
}}
.kpi small {{
  text-transform: uppercase;
  font-size: 11px;
  letter-spacing: .8px;
  font-weight: 700;
}}
.kpi strong {{ font-size: clamp(20px, 2vw, 27px); }}
[data-testid="stSidebar"] {{
  border-right: 1px solid rgba(255,255,255,.12);
}}
[data-testid="stSidebar"] [data-testid="stRadio"] > div {{
  gap: 5px;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label {{
  padding: 7px 9px;
  border-radius: 8px;
  transition: background .15s ease;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
  background: rgba(255,255,255,.13);
}}
.stButton > button, [data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button {{
  min-height: 42px;
  padding: 0 16px;
  border-radius: 10px;
  box-shadow: 0 3px 9px rgba(23,105,170,.16);
  transition: transform .15s ease, filter .15s ease, box-shadow .15s ease;
}}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {{
  filter: brightness(1.08);
  transform: translateY(-1px);
  box-shadow: 0 6px 15px rgba(23,105,170,.22);
}}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {{
  border-radius: 13px;
}}
[data-testid="stMetric"] {{
  box-shadow: 0 3px 12px rgba(0,0,0,.07);
}}
[data-testid="stTabs"] [data-baseweb="tab-list"] {{
  gap: 7px;
}}
[data-testid="stTabs"] [data-baseweb="tab"] {{
  border-radius: 9px 9px 0 0;
  padding: 9px 14px;
  font-weight: 650;
}}
[data-testid="stExpander"] summary {{
  font-weight: 650;
}}
[data-testid="stDataFrame"], [data-testid="stTable"] {{
  overflow: hidden;
}}
[data-testid="stDataFrame"] [role="grid"],
[data-testid="stDataFrame"] canvas {{
  border-radius: 8px;
}}
input, textarea {{
  border-radius: 8px !important;
}}
[data-baseweb="select"] > div {{
  border-radius: 8px !important;
}}
[data-testid="stAlert"] {{
  border-radius: 10px;
}}
a {{ text-decoration-thickness: 1px; text-underline-offset: 3px; }}
@media (max-width: 700px) {{
  .block-container {{ padding: 1rem .8rem 2rem; }}
  .hero {{ padding: 22px 18px; }}
  .hero h1 {{ font-size: 24px; }}
  .hero:after {{ right: 12px; top: 12px; font-size: 48px; }}
  .kpi {{ padding: 12px; min-height: 88px; }}
}}
</style>""", unsafe_allow_html=True)

# ---------------------- SUPABASE AUTH & CLOUD WORKSPACE ----------------------
# Configure SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.
# Use the Supabase publishable/anon key only; never put a service-role key here.
def get_supabase_client():
    try:
        from supabase import create_client
        url = st.secrets.get("SUPABASE_URL", "")
        key = st.secrets.get("SUPABASE_KEY", "")
    except Exception:
        url, key = "", ""
    if not url or not key:
        return None
    try:
        return create_client(url, key)
    except Exception as exc:
        st.error(f"Could not connect to Supabase: {exc}")
        return None

supabase = get_supabase_client()
if supabase is None:
    st.error("Supabase is not configured. Add SUPABASE_URL and SUPABASE_KEY in Streamlit App → Settings → Secrets.")
    st.code('[supabase]\nSUPABASE_URL = "https://YOUR_PROJECT.supabase.co"\nSUPABASE_KEY = "YOUR_PUBLISHABLE_OR_ANON_KEY"', language="toml")
    st.stop()

# Authentication tokens are held only in this Streamlit browser session.
if "civilai_access_token" in st.session_state and "civilai_refresh_token" in st.session_state:
    try:
        supabase.auth.set_session(st.session_state.civilai_access_token, st.session_state.civilai_refresh_token)
    except Exception:
        st.session_state.pop("civilai_access_token", None)
        st.session_state.pop("civilai_refresh_token", None)
        st.session_state.pop("civilai_user", None)

if not st.session_state.get("civilai_user"):
    st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Secure cloud workspace • Sign in or create an account</p></div>', unsafe_allow_html=True)
    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("civilai_login_form"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Sign in", use_container_width=True)
        if login_submit:
            try:
                result = supabase.auth.sign_in_with_password({"email": login_email.strip(), "password": login_password})
                if result.user and result.session:
                    st.session_state.civilai_user = {"id": result.user.id, "email": result.user.email}
                    st.session_state.civilai_access_token = result.session.access_token
                    st.session_state.civilai_refresh_token = result.session.refresh_token
                    st.rerun()
            except Exception as exc:
                st.error(f"Sign in failed: {exc}")
    with signup_tab:
        with st.form("civilai_signup_form"):
            signup_name = st.text_input("Your name")
            signup_company = st.text_input("Company / consultancy name", value="My Civil Engineering Company")
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input("Create password (minimum 8 characters)", type="password", key="signup_password")
            signup_submit = st.form_submit_button("Create secure account", use_container_width=True)
        if signup_submit:
            if not signup_name.strip() or not signup_company.strip() or not signup_email.strip() or len(signup_password) < 8:
                st.error("Please complete all fields. Password must contain at least 8 characters.")
            else:
                try:
                    result = supabase.auth.sign_up({"email": signup_email.strip(), "password": signup_password,
                                                    "options": {"data": {"full_name": signup_name.strip()}}})
                    if result.user and result.session:
                        st.session_state.civilai_user = {"id": result.user.id, "email": result.user.email}
                        st.session_state.civilai_access_token = result.session.access_token
                        st.session_state.civilai_refresh_token = result.session.refresh_token
                        st.session_state.civilai_new_company = signup_company.strip()
                        st.rerun()
                    else:
                        st.success("Account created. Check your email to confirm it, then return here and sign in.")
                except Exception as exc:
                    st.error(f"Account creation failed: {exc}")
    st.info("Your projects and company workspace are stored in your Supabase cloud database. Each signed-in user can access only companies they belong to.")
    st.stop()

# Resolve the user's company memberships; first-time users create their own company.
user_id = st.session_state.civilai_user["id"]
try:
    membership_response = (
        supabase.table("company_members")
        .select("company_id, role, companies(name)")
        .eq("user_id", user_id)
        .execute()
    )
    memberships = getattr(membership_response, "data", None) if membership_response is not None else None
    memberships = memberships or []
except Exception as exc:
    st.error(f"Could not load company memberships. Run supabase_setup.sql first. Details: {exc}")
    st.stop()

if not memberships:
    st.markdown('<div class="hero"><h1>Set up your company workspace</h1><p>Create your company space to begin saving projects in the cloud.</p></div>', unsafe_allow_html=True)
    first_company = st.text_input("Company / consultancy name", value=st.session_state.get("civilai_new_company", "CivilAI Nepal"))
    if st.button("Create company workspace", type="primary"):
        try:
            supabase.rpc("create_civilai_company", {"company_name": first_company.strip()}).execute()
            st.success("Company workspace created.")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not create company. Check that supabase_setup.sql has been run. Details: {exc}")
    if st.button("Sign out"):
        try: supabase.auth.sign_out()
        except Exception: pass
        for k in ["civilai_user", "civilai_access_token", "civilai_refresh_token"]: st.session_state.pop(k, None)
        st.rerun()
    st.stop()

membership_labels = []
for m in memberships:
    company_data = m.get("companies") or {}
    membership_labels.append((m["company_id"], company_data.get("name", "Company"), m.get("role", "member")))
if len(membership_labels) == 1:
    selected_company_id, selected_company_name, selected_role = membership_labels[0]
else:
    labels = {f"{name} ({role})": (cid, name, role) for cid, name, role in membership_labels}
    chosen_label = st.sidebar.selectbox("Company workspace", list(labels.keys()))
    selected_company_id, selected_company_name, selected_role = labels[chosen_label]
st.session_state.civilai_company_id = selected_company_id
st.session_state.civilai_company_name = selected_company_name
st.sidebar.caption(f"Signed in: {st.session_state.civilai_user.get('email', '')}")
st.sidebar.caption(f"Workspace: {selected_company_name} • {selected_role}")
if st.sidebar.button("Sign out", key="civilai_signout"):
    try: supabase.auth.sign_out()
    except Exception: pass
    for k in ["civilai_user", "civilai_access_token", "civilai_refresh_token", "civilai_company_id", "cloud_workspace_loaded"]:
        st.session_state.pop(k, None)
    st.rerun()

# ----------------------------- STATE ---------------------------------
def init_state():
    defaults = {
        "projects": [], "boq": [], "expenses": [], "quotes": [], "company": {"name":"CivilAI Nepal", "address":"Nepal", "phone":"", "email":""},
        "rates": [
            {"Item":"Cement (50 kg bag)","Unit":"bag","Rate":900.0,"Category":"Material"},
            {"Item":"Sand","Unit":"m³","Rate":2200.0,"Category":"Material"},
            {"Item":"Aggregate","Unit":"m³","Rate":2600.0,"Category":"Material"},
            {"Item":"Reinforcement steel","Unit":"kg","Rate":115.0,"Category":"Material"},
            {"Item":"Bricks","Unit":"piece","Rate":18.0,"Category":"Material"},
            {"Item":"Skilled labour","Unit":"day","Rate":1500.0,"Category":"Labour"},
            {"Item":"Unskilled labour","Unit":"day","Rate":1000.0,"Category":"Labour"},
            {"Item":"Excavation","Unit":"m³","Rate":450.0,"Category":"Work"},
            {"Item":"PCC 1:4:8","Unit":"m³","Rate":9500.0,"Category":"Work"},
            {"Item":"RCC 1:2:4","Unit":"m³","Rate":14500.0,"Category":"Work"},
        ],
        "schedule": [], "drawings": [], "drawing_measurements": [], "water_items": [], "drain_items": [],
        "building_items": [], "irrigation_items": [], "workforce": [], "equipment": [],
        "procurement": [], "quality_logs": [], "safety_logs": [], "tender_records": [],
        "risk_register": [], "rfi_register": [], "variation_orders": [], "document_register": [], "daily_site_diary": [], "engineering_calculations": []
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init_state()

# Load the selected company's persistent workspace after defaults are initialized.
workspace_keys = ["projects", "boq", "expenses", "quotes", "company", "rates", "schedule", "drawings", "drawing_measurements", "water_items", "drain_items", "building_items", "irrigation_items", "workforce", "equipment", "procurement", "quality_logs", "safety_logs", "tender_records", "risk_register", "rfi_register", "variation_orders", "document_register", "daily_site_diary", "engineering_calculations"]
load_key = f"{st.session_state.civilai_company_id}"
if st.session_state.get("cloud_workspace_loaded") != load_key:
    try:
        # Avoid maybe_single(): some client/server combinations return None for an
        # empty result, which makes chaining .data raise the reported NoneType error.
        workspace_response = (
            supabase.table("civilai_workspaces")
            .select("workspace_data")
            .eq("company_id", st.session_state.civilai_company_id)
            .limit(1)
            .execute()
        )
        workspace_rows = getattr(workspace_response, "data", None) if workspace_response is not None else None
        saved = workspace_rows[0] if isinstance(workspace_rows, list) and workspace_rows else None
        if saved and isinstance(saved.get("workspace_data"), dict):
            for key in workspace_keys:
                if key in saved["workspace_data"]:
                    st.session_state[key] = saved["workspace_data"][key]
        else:
            # A new company has no saved workspace row yet; initialize it locally.
            st.session_state.company["name"] = st.session_state.civilai_company_name
        st.session_state.cloud_workspace_loaded = load_key
    except Exception as exc:
        st.error(f"Could not load cloud workspace: {exc}")
        st.caption("Check that the civilai_workspaces table exists and that the signed-in user is a member of this company.")
        st.stop()

# ----------------------------- HELPERS ---------------------------------
def money(x):
    try: return f"NPR {float(x):,.2f}"
    except: return "NPR 0.00"
def df_download(df, name):
    data = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Download CSV", data, file_name=name, mime="text/csv", key=f"csv_{name}_{len(data)}")
def add_boq(item, unit, qty, rate, category="General", project=""):
    qty=float(qty); rate=float(rate)
    st.session_state.boq.append({"ID":str(uuid.uuid4())[:8],"Project":project,"Category":category,"Description":item,"Unit":unit,"Quantity":qty,"Rate (NPR)":rate,"Amount (NPR)":qty*rate})
def show_boq():
    if not st.session_state.boq:
        st.info("No BOQ items added yet."); return
    df=pd.DataFrame(st.session_state.boq)
    st.dataframe(df, use_container_width=True, hide_index=True)
    total=float(df["Amount (NPR)"].sum())
    st.metric("BOQ Total",money(total))
    c1,c2=st.columns(2)
    with c1: df_download(df,"civilai_boq.csv")
    with c2:
        if st.button("Clear BOQ", key="clear_boq"):
            st.session_state.boq=[]; st.rerun()
def pdf_bytes(title, paragraphs, table_df=None):
    """Build a PDF report and return its bytes; errors are shown in the app."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        )

        buffer = io.BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )
        styles = getSampleStyleSheet()
        company_name = st.session_state.company.get("name", "CivilAI Nepal")
        story = [
            Paragraph(escape(str(company_name)), styles["Title"]),
            Paragraph(escape(str(title)), styles["Heading2"]),
            Spacer(1, 8),
        ]
        for paragraph in paragraphs:
            story.append(Paragraph(escape(str(paragraph)), styles["BodyText"]))
            story.append(Spacer(1, 5))

        if table_df is not None and not table_df.empty:
            table_data = [list(map(str, table_df.columns))]
            table_data.extend(table_df.astype(str).values.tolist())
            report_table = Table(table_data, repeatRows=1)
            report_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1769aa")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(report_table)

        document.build(story)
        return buffer.getvalue()
    except Exception as exc:
        st.error(
            f"PDF generation failed: {exc}. "
            "Check that requirements.txt includes reportlab."
        )
        return None

def rate_lookup(item):
    for r in st.session_state.rates:
        if r["Item"].lower()==item.lower(): return float(r["Rate"])
    return 0.0

def section(title, help_text=None):
    st.markdown(f'<h3 class="section">{escape(title)}</h3>',unsafe_allow_html=True)
    if help_text: st.caption(help_text)

# ----------------------------- SIDEBAR ---------------------------------
DEPARTMENT_PAGES = {
    "🏠 Building & House Construction": ["Building & House Construction", "RCC Calculator", "Material Calculators", "Drawing Takeoff"],
    "🛣️ Road & Highway": ["Road & Highway Estimation", "Surveying Tools", "Drainage & Sewerage"],
    "🌉 Bridge & Structures": ["Bridge Estimation", "RCC Calculator", "Surveying Tools"],
    "💧 Water Supply & Irrigation": ["Water Supply Estimation", "Irrigation Estimation", "Drainage & Sewerage"],
    "📐 Surveying & GIS": ["Surveying Tools", "Drawing Takeoff"],
    "👷 Construction & Site Management": ["Project Management", "Project Schedule", "Contractor & Workforce", "Equipment Management", "Quality & Safety", "Material Procurement", "Expense Management"],
    "💰 Estimation, Finance & Tender": ["BOQ Generator", "Project Cost Estimator", "Nepal Rate Library", "Quotation Generator", "Tender & Contract", "PDF Reports", "Advanced Reports"],
    "🏢 Company & Administration": ["Dashboard", "Professional Dashboard", "Company Settings", "AI Assistant"],
    "🚀 Phase 5C / 5D / Phase 6": ["Phase 6 Portfolio Control", "Engineering Calculators Pro", "Risk & Issue Register", "RFI & Technical Queries", "Variation & Change Orders", "Document Register", "Daily Site Diary"]
}
MODULES = sorted(set(x for pages in DEPARTMENT_PAGES.values() for x in pages) | {"Dashboard", "Project Management", "BOQ Generator", "Project Cost Estimator", "Material Calculators", "Nepal Rate Library", "PDF Reports", "Quotation Generator", "Drawing Takeoff", "Project Schedule", "Expense Management", "Company Settings", "RCC Calculator", "Road & Highway Estimation", "Bridge Estimation", "Surveying Tools", "Water Supply Estimation", "Drainage & Sewerage", "Advanced Reports", "Professional Dashboard", "AI Assistant"})
st.sidebar.markdown("# 🏗️ CivilAI Nepal")
st.sidebar.caption("Integrated Construction Engineering & Management Platform")
PORTFOLIO_HOME = "🏠 Portfolio Home"
DEPARTMENT_ICONS = {
    "🏠 Building & House Construction": ("🏠", "Building design, RCC, materials and drawing takeoff"),
    "🛣️ Road & Highway": ("🛣️", "Road estimation, surveying and drainage"),
    "🌉 Bridge & Structures": ("🌉", "Bridge works, structural estimation and RCC"),
    "💧 Water Supply & Irrigation": ("💧", "Water supply, irrigation and sewerage systems"),
    "📐 Surveying & GIS": ("📐", "Survey tools, measurements and drawing quantities"),
    "👷 Construction & Site Management": ("👷", "Projects, schedules, workforce, equipment and site controls"),
    "💰 Estimation, Finance & Tender": ("💰", "BOQ, cost estimates, Nepal rates, quotations and tenders"),
    "🏢 Company & Administration": ("🏢", "Company workspace, dashboards, settings and AI assistant"),
    "🚀 Phase 5C / 5D / Phase 6": ("🚀", "Portfolio control, engineering tools, risks, RFIs and site diary"),
}

DEPARTMENT_OVERVIEW = "📌 Department Overview"

def open_portfolio_department(dept):
    st.session_state["civilai_department_selector_v2"] = dept
    st.session_state["civilai_department_module_selector_v2"] = DEPARTMENT_OVERVIEW

def open_department_module(module, dept=None):
    if dept:
        st.session_state["civilai_department_selector_v2"] = dept
    st.session_state["civilai_department_module_selector_v2"] = module

st.sidebar.markdown("# 🏗️ CivilAI Nepal")
st.sidebar.caption("Integrated Construction Engineering & Management Platform")
nav_options = [PORTFOLIO_HOME] + list(DEPARTMENT_PAGES.keys())
# Start every new Streamlit session on the main portfolio home.
# Department navigation remains available after the user clicks a department card.
if "civilai_department_selector_v2" not in st.session_state:
    st.session_state["civilai_department_selector_v2"] = PORTFOLIO_HOME
department = st.sidebar.selectbox("PORTFOLIO / DEPARTMENT", nav_options, key="civilai_department_selector_v2")
if department == PORTFOLIO_HOME:
    page = "Portfolio Home"
else:
    page_options = [DEPARTMENT_OVERVIEW] + list(dict.fromkeys(DEPARTMENT_PAGES[department]))
    current_module = st.session_state.get("civilai_department_module_selector_v2", DEPARTMENT_OVERVIEW)
    module_index = page_options.index(current_module) if current_module in page_options else 0
    page = st.sidebar.radio("DEPARTMENT MODULES", page_options, index=module_index, key="civilai_department_module_selector_v2")
with st.sidebar.expander("All platform modules"):
    st.caption("Choose a department above to open its modules.")
    st.write(" • ".join(MODULES))
st.sidebar.markdown("---")
st.sidebar.caption("Combined Phase 5C + 5D + 6 • Nepal construction workspace")

st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Professional Civil Engineering • Project Delivery • Construction Management</p></div>',unsafe_allow_html=True)

# ----------------------------- PORTFOLIO HOME -----------------------------
if page == "Portfolio Home":
    section("Your Engineering Portfolio", "Choose a major department below. Each card opens its dedicated workspace and tools.")
    projects_home = pd.DataFrame(st.session_state.get("projects", []))
    boq_home = pd.DataFrame(st.session_state.get("boq", []))
    expenses_home = pd.DataFrame(st.session_state.get("expenses", []))
    def home_sum(df, col):
        return float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum()) if col in df.columns else 0.0
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Total Projects", len(projects_home))
    h2.metric("BOQ Items", len(boq_home))
    h3.metric("BOQ Value", money(home_sum(boq_home, "Amount (NPR)")))
    h4.metric("Recorded Expenses", money(home_sum(expenses_home, "Amount")))
    st.markdown("### Explore Departments")
    dept_items = list(DEPARTMENT_PAGES.items())
    for start in range(0, len(dept_items), 3):
        cols = st.columns(3, gap="large")
        for col, (dept, module_list) in zip(cols, dept_items[start:start+3]):
            icon, description = DEPARTMENT_ICONS[dept]
            with col:
                with st.container(border=True):
                    st.markdown(f"<div style='font-size:38px;line-height:1.2'>{icon}</div>", unsafe_allow_html=True)
                    st.markdown(f"#### {escape(dept.split(' ', 1)[1])}")
                    st.caption(description)
                    st.caption(f"{len(module_list)} available modules")
                    st.button("Open department  →", key=f"portfolio_open_{start}_{dept}", use_container_width=True,
                              on_click=open_portfolio_department, args=(dept,))
    st.markdown("### Quick Access")
    quick_items = [
        ("📁 Project Management", "Construction project register", "Construction & Site Management", "Project Management"),
        ("🧾 BOQ Generator", "Quantities, rates and item totals", "Estimation, Finance & Tender", "BOQ Generator"),
        ("💵 Project Cost Estimator", "Estimate project costs", "Estimation, Finance & Tender", "Project Cost Estimator"),
        ("📐 Drawing Takeoff", "Measure drawings and transfer quantities", "Building & House Construction", "Drawing Takeoff"),
        ("📊 Portfolio Control", "Project-wide performance and controls", "🚀 Phase 5C / 5D / Phase 6", "Phase 6 Portfolio Control"),
        ("📄 PDF Reports", "Prepare project reports", "Estimation, Finance & Tender", "PDF Reports"),
    ]
    qcols = st.columns(3, gap="large")
    for i, (label, desc, dept, module) in enumerate(quick_items):
        with qcols[i % 3]:
            with st.container(border=True):
                st.markdown(f"#### {label}")
                st.caption(desc)
                def _open_quick(d=dept, m=module):
                    st.session_state["civilai_department_selector_v2"] = d
                    st.session_state["civilai_department_module_selector_v2"] = m
                st.button("Open tool  →", key=f"portfolio_quick_{i}", use_container_width=True, on_click=_open_quick)
    if not projects_home.empty:
        st.markdown("### Recent Projects")
        cols = [c for c in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if c in projects_home.columns]
        st.dataframe(projects_home[cols] if cols else projects_home, use_container_width=True, hide_index=True)
    st.caption("Portfolio cards are navigation shortcuts. Project records and calculations remain in their existing company workspace.")

# -------------------------- DEPARTMENT OVERVIEW --------------------------
elif page == DEPARTMENT_OVERVIEW:
    dept_icon, dept_description = DEPARTMENT_ICONS[department]
    dept_title = department.split(" ", 1)[1]
    section(f"{dept_icon} {dept_title} — Department Dashboard", dept_description)

    projects_dept = pd.DataFrame(st.session_state.get("projects", []))
    boq_dept = pd.DataFrame(st.session_state.get("boq", []))
    expenses_dept = pd.DataFrame(st.session_state.get("expenses", []))
    schedule_dept = pd.DataFrame(st.session_state.get("schedule", []))
    quality_dept = pd.DataFrame(st.session_state.get("quality_logs", []))
    diary_dept = pd.DataFrame(st.session_state.get("daily_diary", []))

    def _sum_col(frame, column):
        return float(pd.to_numeric(frame[column], errors="coerce").fillna(0).sum()) if column in frame.columns else 0.0

    a, b, c, d = st.columns(4)
    a.metric("Projects", len(projects_dept))
    b.metric("BOQ items", len(boq_dept))
    c.metric("BOQ value", money(_sum_col(boq_dept, "Amount (NPR)")))
    d.metric("Expenses", money(_sum_col(expenses_dept, "Amount")))

    st.markdown("### Department workspace")
    st.caption("Choose a module below to open its full working screen. Your existing company workspace and records are retained.")
    modules_here = list(dict.fromkeys(DEPARTMENT_PAGES[department]))
    for start in range(0, len(modules_here), 3):
        cards = st.columns(3, gap="large")
        for col, module in zip(cards, modules_here[start:start+3]):
            with col:
                with st.container(border=True):
                    st.markdown("#### " + escape(module))
                    descriptions = {
                        "Building & House Construction": "Building project quantity and cost planning.",
                        "RCC Calculator": "Preliminary reinforced concrete calculations.",
                        "Material Calculators": "Construction material quantity calculations.",
                        "Drawing Takeoff": "Record drawing measurements and prepare BOQ quantities.",
                        "Road & Highway Estimation": "Road works and highway cost estimation.",
                        "Surveying Tools": "Survey calculations and measurement utilities.",
                        "Drainage & Sewerage": "Drainage and sewerage quantity planning.",
                        "Bridge Estimation": "Bridge and structural work estimation.",
                        "Water Supply Estimation": "Water supply system estimation.",
                        "Irrigation Estimation": "Irrigation work planning and estimation.",
                        "Project Management": "Manage project records and status.",
                        "Project Schedule": "Plan activities and project dates.",
                        "Contractor & Workforce": "Track labour and contractor records.",
                        "Equipment Management": "Manage construction equipment.",
                        "Quality & Safety": "Quality inspections and site safety logs.",
                        "Material Procurement": "Track material purchasing and procurement.",
                        "Expense Management": "Record and review project expenses.",
                        "BOQ Generator": "Prepare bills of quantities and item rates.",
                        "Project Cost Estimator": "Estimate project costs and totals.",
                        "Nepal Rate Library": "Maintain local construction rates.",
                        "Quotation Generator": "Prepare client quotations.",
                        "Tender & Contract": "Track tenders and contract records.",
                        "PDF Reports": "Generate downloadable project reports.",
                        "Advanced Reports": "Review detailed project reporting.",
                        "Dashboard": "Company workspace overview.",
                        "Professional Dashboard": "Project performance and financial intelligence.",
                        "Company Settings": "Manage company details and preferences.",
                        "AI Assistant": "Optional AI-supported engineering explanations.",
                        "Phase 6 Portfolio Control": "Portfolio-wide project and delivery controls.",
                        "Engineering Calculators Pro": "Advanced preliminary engineering calculators.",
                        "Risk & Issue Register": "Track project risks, issues and actions.",
                        "RFI & Technical Queries": "Manage requests for information.",
                        "Variation & Change Orders": "Record scope and contract changes.",
                        "Document Register": "Track project document references and revisions.",
                        "Daily Site Diary": "Record daily site progress and events.",
                    }
                    st.caption(descriptions.get(module, "Open this department tool and manage its records."))
                    st.button("Open module  →", key=f"dept_module_{department}_{module}", use_container_width=True,
                              on_click=open_department_module, args=(module, department))

    st.markdown("### Recent project activity")
    if not projects_dept.empty:
        preferred = [x for x in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if x in projects_dept.columns]
        st.dataframe(projects_dept[preferred] if preferred else projects_dept, use_container_width=True, hide_index=True)
    else:
        st.info("No projects have been added yet. Open Project Management to create your first project.")
    with st.expander("Workspace activity snapshot"):
        st.write(f"Schedule records: {len(schedule_dept)}")
        st.write(f"Quality / safety records: {len(quality_dept)}")
        st.write(f"Site diary records: {len(diary_dept)}")
        st.write(f"BOQ records: {len(boq_dept)}")
    st.button("← Back to main portfolio", key="dept_back_home", on_click=lambda: st.session_state.update({"civilai_department_selector_v2": PORTFOLIO_HOME}))

# ----------------------------- 1 DASHBOARD -----------------------------
elif page=="Professional Dashboard":
    section("Professional Project Intelligence", "Phase 5A • Portfolio overview using existing workspace records. No database migration or new tables are required.")

    projects = pd.DataFrame(st.session_state.get("projects", []))
    boq = pd.DataFrame(st.session_state.get("boq", []))
    expenses = pd.DataFrame(st.session_state.get("expenses", []))

    def _num(series):
        return pd.to_numeric(series, errors="coerce").fillna(0) if series is not None else pd.Series(dtype=float)

    project_count = len(projects)
    budget_total = float(_num(projects["Budget (NPR)"] if "Budget (NPR)" in projects else None).sum())
    boq_total = float(_num(boq["Amount (NPR)"] if "Amount (NPR)" in boq else None).sum())
    expense_total = float(_num(expenses["Amount"] if "Amount" in expenses else None).sum())
    committed_total = boq_total + expense_total
    remaining_budget = budget_total - committed_total

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Active workspace projects", f"{project_count:,}")
    k2.metric("Portfolio budget", money(budget_total))
    k3.metric("BOQ value", money(boq_total))
    k4.metric("Recorded expenses", money(expense_total))

    st.markdown("#### Portfolio financial snapshot")
    f1, f2 = st.columns(2)
    with f1:
        st.metric("Budget less BOQ and recorded expenses", money(remaining_budget),
                  help="Indicative only: BOQ and expenses may overlap and should be reconciled before financial decisions.")
    with f2:
        utilization = (committed_total / budget_total * 100) if budget_total > 0 else 0
        st.metric("Indicative budget utilization", f"{utilization:.1f}%",
                  help="(BOQ total + recorded expenses) / total project budget. Review for double counting.")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Projects by status")
        if not projects.empty and "Status" in projects.columns:
            status_counts = projects["Status"].fillna("Unspecified").astype(str).value_counts()
            st.bar_chart(status_counts)
        else:
            st.info("Project status information will appear after projects are created.")
    with right:
        st.markdown("#### Project budget register")
        if not projects.empty:
            display_cols = [c for c in ["Project", "Type", "Status", "Budget (NPR)", "Target End"] if c in projects.columns]
            if display_cols:
                budget_view = projects[display_cols].copy()
                if "Budget (NPR)" in budget_view:
                    budget_view["Budget (NPR)"] = _num(budget_view["Budget (NPR)"])
                st.dataframe(budget_view, use_container_width=True, hide_index=True)
            else:
                st.dataframe(projects, use_container_width=True, hide_index=True)
        else:
            st.info("No project records are available yet.")

    st.markdown("#### Data quality checks")
    checks = []
    if not projects.empty and "Project" in projects.columns:
        missing_names = int(projects["Project"].fillna("").astype(str).str.strip().eq("").sum())
        checks.append(("Projects with missing names", missing_names))
    if not projects.empty and "Budget (NPR)" in projects.columns:
        invalid_budgets = int((_num(projects["Budget (NPR)"]) < 0).sum())
        checks.append(("Projects with negative budgets", invalid_budgets))
    if not boq.empty and "Quantity" in boq.columns:
        invalid_qty = int((_num(boq["Quantity"]) < 0).sum())
        checks.append(("BOQ lines with negative quantities", invalid_qty))
    if checks:
        qc = pd.DataFrame(checks, columns=["Check", "Records"])
        st.dataframe(qc, use_container_width=True, hide_index=True)
        if any(value > 0 for _, value in checks):
            st.warning("Review the flagged records before issuing estimates or reports.")
        else:
            st.success("Basic data checks passed. This does not verify engineering correctness.")
    else:
        st.info("Add project and BOQ records to enable basic data checks.")

    st.caption("Phase 5A is a management overview, not an accounting system or engineering approval. Verify source records, tax treatment, rate dates and project-specific assumptions before relying on totals.")

elif page=="Dashboard":
    section("Project Dashboard","Overview of your current working session.")
    total_projects=len(st.session_state.projects); boq_total=sum(x.get("Amount (NPR)",0) for x in st.session_state.boq); exp_total=sum(x.get("Amount",0) for x in st.session_state.expenses)
    a,b,c,d=st.columns(4)
    for col,label,val in [(a,"Projects",total_projects),(b,"BOQ Items",len(st.session_state.boq)),(c,"BOQ Value",money(boq_total)),(d,"Recorded Expenses",money(exp_total))]:
        with col: st.markdown(f'<div class="kpi"><small>{label}</small><strong>{val}</strong></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.2,1])
    with left:
        section("Recent Projects")
        if st.session_state.projects: st.dataframe(pd.DataFrame(st.session_state.projects).tail(8),use_container_width=True,hide_index=True)
        else: st.info("Create your first project in Project Management.")
    with right:
        section("Quick Actions")
        for label,target in [("➕ Create Project","Project Management"),("🧾 Add BOQ Item","BOQ Generator"),("🧱 Open Material Calculators","Material Calculators"),("📄 Generate PDF Report","PDF Reports")]:
            if st.button(label,key=f"quick_{target}"): st.session_state["quick_target"]=target; st.rerun()
        if st.session_state.get("quick_target"): st.info("Select **"+st.session_state["quick_target"]+"** from the navigation menu.")

# ----------------------------- 2 PROJECT MANAGEMENT -----------------------------
elif page=="Project Management":
    section("Project Management","Create and track construction projects.")
    with st.form("project_form"):
        c1,c2=st.columns(2); name=c1.text_input("Project name *"); client=c2.text_input("Client / Owner")
        c3,c4=st.columns(2); location=c3.text_input("Location",value="Nepal"); ptype=c4.selectbox("Project type",["Building","Road","Bridge","Water Supply","Drainage","Other"])
        c5,c6=st.columns(2); start=c5.date_input("Start date",date.today()); end=c6.date_input("Target completion",date.today()+timedelta(days=180))
        budget=st.number_input("Estimated budget (NPR)",min_value=0.0,step=10000.0)
        submitted=st.form_submit_button("Save Project")
        if submitted:
            if not name.strip(): st.error("Project name is required.")
            else:
                st.session_state.projects.append({"Project ID":str(uuid.uuid4())[:8],"Project":name,"Client":client,"Location":location,"Type":ptype,"Start":str(start),"Target End":str(end),"Budget (NPR)":budget,"Status":"Planning"}); st.success("Project saved.")
    if st.session_state.projects:
        section("Project Register"); st.dataframe(pd.DataFrame(st.session_state.projects),use_container_width=True,hide_index=True)
        df_download(pd.DataFrame(st.session_state.projects),"projects.csv")

# ----------------------------- 3 BOQ GENERATOR -----------------------------
elif page=="BOQ Generator":
    section("BOQ Generator","Add measured work items and calculate amounts in Nepalese Rupees.")
    projects=["General"]+[p["Project"] for p in st.session_state.projects]
    with st.form("boq_form"):
        c1,c2=st.columns(2); project=c1.selectbox("Project",projects); category=c2.selectbox("Category",["Earthwork","Concrete","Masonry","Steel","Finishing","Roadwork","Water Supply","Drainage","Other"])
        item=st.text_input("Description",placeholder="e.g. RCC M20 in footing"); c3,c4,c5=st.columns(3); unit=c3.selectbox("Unit",["m³","m²","m","kg","tonne","bag","piece","day","L.S."]); qty=c4.number_input("Quantity",min_value=0.0,step=0.1); rate=c5.number_input("Rate (NPR)",min_value=0.0,step=100.0)
        if st.form_submit_button("Add BOQ Item"):
            if item.strip(): add_boq(item,unit,qty,rate,category,project); st.success("BOQ item added.")
            else: st.error("Enter item description.")
    show_boq()

# ----------------------------- 4 COST ESTIMATOR -----------------------------
elif page=="Project Cost Estimator":
    section("Project Cost Estimator","Estimate direct cost, overhead, contingency and VAT. Enter values appropriate to your project.")
    c1,c2=st.columns(2); direct=c1.number_input("Direct construction cost (NPR)",min_value=0.0,value=float(sum(x.get("Amount (NPR)",0) for x in st.session_state.boq)),step=10000.0); overhead=c2.number_input("Overhead (%)",0.0,100.0,10.0)
    c3,c4=st.columns(2); profit=c3.number_input("Contractor profit (%)",0.0,100.0,10.0); contingency=c4.number_input("Contingency (%)",0.0,100.0,5.0)
    vat_on=st.checkbox("Include VAT",value=False); vat=st.number_input("VAT (%)",0.0,100.0,13.0,disabled=not vat_on)
    overhead_amt=direct*overhead/100; profit_amt=(direct+overhead_amt)*profit/100; cont_amt=direct*contingency/100; subtotal=direct+overhead_amt+profit_amt+cont_amt; vat_amt=subtotal*vat/100 if vat_on else 0; total=subtotal+vat_amt
    rows=[("Direct cost",direct),("Overhead",overhead_amt),("Profit",profit_amt),("Contingency",cont_amt),("Subtotal",subtotal),("VAT",vat_amt),("Estimated project total",total)]
    st.dataframe(pd.DataFrame(rows,columns=["Cost component","Amount (NPR)"]),use_container_width=True,hide_index=True); st.metric("Estimated Total",money(total))

# ----------------------------- 5 MATERIAL CALCULATORS -----------------------------
elif page=="Material Calculators":
    section("Material Calculators","Preliminary quantity calculations. Confirm specifications, wastage and local standards before procurement.")
    tab1,tab2,tab3,tab4=st.tabs(["Concrete","Brickwork","Plaster","Excavation"])
    with tab1:
        st.subheader("Concrete material estimate")
        vol=st.number_input("Wet concrete volume (m³)",min_value=0.0,value=1.0,step=.1,key="mc_vol"); ratio=st.selectbox("Mix ratio",["1:1.5:3","1:2:4","1:3:6","1:4:8"],index=1); waste=st.number_input("Wastage (%)",0.0,30.0,2.0,key="mc_waste")
        parts=list(map(float,ratio.split(":"))); dry=vol*1.54*(1+waste/100); total=sum(parts); cement_vol=dry*parts[0]/total; sand=dry*parts[1]/total; agg=dry*parts[2]/total; bags=cement_vol/0.0347
        st.dataframe(pd.DataFrame([("Cement",f"{bags:.2f} bags"),("Sand",f"{sand:.3f} m³"),("Coarse aggregate",f"{agg:.3f} m³")],columns=["Material","Estimated quantity"]),hide_index=True,use_container_width=True)
    with tab2:
        st.subheader("Brickwork estimate")
        length=st.number_input("Wall length (m)",min_value=0.0,value=5.0,key="bw_l"); height=st.number_input("Wall height (m)",min_value=0.0,value=3.0,key="bw_h"); thick=st.selectbox("Wall thickness (m)",[0.10,0.115,0.20,0.23],index=3); brick_factor=st.number_input("Bricks per m³",min_value=1.0,value=500.0); mortar=st.number_input("Mortar fraction (%)",0.0,50.0,25.0)
        masonry=length*height*thick; bricks=masonry*brick_factor; mortar_vol=masonry*mortar/100
        st.metric("Wall volume",f"{masonry:.3f} m³"); st.metric("Bricks (approx.)",f"{bricks:,.0f} pieces"); st.metric("Wet mortar volume",f"{mortar_vol:.3f} m³")
    with tab3:
        st.subheader("Plaster quantity")
        area=st.number_input("Plaster area (m²)",min_value=0.0,value=20.0); thickness=st.number_input("Thickness (mm)",min_value=1.0,value=12.0); pratio=st.selectbox("Cement:sand ratio",["1:3","1:4","1:5","1:6"]); dry_factor=st.number_input("Dry volume factor",1.0,2.0,1.33)
        wet=area*thickness/1000; dryv=wet*dry_factor; p=list(map(float,pratio.split(":"))); st.write(f"Wet mortar: **{wet:.3f} m³** • Cement: **{dryv*p[0]/sum(p)/.0347:.1f} bags** • Sand: **{dryv*p[1]/sum(p):.3f} m³**")
    with tab4:
        st.subheader("Excavation")
        el=st.number_input("Length (m)",min_value=0.0,value=10.0); ew=st.number_input("Width (m)",min_value=0.0,value=1.0); ed=st.number_input("Depth (m)",min_value=0.0,value=1.0); swell=st.number_input("Bulking / swell (%)",0.0,100.0,20.0)
        ev=el*ew*ed; st.metric("In-situ volume",f"{ev:.3f} m³"); st.metric("Loose excavated volume",f"{ev*(1+swell/100):.3f} m³")

# ----------------------------- 6 RATE LIBRARY -----------------------------
elif page=="Nepal Rate Library":
    section("Nepal Rate Library","Editable starter rates only. Replace with the latest approved district, municipal or project rates.")
    rdf=pd.DataFrame(st.session_state.rates); edited=st.data_editor(rdf,num_rows="dynamic",use_container_width=True,key="rate_editor")
    if st.button("Save Rate Library"):
        st.session_state.rates=edited.fillna("").to_dict("records"); st.success("Rates saved for this session.")
    df_download(edited,"nepal_rate_library.csv")

# ----------------------------- 7 PDF REPORTS -----------------------------
elif page=="PDF Reports":
    section("PDF Reports","Generate a PDF report from project and BOQ information.")
    title=st.text_input("Report title",value="CivilAI Nepal BOQ and Cost Report"); note=st.text_area("Report notes",value="Preliminary estimate. Verify quantities, specifications and applicable rates before construction.")
    source=st.selectbox("Report content",["BOQ","Projects","Expenses","Rate Library"])
    mapping={"BOQ":pd.DataFrame(st.session_state.boq),"Projects":pd.DataFrame(st.session_state.projects),"Expenses":pd.DataFrame(st.session_state.expenses),"Rate Library":pd.DataFrame(st.session_state.rates)}
    df=mapping[source]
    if st.button("Generate PDF"):
        data=pdf_bytes(title,[f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",note],df)
        if data: st.download_button("⬇️ Download PDF",data,"civilai_report.pdf","application/pdf")
    if not df.empty: st.dataframe(df,use_container_width=True,hide_index=True)
    else: st.info("No data available for this report yet.")

# ----------------------------- 8 QUOTATION -----------------------------
elif page=="Quotation Generator":
    section("Quotation Generator","Prepare a preliminary client quotation using BOQ values.")
    client=st.text_input("Client name"); project=st.text_input("Project / Work name"); validity=st.number_input("Validity (days)",min_value=1,value=30); discount=st.number_input("Discount (%)",0.0,100.0,0.0); tax=st.number_input("Tax / VAT (%)",0.0,100.0,0.0)
    qdf=pd.DataFrame(st.session_state.boq); base=float(qdf["Amount (NPR)"].sum()) if not qdf.empty else 0; disc=base*discount/100; taxable=base-disc; taxamt=taxable*tax/100; grand=taxable+taxamt
    st.metric("Quotation Total",money(grand)); st.write(f"Client: **{client or '—'}** • Project: **{project or '—'}** • Valid for: **{validity} days**")
    if st.button("Build Quotation PDF"):
        summary=pd.DataFrame([("BOQ subtotal",base),("Discount",-disc),("Taxable amount",taxable),("Tax / VAT",taxamt),("Grand total",grand)],columns=["Description","Amount (NPR)"])
        pdf=pdf_bytes("Quotation",[f"Client: {client}",f"Project: {project}",f"Validity: {validity} days"],qdf if not qdf.empty else summary)
        if pdf: st.download_button("Download Quotation PDF",pdf,"quotation.pdf","application/pdf")

# ----------------------------- 9 DRAWING TAKEOFF -----------------------------
elif page=="Drawing Takeoff":
    section("Advanced Drawing & PDF Quantity Takeoff", "Phase 5B • Upload a drawing, calibrate its scale, record measurements and prepare quantities for BOQ review.")
    st.info("Measurements are manually entered from the displayed drawing. This release does not automatically recognize walls, symbols, dimensions or CAD geometry. Verify scale, page rotation and drawing revision before using quantities.")
    drawing_file = st.file_uploader("Upload architectural / structural / civil drawing", type=["pdf", "png", "jpg", "jpeg", "webp"], key="phase5b_drawing_upload", help="Maximum recommended size: 20 MB. Uploaded files are processed in this session and are not stored as permanent cloud documents.")
    page_number = 1
    if drawing_file is not None:
        raw = drawing_file.getvalue()
        st.caption(f"File: {drawing_file.name} • {len(raw)/1024/1024:.2f} MB")
        if len(raw) > 20*1024*1024:
            st.error("File exceeds 20 MB. Please compress it or upload a smaller page image.")
        elif drawing_file.type == "application/pdf" or drawing_file.name.lower().endswith(".pdf"):
            try:
                import fitz
                pdf_doc = fitz.open(stream=raw, filetype="pdf")
                page_number = st.number_input("PDF page number", min_value=1, max_value=len(pdf_doc), value=1, step=1, key="phase5b_pdf_page")
                pix = pdf_doc[int(page_number)-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5), alpha=False)
                from PIL import Image
                preview = Image.frombytes("RGB", [pix.width,pix.height], pix.samples)
                st.image(preview, caption=f"Preview: {drawing_file.name} — page {page_number}", use_container_width=True)
            except ImportError:
                st.warning("PDF preview needs PyMuPDF. Add `pymupdf` from the supplied requirements file and redeploy. You can still use the manual dimension calculator below.")
            except Exception as exc:
                st.error(f"Could not preview this PDF: {exc}")
        else:
            try:
                from PIL import Image
                preview = Image.open(io.BytesIO(raw)).convert("RGB")
                st.image(preview, caption=drawing_file.name, use_container_width=True)
            except Exception as exc:
                st.error(f"Could not open this image: {exc}")

    st.markdown("#### 1. Calibrate drawing scale")
    st.caption("Measure a known line on the displayed drawing using a pixel ruler / image editor, then enter its pixel length and the real-world length. Use the same displayed page/zoom for subsequent measurements.")
    c1,c2,c3 = st.columns(3)
    with c1: known_px = st.number_input("Known line on screen (pixels)", min_value=0.0, value=100.0, step=1.0, key="p5b_known_px")
    with c2: known_real = st.number_input("Actual known length (metres)", min_value=0.001, value=1.0, step=0.1, key="p5b_known_real")
    with c3: st.metric("Scale", f"{known_px/known_real:.3f} px/m" if known_real>0 else "—")
    scale_ok = known_px > 0 and known_real > 0

    st.markdown("#### 2. Add measured quantities")
    with st.form("phase5b_measurement_form", clear_on_submit=True):
        m1,m2 = st.columns(2)
        with m1:
            item_desc = st.text_input("Description", value="Wall centreline")
            project_name = st.text_input("Project name / reference", value="")
            kind = st.selectbox("Measurement type", ["Length", "Area", "Volume", "Count"])
            source_ref = st.text_input("Drawing reference / grid / floor", value="")
        with m2:
            px_length = st.number_input("Length (pixels)", min_value=0.0, value=0.0, step=1.0, disabled=(kind=="Count"))
            px_width = st.number_input("Width (pixels)", min_value=0.0, value=0.0, step=1.0, disabled=(kind in ["Length","Count"]))
            depth_m = st.number_input("Depth / thickness (metres)", min_value=0.0, value=0.0, step=0.05, disabled=(kind!="Volume"))
            repetitions = st.number_input("Count / repetitions", min_value=1, value=1, step=1)
        note = st.text_input("Notes / assumptions", value="")
        submitted = st.form_submit_button("Calculate and add measurement", type="primary")
    if submitted:
        if not item_desc.strip():
            st.error("Enter a measurement description.")
        elif kind != "Count" and not scale_ok:
            st.error("Enter a valid known pixel length and actual length for calibration.")
        else:
            metres_per_px = known_real/known_px if scale_ok else 0
            length_m = px_length*metres_per_px
            width_m = px_width*metres_per_px
            if kind == "Length": quantity,unit = length_m*int(repetitions),"m"
            elif kind == "Area": quantity,unit = length_m*width_m*int(repetitions),"m²"
            elif kind == "Volume": quantity,unit = length_m*width_m*depth_m*int(repetitions),"m³"
            else: quantity,unit = float(repetitions),"no."
            record = {"Description":item_desc.strip(),"Project":project_name.strip(),"Drawing Reference":source_ref.strip(),"Type":kind,"Pixel Length":px_length,"Pixel Width":px_width,"Scale (px/m)":(known_px/known_real if scale_ok else None),"Depth (m)":depth_m,"Count":int(repetitions),"Quantity":round(quantity,4),"Unit":unit,"Notes":note,"File":drawing_file.name if drawing_file else "Manual entry","Page":int(page_number)}
            st.session_state.drawing_measurements.append(record)
            st.success(f"Added {quantity:,.4f} {unit}. Review the result before using it in a BOQ.")

    if st.session_state.get("drawing_measurements"):
        measurements = pd.DataFrame(st.session_state.drawing_measurements)
        st.markdown("#### 3. Measurement register")
        st.dataframe(measurements, use_container_width=True, hide_index=True)
        selected = st.selectbox("Select a measurement to transfer to BOQ", list(range(len(measurements))), format_func=lambda i: f"{measurements.iloc[i]['Description']} — {measurements.iloc[i]['Quantity']} {measurements.iloc[i]['Unit']}", key="p5b_boq_pick")
        rate_default = 0.0
        if st.button("Add selected verified quantity to BOQ", key="p5b_add_boq"):
            row = measurements.iloc[int(selected)].to_dict()
            rate_default = rate_lookup(row["Description"])
            st.session_state.boq.append({"ID":str(uuid.uuid4())[:8],"Project":row.get("Project",""),"Category":"Drawing Takeoff","Description":row["Description"],"Unit":row["Unit"],"Quantity":float(row["Quantity"]),"Rate (NPR)":float(rate_default),"Amount (NPR)":float(row["Quantity"])*float(rate_default),"Drawing Reference":row.get("Drawing Reference","")})
            st.success("Quantity copied to BOQ. Review and enter the correct rate in BOQ before estimating.")
            st.rerun()
        csv_data = measurements.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download measurement register (Excel-compatible CSV)", csv_data, "civilai_phase5b_drawing_takeoff.csv", "text/csv")
        report = pdf_bytes("Phase 5B Drawing Quantity Takeoff", [f"Project: {selected_company_name}", f"Drawing: {drawing_file.name if drawing_file else 'Manual measurements'}", "All quantities are preliminary and require independent verification."], measurements)
        if report:
            st.download_button("Download drawing takeoff PDF", report, "civilai_phase5b_takeoff.pdf", "application/pdf")
        if st.button("Clear Phase 5B measurement register", key="p5b_clear_measurements"):
            st.session_state.drawing_measurements = []
            st.rerun()
    else:
        st.info("No Phase 5B measurements yet. Upload a drawing, calibrate scale and add your first measurement.")

# ----------------------------- 10 SCHEDULE -----------------------------
elif page=="Project Schedule":
    section("Project Schedule","Basic activity register and planned dates.")
    with st.form("schedule_form"):
        activity=st.text_input("Activity"); responsible=st.text_input("Responsible person"); sdate=st.date_input("Start",date.today()); edate=st.date_input("Finish",date.today()+timedelta(days=7)); progress=st.slider("Progress (%)",0,100,0)
        if st.form_submit_button("Add Activity"):
            if activity.strip(): st.session_state.schedule.append({"Activity":activity,"Responsible":responsible,"Start":str(sdate),"Finish":str(edate),"Duration (days)":(edate-sdate).days+1,"Progress (%)":progress})
    if st.session_state.schedule: st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True,hide_index=True); df_download(pd.DataFrame(st.session_state.schedule),"project_schedule.csv")

# ----------------------------- 11 EXPENSE MANAGEMENT -----------------------------
elif page=="Expense Management":
    section("Expense Management","Record actual project expenditure.")
    with st.form("expense_form"):
        desc=st.text_input("Expense description"); category=st.selectbox("Category",["Material","Labour","Equipment","Transport","Administration","Other"]); amount=st.number_input("Amount (NPR)",min_value=0.0); paid_to=st.text_input("Paid to / Supplier"); edate=st.date_input("Date",date.today())
        if st.form_submit_button("Record Expense"):
            if desc.strip(): st.session_state.expenses.append({"Date":str(edate),"Description":desc,"Category":category,"Paid to":paid_to,"Amount":amount})
    if st.session_state.expenses:
        edf=pd.DataFrame(st.session_state.expenses); st.dataframe(edf,use_container_width=True,hide_index=True); st.metric("Total Expenses",money(edf["Amount"].sum())); df_download(edf,"expenses.csv")

# ----------------------------- 12 COMPANY SETTINGS -----------------------------
elif page=="Company Settings":
    section("Company Settings","Company information used in generated reports.")
    with st.form("company_form"):
        name=st.text_input("Company / Consultant name",st.session_state.company.get("name","")); address=st.text_area("Address",st.session_state.company.get("address","")); phone=st.text_input("Phone",st.session_state.company.get("phone","")); email=st.text_input("Email",st.session_state.company.get("email",""))
        if st.form_submit_button("Save Company Settings"):
            st.session_state.company={"name":name,"address":address,"phone":phone,"email":email}; st.success("Company settings saved for this session.")

# ----------------------------- 13 RCC CALCULATOR -----------------------------
elif page=="RCC Calculator":
    section("RCC Calculator","Preliminary RCC quantity and reinforcement-weight tools. Not a structural design or safety certification.")
    tab1,tab2,tab3=st.tabs(["Beam","Column","Slab"])
    with tab1:
        l=st.number_input("Beam length (m)",min_value=0.0,value=4.0,key="rbl"); b=st.number_input("Beam width (m)",min_value=0.0,value=.23,key="rbb"); h=st.number_input("Beam depth (m)",min_value=0.0,value=.45,key="rbh"); st.metric("Concrete volume",f"{l*b*h:.3f} m³")
    with tab2:
        n=st.number_input("Number of columns",min_value=1,value=4); cb=st.number_input("Column width (m)",min_value=0.0,value=.30); cd=st.number_input("Column depth (m)",min_value=0.0,value=.30); ch=st.number_input("Column height (m)",min_value=0.0,value=3.0); st.metric("Total concrete volume",f"{n*cb*cd*ch:.3f} m³")
    with tab3:
        sl=st.number_input("Slab length (m)",min_value=0.0,value=5.0); sw=st.number_input("Slab width (m)",min_value=0.0,value=4.0); stt=st.number_input("Slab thickness (mm)",min_value=0.0,value=125.0); st.metric("Concrete volume",f"{sl*sw*stt/1000:.3f} m³")
    section("Reinforcement weight calculator")
    dia=st.number_input("Bar diameter (mm)",min_value=1.0,value=12.0); length=st.number_input("Total bar length (m)",min_value=0.0,value=100.0); st.metric("Approx. steel weight",f"{dia*dia/162*length:.2f} kg")
    st.warning("Member sizing, reinforcement design, load combinations, detailing and code compliance must be checked by a qualified structural engineer under the applicable Nepal standards.")

# ----------------------------- 14 ROAD & HIGHWAY -----------------------------
elif page=="Road & Highway Estimation":
    section("Road & Highway Estimation","Preliminary geometric quantities for road works.")
    length=st.number_input("Road length (m)",min_value=0.0,value=1000.0); width=st.number_input("Formation width (m)",min_value=0.0,value=6.0); sub=st.number_input("Sub-base thickness (mm)",min_value=0.0,value=150.0); base=st.number_input("Base thickness (mm)",min_value=0.0,value=150.0); surf=st.number_input("Surfacing thickness (mm)",min_value=0.0,value=50.0)
    vals=[("Sub-base",length*width*sub/1000),("Base course",length*width*base/1000),("Surfacing",length*width*surf/1000),("Road surface area",length*width)]
    st.dataframe(pd.DataFrame(vals,columns=["Work item","Quantity (m³ except area m²)"]),use_container_width=True,hide_index=True)
    st.caption("Does not calculate pavement design, drainage design, earthwork cut/fill balance or traffic loading.")
    if st.button("Add road quantities to BOQ"):
        for item,qty in vals[:3]: add_boq(item,"m³",qty,rate_lookup(item),"Roadwork")
        st.success("Road quantities added using available rate-library matches (zero if no matching rate).")

# ----------------------------- 15 BRIDGE ESTIMATION -----------------------------
elif page=="Bridge Estimation":
    section("Bridge Estimation","Preliminary component quantity worksheet. Engineering design and detailed bridge estimates require drawings and specifications.")
    st.subheader("Deck slab"); dl=st.number_input("Deck length (m)",min_value=0.0,value=20.0); dw=st.number_input("Deck width (m)",min_value=0.0,value=7.5); dt=st.number_input("Deck thickness (m)",min_value=0.0,value=.25)
    st.subheader("Abutments / piers"); count=st.number_input("Number of similar supports",min_value=0,value=2); al=st.number_input("Support length (m)",min_value=0.0,value=7.5); aw=st.number_input("Support width (m)",min_value=0.0,value=1.0); ah=st.number_input("Support height (m)",min_value=0.0,value=4.0)
    deck=dl*dw*dt; supports=count*al*aw*ah; st.metric("Deck concrete",f"{deck:.3f} m³"); st.metric("Support concrete",f"{supports:.3f} m³"); st.metric("Total listed concrete",f"{deck+supports:.3f} m³")
    st.warning("Not a bridge design tool. Hydrology, geotechnical, seismic, scour, load rating, bearings, foundations and code checks are not included.")

# ----------------------------- 16 SURVEYING TOOLS -----------------------------
elif page=="Surveying Tools":
    section("Surveying Tools","Basic field calculations for preliminary checking.")
    tab1,tab2,tab3=st.tabs(["Slope","Coordinates","Levelling"])
    with tab1:
        rise=st.number_input("Vertical rise (m)",value=1.0); run=st.number_input("Horizontal run (m)",min_value=.0001,value=20.0); st.metric("Gradient",f"1 in {run/rise:.2f}" if rise else "Undefined"); st.metric("Slope",f"{rise/run*100:.2f}%"); st.metric("Angle",f"{math.degrees(math.atan(rise/run)):.3f}°")
    with tab2:
        e0=st.number_input("Easting E₀",value=0.0); n0=st.number_input("Northing N₀",value=0.0); dist=st.number_input("Distance",min_value=0.0,value=100.0); bearing=st.number_input("Bearing clockwise from north (degrees)",min_value=0.0,max_value=360.0,value=45.0); rad=math.radians(bearing); st.write(f"E₁ = **{e0+dist*math.sin(rad):.3f}**; N₁ = **{n0+dist*math.cos(rad):.3f}**")
    with tab3:
        bs=st.number_input("Back sight (m)",value=1.5); fs=st.number_input("Fore sight (m)",value=1.2); rl=st.number_input("Known RL (m)",value=100.0); st.metric("New reduced level",f"{rl+bs-fs:.3f} m")

# ----------------------------- 17 WATER SUPPLY -----------------------------
elif page=="Water Supply Estimation":
    section("Water Supply Estimation","Preliminary demand and pipe-volume calculations; verify design criteria with the responsible authority.")
    population=st.number_input("Design population",min_value=0,value=1000); demand=st.number_input("Per capita demand (L/person/day)",min_value=0.0,value=100.0); peak=st.number_input("Peak factor",min_value=1.0,value=2.5); days=st.number_input("Storage duration (days)",min_value=0.0,value=1.0)
    daily=population*demand/1000; peakday=daily*peak; storage=daily*days; st.metric("Average daily demand",f"{daily:.2f} m³/day"); st.metric("Peak demand (factor applied)",f"{peakday:.2f} m³/day"); st.metric("Storage volume",f"{storage:.2f} m³")
    st.subheader("Pipe internal volume"); dia=st.number_input("Internal diameter (mm)",min_value=0.0,value=100.0); plen=st.number_input("Pipe length (m)",min_value=0.0,value=500.0); pv=math.pi*(dia/1000)**2/4*plen; st.metric("Water volume in pipe",f"{pv:.3f} m³")

# ----------------------------- 18 DRAINAGE & SEWERAGE -----------------------------
elif page=="Drainage & Sewerage":
    section("Drainage & Sewerage","Basic runoff and channel flow estimation; not a hydraulic design certification.")
    tab1,tab2=st.tabs(["Rational runoff","Rectangular channel"])
    with tab1:
        area=st.number_input("Catchment area (ha)",min_value=0.0,value=5.0); coeff=st.number_input("Runoff coefficient C",0.0,1.0,.6); intensity=st.number_input("Rainfall intensity (mm/hr)",min_value=0.0,value=75.0); q=.00278*coeff*intensity*area; st.metric("Peak runoff Q",f"{q:.4f} m³/s")
    with tab2:
        width=st.number_input("Channel bottom width (m)",min_value=0.0,value=.5); depth=st.number_input("Flow depth (m)",min_value=0.0,value=.5); slope=st.number_input("Bed slope (m/m)",min_value=0.0,value=.001,format="%.5f"); n=st.number_input("Manning n",min_value=.001,value=.015,format="%.3f"); area2=width*depth; perimeter=width+2*depth; rh=area2/perimeter if perimeter else 0; vel=(1/n)*(rh**(2/3))*math.sqrt(slope) if rh and slope else 0; st.metric("Manning velocity",f"{vel:.3f} m/s"); st.metric("Discharge",f"{area2*vel:.3f} m³/s")
    st.warning("Check freeboard, sediment, self-cleansing velocity, tailwater, flood levels, structural stability and local design standards.")

# ----------------------------- 19 ADVANCED REPORTS -----------------------------
elif page=="Advanced Reports":
    section("Advanced Reports","Combine project, BOQ and expenditure information.")
    boqdf=pd.DataFrame(st.session_state.boq); expdf=pd.DataFrame(st.session_state.expenses); projdf=pd.DataFrame(st.session_state.projects)
    btotal=float(boqdf["Amount (NPR)"].sum()) if not boqdf.empty else 0; etotal=float(expdf["Amount"].sum()) if not expdf.empty else 0
    a,b,c=st.columns(3); a.metric("Project count",len(projdf)); b.metric("BOQ total",money(btotal)); c.metric("Expenses",money(etotal))
    if not expdf.empty:
        st.subheader("Expenses by category"); st.bar_chart(expdf.groupby("Category")["Amount"].sum())
    if not boqdf.empty:
        st.subheader("BOQ by category"); st.bar_chart(boqdf.groupby("Category")["Amount (NPR)"].sum())
    summary=pd.DataFrame([("BOQ value",btotal),("Recorded expenses",etotal),("Difference (BOQ less expenses)",btotal-etotal)],columns=["Indicator","Amount (NPR)"])
    st.dataframe(summary,use_container_width=True,hide_index=True)
    df_download(summary,"advanced_summary.csv")

# ----------------------- BUILDING & HOUSE CONSTRUCTION -----------------------
elif page=="Building & House Construction":
    section("Building & House Construction Department", "Preliminary building quantity takeoff and cost planning. This is not an architectural approval or structural design service.")
    tab1,tab2,tab3=st.tabs(["Room & floor planning", "Wall / plaster quantities", "Building concrete quantities"])
    with tab1:
        st.subheader("Room schedule")
        room_name=st.text_input("Room name", "Bedroom", key="b_room_name")
        room_l=st.number_input("Room length (m)", min_value=0.0, value=4.0, key="b_room_l")
        room_w=st.number_input("Room width (m)", min_value=0.0, value=3.5, key="b_room_w")
        floor_count=st.number_input("Number of similar rooms", min_value=1, value=1, key="b_room_count")
        room_area=room_l*room_w*floor_count
        st.metric("Total floor area", f"{room_area:.2f} m²")
        if st.button("Save room schedule", key="b_save_room"):
            st.session_state.building_items.append({"Type":"Room", "Description":room_name, "Quantity":floor_count, "Unit":"room", "Floor Area (m²)":room_area})
            st.success("Room schedule saved.")
    with tab2:
        wall_len=st.number_input("Total wall length (m)", min_value=0.0, value=30.0, key="b_wall_len")
        wall_h=st.number_input("Wall height (m)", min_value=0.0, value=3.0, key="b_wall_h")
        openings=st.number_input("Total door/window opening area (m²)", min_value=0.0, value=5.0, key="b_openings")
        plaster_sides=st.selectbox("Plaster sides", ["One side", "Both sides"], key="b_plaster_sides")
        gross=wall_len*wall_h*(2 if plaster_sides=="Both sides" else 1)
        net=max(0.0,gross-openings*(2 if plaster_sides=="Both sides" else 1))
        st.metric("Net plaster area", f"{net:.2f} m²")
        thickness=st.number_input("Plaster thickness (mm)", min_value=0.0, value=12.0, key="b_plaster_t")
        st.metric("Approx. wet plaster volume", f"{net*thickness/1000:.3f} m³")
    with tab3:
        st.caption("Enter member dimensions from approved drawings; these are quantity calculations only.")
        footing_n=st.number_input("Number of footings", min_value=0, value=4, key="b_fn")
        fl=st.number_input("Footing length (m)", min_value=0.0, value=1.5, key="b_fl")
        fw=st.number_input("Footing width (m)", min_value=0.0, value=1.5, key="b_fw")
        ft=st.number_input("Footing thickness (m)", min_value=0.0, value=.45, key="b_ft")
        footing_vol=footing_n*fl*fw*ft
        st.metric("Footing concrete volume", f"{footing_vol:.3f} m³")
        st.metric("Footing concrete incl. 5% allowance", f"{footing_vol*1.05:.3f} m³")
    if st.session_state.building_items:
        st.subheader("Saved building schedule")
        st.dataframe(pd.DataFrame(st.session_state.building_items), use_container_width=True, hide_index=True)
    st.warning("Structural sizing, reinforcement design, seismic design, foundation adequacy, fire/egress and municipal code compliance must be completed and checked by qualified professionals.")

# ----------------------- IRRIGATION ESTIMATION -----------------------
elif page=="Irrigation Estimation":
    section("Irrigation & Canal Estimation", "Preliminary quantities for canal lining, excavation and water conveyance.")
    tab1,tab2=st.tabs(["Canal section", "Lining quantities"])
    with tab1:
        canal_len=st.number_input("Canal length (m)", min_value=0.0, value=500.0, key="ir_len")
        bed=st.number_input("Bed width (m)", min_value=0.0, value=1.0, key="ir_bed")
        depth=st.number_input("Water depth (m)", min_value=0.0, value=.8, key="ir_depth")
        side_h=st.number_input("Side slope horizontal:vertical (H:1V)", min_value=0.0, value=1.0, key="ir_side")
        top=bed+2*side_h*depth
        area=(bed+top)*depth/2
        st.metric("Top width", f"{top:.3f} m")
        st.metric("Approx. excavation volume", f"{area*canal_len:.3f} m³")
    with tab2:
        lining_t=st.number_input("Lining thickness (m)", min_value=0.0, value=.075, key="ir_t")
        wetted=bed+2*depth*math.sqrt(1+side_h**2)
        lining_vol=wetted*canal_len*lining_t
        st.metric("Approx. lining concrete volume", f"{lining_vol:.3f} m³")
        if st.button("Add canal lining to BOQ", key="ir_add_boq"):
            add_boq("Canal lining concrete", "m³", lining_vol, rate_lookup("RCC 1:2:4"), "Irrigation")
            st.success("Canal lining quantity added to BOQ. Check rate and specification.")
    st.warning("Hydraulic capacity, sediment, freeboard, seepage, geotechnical stability and authority criteria are not designed by this estimator.")

# ----------------------- CONTRACTOR & WORKFORCE -----------------------
elif page=="Contractor & Workforce":
    section("Contractor & Workforce Management", "Register contractors, subcontractors and labour teams for the selected company workspace.")
    with st.form("workforce_form"):
        person=st.text_input("Worker / contractor / subcontractor name")
        trade=st.selectbox("Trade / role", ["Mason", "Carpenter", "Steel fixer", "Electrician", "Plumber", "Operator", "Site engineer", "Subcontractor", "Other"])
        workers=st.number_input("Number of persons", min_value=1, value=1)
        daily_rate=st.number_input("Daily rate (NPR/person)", min_value=0.0, value=1500.0)
        contact=st.text_input("Contact (optional)")
        if st.form_submit_button("Save workforce record"):
            if person.strip():
                st.session_state.workforce.append({"Name":person.strip(),"Trade":trade,"Persons":int(workers),"Daily Rate (NPR)":daily_rate,"Contact":contact})
                st.success("Workforce record saved.")
            else: st.error("Enter a name.")
    if st.session_state.workforce: st.dataframe(pd.DataFrame(st.session_state.workforce), use_container_width=True, hide_index=True)

# ----------------------- EQUIPMENT MANAGEMENT -----------------------
elif page=="Equipment Management":
    section("Equipment & Machinery Management", "Track equipment availability, hire rates and operating hours.")
    with st.form("equipment_form"):
        eq_name=st.text_input("Equipment name", "Excavator")
        eq_id=st.text_input("Equipment ID / plate (optional)")
        eq_qty=st.number_input("Quantity", min_value=1, value=1)
        eq_rate=st.number_input("Hire rate (NPR/hour)", min_value=0.0, value=4500.0)
        eq_hours=st.number_input("Planned hours", min_value=0.0, value=8.0)
        if st.form_submit_button("Save equipment"):
            st.session_state.equipment.append({"Equipment":eq_name,"ID":eq_id,"Quantity":int(eq_qty),"Rate (NPR/hour)":eq_rate,"Planned Hours":eq_hours,"Estimated Cost (NPR)":eq_qty*eq_rate*eq_hours})
            st.success("Equipment record saved.")
    if st.session_state.equipment: st.dataframe(pd.DataFrame(st.session_state.equipment), use_container_width=True, hide_index=True)

# ----------------------- MATERIAL PROCUREMENT -----------------------
elif page=="Material Procurement":
    section("Material Procurement & Inventory", "Record material requests, suppliers, quantities and purchase values.")
    with st.form("procurement_form"):
        mat=st.text_input("Material name", "Cement")
        supplier=st.text_input("Supplier")
        qty=st.number_input("Quantity", min_value=0.0, value=100.0)
        unit=st.text_input("Unit", "bag")
        unit_rate=st.number_input("Unit rate (NPR)", min_value=0.0, value=900.0)
        status=st.selectbox("Status", ["Requested", "Quoted", "Ordered", "Received", "Paid"])
        if st.form_submit_button("Save procurement record"):
            st.session_state.procurement.append({"Material":mat,"Supplier":supplier,"Quantity":qty,"Unit":unit,"Rate (NPR)":unit_rate,"Total (NPR)":qty*unit_rate,"Status":status})
            st.success("Procurement record saved.")
    if st.session_state.procurement: st.dataframe(pd.DataFrame(st.session_state.procurement), use_container_width=True, hide_index=True)

# ----------------------- QUALITY & SAFETY -----------------------
elif page=="Quality & Safety":
    section("Quality Control & Site Safety", "Maintain inspection and safety observation logs. This is a recordkeeping aid, not a substitute for a project-specific QA/QC or HSE plan.")
    t1,t2=st.tabs(["Quality inspection", "Safety observation"])
    with t1:
        with st.form("quality_form"):
            qdate=st.date_input("Inspection date", date.today())
            activity=st.text_input("Activity / work item")
            location=st.text_input("Location / chainage / floor")
            result=st.selectbox("Inspection result", ["Accepted", "Accepted with comments", "Rejected / rework required", "Pending test"])
            remarks=st.text_area("Remarks / test reference")
            if st.form_submit_button("Save quality log"):
                st.session_state.quality_logs.append({"Date":str(qdate),"Activity":activity,"Location":location,"Result":result,"Remarks":remarks})
                st.success("Quality log saved.")
        if st.session_state.quality_logs: st.dataframe(pd.DataFrame(st.session_state.quality_logs), use_container_width=True, hide_index=True)
    with t2:
        with st.form("safety_form"):
            sdate=st.date_input("Observation date", date.today(), key="safety_date")
            hazard=st.text_input("Hazard / observation")
            risk=st.selectbox("Risk level", ["Low", "Medium", "High", "Critical"])
            action=st.text_area("Corrective action / responsible person")
            if st.form_submit_button("Save safety observation"):
                st.session_state.safety_logs.append({"Date":str(sdate),"Hazard":hazard,"Risk":risk,"Action":action})
                st.success("Safety observation saved.")
        if st.session_state.safety_logs: st.dataframe(pd.DataFrame(st.session_state.safety_logs), use_container_width=True, hide_index=True)

# ----------------------- TENDER & CONTRACT -----------------------
elif page=="Tender & Contract":
    section("Tender & Contract Management", "Prepare a simple tender register and track submission / award status.")
    with st.form("tender_form"):
        tender_name=st.text_input("Tender / contract title")
        client=st.text_input("Client / employer")
        reference=st.text_input("Tender reference number")
        bid_amount=st.number_input("Bid amount (NPR)", min_value=0.0, value=0.0)
        deadline=st.date_input("Submission / milestone date", date.today())
        tender_status=st.selectbox("Status", ["Preparing", "Submitted", "Under evaluation", "Awarded", "Not awarded", "On hold"])
        if st.form_submit_button("Save tender record"):
            st.session_state.tender_records.append({"Tender":tender_name,"Client":client,"Reference":reference,"Bid Amount (NPR)":bid_amount,"Date":str(deadline),"Status":tender_status})
            st.success("Tender record saved.")
    if st.session_state.tender_records: st.dataframe(pd.DataFrame(st.session_state.tender_records), use_container_width=True, hide_index=True)

# ----------------------------- AI ASSISTANT -----------------------------
elif page=="AI Assistant":
    section("AI Civil Engineering Assistant","Optional AI support. Add API credits and configure OPENAI_API_KEY in Streamlit Secrets to enable live answers.")
    st.info("The AI service is optional. All non-AI modules remain available without API credits.")
    prompt=st.text_area("Ask a civil engineering question",placeholder="Example: Explain the material calculation for 10 m³ of 1:2:4 concrete.",height=130)
    if st.button("Ask AI"):
        try:
            api_key=st.secrets.get("OPENAI_API_KEY","")
        except Exception:
            api_key=""
        if not api_key: st.warning("OPENAI_API_KEY is not configured in Streamlit Secrets.")
        elif not prompt.strip(): st.warning("Please enter a question.")
        else:
            try:
                from openai import OpenAI
                client=OpenAI(api_key=api_key)
                with st.spinner("Generating response..."):
                    response=client.chat.completions.create(model="gpt-4o-mini",messages=[{"role":"system","content":"You are a helpful civil engineering education assistant. Explain assumptions and calculations step by step. Use Nepal context where relevant. Do not certify structural safety, replace licensed engineering review, or invent code clauses. State when current local standards must be verified."},{"role":"user","content":prompt}],temperature=.2)
                st.markdown(response.choices[0].message.content)
            except Exception as e: st.error(f"AI request failed: {e}. Check API key, billing and model access.")

# ----------------------------- PHASE 5C / 5D / PHASE 6 MODULES -----------------------------
elif page == "Engineering Calculators Pro":
    section("Engineering Calculators Pro", "Phase 5C • Preliminary quantity calculations. Confirm design assumptions and applicable Nepal standards before construction.")
    calc_tab1, calc_tab2, calc_tab3 = st.tabs(["Concrete & materials", "Reinforcement steel", "Earthwork"])
    with calc_tab1:
        st.markdown("#### Concrete volume and material estimate")
        c1,c2,c3=st.columns(3)
        length=c1.number_input("Length (m)",min_value=0.0,value=5.0,key="p6_conc_l")
        width=c2.number_input("Width (m)",min_value=0.0,value=3.0,key="p6_conc_w")
        depth=c3.number_input("Depth / thickness (m)",min_value=0.0,value=0.15,key="p6_conc_d")
        waste=st.number_input("Wastage (%)",min_value=0.0,max_value=30.0,value=3.0,key="p6_conc_waste")
        wet=length*width*depth
        dry=wet*(1+waste/100)*1.54
        st.metric("Wet concrete volume",f"{wet:,.3f} m³")
        st.metric("Estimated dry volume incl. wastage",f"{dry:,.3f} m³")
        st.caption("Material split depends on the selected mix design. Do not treat nominal ratios as a substitute for a specified mix design or laboratory-approved design mix.")
        ratio=st.selectbox("Illustrative nominal mix ratio (cement : sand : aggregate)",["1:2:4","1:1.5:3","1:3:6"],key="p6_mix")
        a,b,c=map(float,ratio.split(':')); total=a+b+c
        cement_bags=dry*a/total*1440/50
        sand=dry*b/total
        aggregate=dry*c/total
        st.write({"Cement (approx. 50 kg bags)":round(cement_bags,2),"Sand (m³, loose-volume approximation)":round(sand,3),"Aggregate (m³, loose-volume approximation)":round(aggregate,3)})
    with calc_tab2:
        st.markdown("#### Reinforcement bar theoretical weight")
        dia=st.number_input("Bar diameter (mm)",min_value=4.0,max_value=50.0,value=12.0,key="p6_bar_d")
        bar_length=st.number_input("Total bar length (m)",min_value=0.0,value=100.0,key="p6_bar_l")
        bars=st.number_input("Number of bars / repetitions",min_value=1,value=1,key="p6_bar_n")
        unit_weight=dia*dia/162.0
        total_weight=unit_weight*bar_length*bars
        st.metric("Theoretical unit weight",f"{unit_weight:.3f} kg/m")
        st.metric("Total theoretical weight",f"{total_weight:,.2f} kg")
        st.caption("Formula: d²/162 kg/m. Actual procurement quantities must account for bar schedule, bends, laps, hooks, wastage and approved drawings.")
    with calc_tab3:
        st.markdown("#### Average end-area earthwork estimate")
        a1,a2,a3=st.columns(3)
        area1=a1.number_input("End area 1 (m²)",min_value=0.0,value=2.0,key="p6_ea1")
        area2=a2.number_input("End area 2 (m²)",min_value=0.0,value=3.0,key="p6_ea2")
        distance=a3.number_input("Distance between sections (m)",min_value=0.0,value=20.0,key="p6_ed")
        earth=(area1+area2)*0.5*distance
        st.metric("Estimated earthwork volume",f"{earth:,.3f} m³")
        st.caption("Average end-area method; use additional cross-sections and approved measurement rules where terrain changes materially.")
    if st.button("Save calculation summary to workspace",key="p6_save_calc"):
        st.session_state.engineering_calculations.append({"Date":str(date.today()),"Concrete wet volume (m3)":round(locals().get('wet',0),3),"Rebar weight (kg)":round(locals().get('total_weight',0),2),"Earthwork (m3)":round(locals().get('earth',0),3)})
        st.success("Calculation summary saved to this company workspace.")

elif page == "Risk & Issue Register":
    section("Risk & Issue Register", "Phase 5D • Record, assign and monitor project risks and issues. This is an operational register, not an automated safety certification.")
    with st.form("p6_risk_form"):
        cols=st.columns(2)
        risk_title=cols[0].text_input("Risk / issue title")
        project=cols[1].text_input("Project")
        description=st.text_area("Description / potential impact")
        cols=st.columns(3)
        likelihood=cols[0].selectbox("Likelihood",["Low","Medium","High"])
        impact=cols[1].selectbox("Impact",["Low","Medium","High"])
        status=cols[2].selectbox("Status",["Open","Mitigating","Monitoring","Closed"])
        owner=st.text_input("Responsible person")
        mitigation=st.text_area("Mitigation / corrective action")
        submitted=st.form_submit_button("Add risk / issue")
    if submitted:
        if risk_title.strip():
            st.session_state.risk_register.append({"Date":str(date.today()),"Title":risk_title.strip(),"Project":project,"Description":description,"Likelihood":likelihood,"Impact":impact,"Status":status,"Owner":owner,"Mitigation":mitigation})
            st.success("Risk / issue added.")
        else: st.warning("Enter a risk or issue title.")
    if st.session_state.risk_register:
        rdf=pd.DataFrame(st.session_state.risk_register); st.dataframe(rdf,use_container_width=True,hide_index=True); df_download(rdf,"civilai_risk_register.csv")
        if st.button("Export risk register PDF",key="p6_risk_pdf"):
            report=pdf_bytes("Risk and Issue Register",[f"Company: {selected_company_name}",f"Generated: {date.today()}"],rdf)
            if report: st.download_button("Download risk register PDF",report,"civilai_risk_register.pdf","application/pdf")

elif page == "RFI & Technical Queries":
    section("RFI & Technical Queries", "Phase 5D • Track requests for information, design clarifications and technical responses.")
    with st.form("p6_rfi_form"):
        title=st.text_input("RFI subject")
        project=st.text_input("Project")
        drawing=st.text_input("Drawing / specification reference")
        raised_by=st.text_input("Raised by")
        due=st.date_input("Response required by",value=date.today()+timedelta(days=7))
        question=st.text_area("Technical query")
        response=st.text_area("Response / instruction (if received)")
        state=st.selectbox("Status",["Draft","Submitted","Under review","Responded","Closed"])
        ok=st.form_submit_button("Save RFI")
    if ok:
        if title.strip() and question.strip():
            st.session_state.rfi_register.append({"RFI":f"RFI-{len(st.session_state.rfi_register)+1:04d}","Subject":title,"Project":project,"Reference":drawing,"Raised By":raised_by,"Due":str(due),"Query":question,"Response":response,"Status":state,"Created":str(date.today())})
            st.success("RFI saved.")
        else: st.warning("Subject and technical query are required.")
    if st.session_state.rfi_register:
        qdf=pd.DataFrame(st.session_state.rfi_register); st.dataframe(qdf,use_container_width=True,hide_index=True); df_download(qdf,"civilai_rfi_register.csv")

elif page == "Variation & Change Orders":
    section("Variation & Change Orders", "Phase 5D • Maintain a record of proposed changes and their cost/time effects. Approval must follow the contract and employer procedures.")
    with st.form("p6_vo_form"):
        subject=st.text_input("Change / variation description")
        project=st.text_input("Project")
        reference=st.text_input("Instruction / drawing reference")
        amount=st.number_input("Estimated cost impact (NPR)",value=0.0)
        days=st.number_input("Estimated time impact (days)",value=0,min_value=-3650,max_value=3650)
        reason=st.text_area("Reason and scope")
        state=st.selectbox("Approval status",["Proposed","Under review","Approved","Rejected","Implemented"])
        ok=st.form_submit_button("Add change order")
    if ok:
        if subject.strip():
            st.session_state.variation_orders.append({"VO":f"VO-{len(st.session_state.variation_orders)+1:04d}","Date":str(date.today()),"Project":project,"Description":subject,"Reference":reference,"Cost Impact (NPR)":amount,"Time Impact (days)":days,"Reason":reason,"Status":state})
            st.success("Change order recorded.")
        else: st.warning("Enter a change description.")
    if st.session_state.variation_orders:
        vdf=pd.DataFrame(st.session_state.variation_orders); st.dataframe(vdf,use_container_width=True,hide_index=True); st.metric("Total proposed cost impact",money(pd.to_numeric(vdf["Cost Impact (NPR)"],errors="coerce").fillna(0).sum())); df_download(vdf,"civilai_variations.csv")

elif page == "Document Register":
    section("Document Register", "Phase 5D • Track drawing, specification, method statement and correspondence revisions. Files themselves are not uploaded to permanent cloud storage in this release.")
    with st.form("p6_doc_form"):
        name=st.text_input("Document title")
        dtype=st.selectbox("Document type",["Drawing","Specification","Method Statement","Inspection Request","Correspondence","Other"])
        ref=st.text_input("Document number / reference")
        revision=st.text_input("Revision",value="A")
        project=st.text_input("Project")
        status=st.selectbox("Status",["Draft","For Review","Approved","Superseded","Rejected"])
        remarks=st.text_area("Remarks")
        ok=st.form_submit_button("Add document record")
    if ok:
        if name.strip() and ref.strip():
            st.session_state.document_register.append({"Title":name,"Type":dtype,"Reference":ref,"Revision":revision,"Project":project,"Status":status,"Remarks":remarks,"Registered":str(date.today())})
            st.success("Document record added.")
        else: st.warning("Document title and reference are required.")
    if st.session_state.document_register:
        ddf=pd.DataFrame(st.session_state.document_register); st.dataframe(ddf,use_container_width=True,hide_index=True); df_download(ddf,"civilai_document_register.csv")

elif page == "Daily Site Diary":
    section("Daily Site Diary", "Phase 6 • Record daily progress, labour, equipment, weather and site instructions.")
    with st.form("p6_diary_form"):
        project=st.text_input("Project")
        work_date=st.date_input("Work date",value=date.today())
        weather=st.selectbox("Weather",["Clear","Cloudy","Rain","Heavy rain","Other"])
        workers=st.number_input("Workers on site",min_value=0,value=0)
        equipment_note=st.text_input("Equipment deployed")
        progress=st.text_area("Work completed / progress")
        constraints=st.text_area("Delays, constraints or safety observations")
        instructions=st.text_area("Site instructions / visitors")
        ok=st.form_submit_button("Save daily site diary")
    if ok:
        if project.strip() and progress.strip():
            st.session_state.daily_site_diary.append({"Date":str(work_date),"Project":project,"Weather":weather,"Workers":workers,"Equipment":equipment_note,"Progress":progress,"Constraints":constraints,"Instructions":instructions})
            st.success("Daily diary saved.")
        else: st.warning("Project and progress description are required.")
    if st.session_state.daily_site_diary:
        sdf=pd.DataFrame(st.session_state.daily_site_diary); st.dataframe(sdf,use_container_width=True,hide_index=True); df_download(sdf,"civilai_daily_site_diary.csv")

elif page == "Phase 6 Portfolio Control":
    section("Phase 6 Portfolio Control", "Combined portfolio dashboard • Uses the records in the selected company workspace.")
    projects=pd.DataFrame(st.session_state.projects); boq=pd.DataFrame(st.session_state.boq); expenses=pd.DataFrame(st.session_state.expenses)
    risks=pd.DataFrame(st.session_state.risk_register); rfis=pd.DataFrame(st.session_state.rfi_register); variations=pd.DataFrame(st.session_state.variation_orders); diaries=pd.DataFrame(st.session_state.daily_site_diary)
    def nsum(df,col):
        return float(pd.to_numeric(df[col],errors="coerce").fillna(0).sum()) if col in df else 0.0
    pbudget=nsum(projects,"Budget (NPR)"); btotal=nsum(boq,"Amount (NPR)"); etotal=nsum(expenses,"Amount")
    k=st.columns(4); k[0].metric("Projects",len(projects)); k[1].metric("Portfolio budget",money(pbudget)); k[2].metric("BOQ total",money(btotal)); k[3].metric("Expenses",money(etotal))
    k=st.columns(4); k[0].metric("Open risks / issues",sum(1 for x in st.session_state.risk_register if x.get("Status")!="Closed")); k[1].metric("Open RFIs",sum(1 for x in st.session_state.rfi_register if x.get("Status") not in ["Closed","Responded"])); k[2].metric("Change orders",len(variations)); k[3].metric("Daily site records",len(diaries))
    if not projects.empty: st.markdown("#### Project portfolio"); st.dataframe(projects,use_container_width=True,hide_index=True)
    if not risks.empty: st.markdown("#### Risk summary"); st.dataframe(risks,use_container_width=True,hide_index=True)
    if not diaries.empty: st.markdown("#### Recent site diary"); st.dataframe(diaries.tail(10),use_container_width=True,hide_index=True)
    st.info("Financial indicators are summaries of recorded data only. They are not certified valuations, forecasts or contractual payment certificates.")

# Save the complete workspace to Supabase on each app run. RLS enforces company membership.
try:
    workspace_payload = {k: st.session_state.get(k) for k in workspace_keys}
    supabase.table("civilai_workspaces").upsert({
        "company_id": st.session_state.civilai_company_id,
        "workspace_data": workspace_payload,
        "updated_by": user_id,
        "updated_at": datetime.utcnow().isoformat()
    }, on_conflict="company_id").execute()
    st.session_state.cloud_save_status = "Saved to cloud"
except Exception as cloud_exc:
    st.session_state.cloud_save_status = f"Cloud save issue: {cloud_exc}"
    st.warning(f"Your current changes may not have reached the cloud. Please check your connection and database policies. Details: {cloud_exc}")

# ----------------------------- FOOTER / DATA -----------------------------
st.markdown("---")
st.caption("CivilAI Nepal Professional Edition — Combined Phase 5C + 5D + 6 • Department-based construction platform • Supabase cloud workspace enabled • Preliminary engineering and project-management support. Verify all rates, quantities, designs and statutory requirements with qualified professionals and the relevant Nepal authority.")
with st.sidebar.expander("Workspace data"):
    st.caption('Workspace data is synchronized with your selected Supabase company workspace. Keep downloading backups periodically.')
    export={k:st.session_state[k] for k in ["projects","boq","expenses","quotes","company","rates","schedule","drawings","drawing_measurements","water_items","drain_items","building_items","irrigation_items","workforce","equipment","procurement","quality_logs","safety_logs","tender_records","risk_register","rfi_register","variation_orders","document_register","daily_site_diary","engineering_calculations"]}
    st.download_button("Download workspace backup (JSON)",json.dumps(export,indent=2,default=str),"civilai_workspace_backup.json","application/json")
    uploaded=st.file_uploader("Restore workspace backup",type=["json"])
    if uploaded is not None and st.button("Restore backup"):
        try:
            data=json.load(uploaded)
            for k in export:
                if k in data: st.session_state[k]=data[k]
            st.success("Workspace restored for this session."); st.rerun()
        except Exception as e: st.error(f"Invalid backup file: {e}")
