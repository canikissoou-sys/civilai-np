import streamlit as st
import pandas as pd
import json, io, uuid, math
from datetime import date, datetime, timedelta
from html import escape

st.set_page_config(page_title="CivilAI Nepal Professional Edition — Phase 5", page_icon="🏗️", layout="wide", initial_sidebar_state="expanded")
APP_RELEASE = "CivilAI Nepal Professional Edition — Phase 5B"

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
        "procurement": [], "quality_logs": [], "safety_logs": [], "tender_records": []
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init_state()

# Load the selected company's persistent workspace after defaults are initialized.
workspace_keys = ["projects", "boq", "expenses", "quotes", "company", "rates", "schedule", "drawings", "drawing_measurements", "water_items", "drain_items", "building_items", "irrigation_items", "workforce", "equipment", "procurement", "quality_logs", "safety_logs", "tender_records"]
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
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.units import mm
        buf=io.BytesIO(); 
