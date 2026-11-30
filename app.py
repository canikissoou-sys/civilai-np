import streamlit as st
import pandas as pd
import json, io, uuid, math
from datetime import date, datetime, timedelta
from html import escape

st.set_page_config(page_title="CivilAI Nepal", page_icon="🏗️", layout="wide", initial_sidebar_state="expanded")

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
        "schedule": [], "drawings": [], "water_items": [], "drain_items": []
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init_state()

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
        buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm)
        styles=getSampleStyleSheet(); story=[Paragraph(escape(st.session_state.company.get("name","CivilAI Nepal")),styles['Title']),Paragraph(escape(title),styles['Heading2']),Spacer(1,8)]
        for p in paragraphs: story.append(Paragraph(escape(str(p)),styles['BodyText'])); story.append(Spacer(1,5))
        if table_df is not None and len(table_df):
            data=[list(map(str,table_df.columns))]+table_df.astype(str).values.tolist()
            t=Table(data,repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1769aa')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.grey),('FONTSIZE',(0,0),(-1,-1),7),('VALIGN',(0,0),(-1,-1),'TOP')]))
            story.append(t)
        doc.build(story); return buf.getvalue()
    except Exception as e:
        st.error(f"PDF generation failed: {e}. Check requirements.txt includes reportlab."); return None

def rate_lookup(item):
    for r in st.session_state.rates:
        if r["Item"].lower()==item.lower(): return float(r["Rate"])
    return 0.0

def section(title, help_text=None):
    st.markdown(f'<h3 class="section">{escape(title)}</h3>',unsafe_allow_html=True)
    if help_text: st.caption(help_text)

# ----------------------------- SIDEBAR ---------------------------------
MODULES=["Dashboard","Project Management","BOQ Generator","Project Cost Estimator","Material Calculators","Nepal Rate Library","PDF Reports","Quotation Generator","Drawing Takeoff","Project Schedule","Expense Management","Company Settings","RCC Calculator","Road & Highway Estimation","Bridge Estimation","Surveying Tools","Water Supply Estimation","Drainage & Sewerage","Advanced Reports","AI Assistant"]
st.sidebar.markdown("# 🏗️ CivilAI Nepal")
st.sidebar.caption("Civil engineering planning & estimation suite")
page=st.sidebar.radio("NAVIGATION",MODULES,index=0)
st.sidebar.markdown("---")
st.sidebar.caption("Version 4C • Local session workspace")

st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Integrated Civil Engineering • Estimation • Project Management • Reporting</p></div>',unsafe_allow_html=True)

# ----------------------------- 1 DASHBOARD -----------------------------
if page=="Dashboard":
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
    section("Drawing Takeoff","Enter dimensions measured from drawings. This tool does not automatically interpret CAD/PDF drawings.")
    with st.form("takeoff"):
        desc=st.text_input("Takeoff item",value="Wall area"); measure=st.selectbox("Measurement type",["Length","Area","Volume"]); x=st.number_input("Length / dimension 1",min_value=0.0,value=5.0); y=st.number_input("Width / dimension 2",min_value=0.0,value=3.0); z=st.number_input("Height / dimension 3",min_value=0.0,value=0.2); count=st.number_input("Number / repetitions",min_value=1,value=1,step=1)
        if st.form_submit_button("Calculate Takeoff"):
            val=x if measure=="Length" else x*y if measure=="Area" else x*y*z
            st.session_state.drawings.append({"Description":desc,"Type":measure,"Dimensions":f"{x} × {y} × {z}","Count":count,"Quantity":val*count,"Unit":{"Length":"m","Area":"m²","Volume":"m³"}[measure]})
    if st.session_state.drawings: st.dataframe(pd.DataFrame(st.session_state.drawings),use_container_width=True,hide_index=True); df_download(pd.DataFrame(st.session_state.drawings),"drawing_takeoff.csv")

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

# ----------------------------- FOOTER / DATA -----------------------------
st.markdown("---")
st.caption("CivilAI Nepal • Preliminary engineering and project-management support. Verify all rates, quantities, designs and statutory requirements with qualified professionals and the relevant Nepal authority.")
with st.sidebar.expander("Workspace data"):
    st.caption("Current records are held in Streamlit session state. They are not yet stored in a permanent cloud database.")
    export={k:st.session_state[k] for k in ["projects","boq","expenses","quotes","company","rates","schedule","drawings","water_items","drain_items"]}
    st.download_button("Download workspace backup (JSON)",json.dumps(export,indent=2,default=str),"civilai_workspace_backup.json","application/json")
    uploaded=st.file_uploader("Restore workspace backup",type=["json"])
    if uploaded is not None and st.button("Restore backup"):
        try:
            data=json.load(uploaded)
            for k in export:
                if k in data: st.session_state[k]=data[k]
            st.success("Workspace restored for this session."); st.rerun()
        except Exception as e: st.error(f"Invalid backup file: {e}")
