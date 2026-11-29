import streamlit as st
import pandas as pd
import json, io, uuid
from datetime import date, datetime, timedelta
from html import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import mm

st.set_page_config(page_title="CivilAI Nepal", page_icon="🏗️", layout="wide")

# ---------------- THEME ----------------
st.markdown("""
<style>
:root { --navy:#10243A; --blue:#1769AA; --cyan:#00A6A6; --gold:#F2B544; }
.stApp {background:linear-gradient(135deg,#f4f8fc 0%,#eef4f8 55%,#f8fbfd 100%);}
[data-testid="stHeader"] {background:rgba(255,255,255,.86);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#10243A,#173D5C); color:white;}
[data-testid="stSidebar"] * {color:white;}
h1,h2,h3 {color:#102f4b;}
.hero {background:linear-gradient(110deg,#10243A,#1769AA 62%,#00A6A6);padding:24px 28px;border-radius:18px;color:white;margin-bottom:18px;box-shadow:0 8px 24px #173d5c22;}
.hero h1 {color:white;margin:0;font-size:2.1rem;}
.hero p {color:#eaf6ff;margin:6px 0 0 0;}
.kpi {background:white;border:1px solid #dce7f0;border-left:5px solid #00A6A6;border-radius:13px;padding:14px 16px;box-shadow:0 4px 14px #173d5c0d;}
.kpi small {color:#60758a;font-weight:600;}
.kpi strong {display:block;color:#102f4b;font-size:1.45rem;margin-top:4px;}
div.stButton > button {background:linear-gradient(90deg,#1769AA,#00A6A6);color:white;border:0;border-radius:9px;font-weight:650;}
div.stButton > button:hover {background:linear-gradient(90deg,#124f83,#008888);color:white;}
.stDownloadButton button {background:#e6f3f8;color:#123b59;border:1px solid #b7d7e6;border-radius:9px;}
div[data-testid="stMetric"] {background:white;border:1px solid #dce7f0;padding:12px;border-radius:12px;}
div[data-testid="stTabs"] button {font-weight:650;}
.note {background:#fff7e5;border-left:4px solid #F2B544;padding:10px 14px;border-radius:8px;color:#654a12;}
.good {background:#e8f7f3;border-left:4px solid #00A68A;padding:10px 14px;border-radius:8px;}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA + HELPERS ----------------
def init():
    defaults = {
        "projects": [], "boq": [], "expenses": [], "schedule": [],
        "rates": {
            "Earth excavation": 450, "Filling and compaction": 650,
            "Sub-base (per m3)": 3200, "Base course (per m3)": 4200,
            "Bituminous works (per m2)": 1250, "PCC (per m3)": 12500,
            "RCC (per m3)": 16500, "Reinforcement (per kg)": 145,
            "Formwork (per m2)": 1100, "Brick masonry (per m3)": 14500,
            "Stone masonry (per m3)": 11500, "Drain concrete (per m3)": 15500,
            "Gabion (per m3)": 8500, "Pipe culvert (per m)": 6500,
            "Painting (per m2)": 250, "Labour allowance": 0
        },
        "company": {"name":"CivilAI Nepal","address":"Nepal","phone":"","email":"","vat":"","currency":"NPR"}
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init()

def n(x):
    try: return max(0.0, float(x))
    except: return 0.0

def money(x):
    return f"NPR {float(x):,.2f}"

def df_download(df, filename, label="⬇️ Download CSV"):
    st.download_button(label, df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv", key=f"dl_{filename}")

def pdf_bytes(title, rows, subtitle="Preliminary estimate"):
    buff = io.BytesIO()
    doc = SimpleDocTemplate(buff, pagesize=landscape(A4), rightMargin=14*mm,leftMargin=14*mm,topMargin=14*mm,bottomMargin=14*mm)
    styles=getSampleStyleSheet()
    story=[Paragraph(escape(st.session_state.company.get("name","CivilAI Nepal")),styles["Title"]),
           Paragraph(escape(title),styles["Heading2"]),
           Paragraph(escape(subtitle),styles["Normal"]),Spacer(1,8)]
    data=[["SN","Description","Unit","Quantity","Rate (NPR)","Amount (NPR)"]]
    for i,r in enumerate(rows,1):
        data.append([str(i),str(r.get("description","")),str(r.get("unit","")),f'{n(r.get("quantity",0)):,.3f}',f'{n(r.get("rate",0)):,.2f}',f'{n(r.get("amount",0)):,.2f}'])
    if len(data)==1: data.append(["-","No items","","","",""])
    t=Table(data,repeatRows=1,colWidths=[12*mm,100*mm,20*mm,25*mm,32*mm,35*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#123B59")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("GRID",(0,0),(-1,-1),.4,colors.HexColor("#cbd8e2")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf5fa")]),
        ("ALIGN",(3,1),(-1,-1),"RIGHT"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("FONTSIZE",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)
    ]))
    story.append(t)
    doc.build(story)
    return buff.getvalue()

def add_boq_row(desc,unit,qty,rate,source="Manual"):
    st.session_state.boq.append({"description":desc,"unit":unit,"quantity":n(qty),"rate":n(rate),"amount":n(qty)*n(rate),"source":source})

def show_estimate(rows, prefix):
    df=pd.DataFrame(rows)
    if df.empty:
        st.info("No calculated items yet.")
        return
    df["amount"]=df["quantity"]*df["rate"]
    direct=float(df["amount"].sum())
    c1,c2,c3=st.columns(3)
    with c1: st.metric("Direct cost",money(direct))
    with c2: overhead=st.number_input("Overhead (%)",0.0,50.0,5.0,.5,key=f"{prefix}_oh")
    with c3: contingency=st.number_input("Contingency (%)",0.0,30.0,3.0,.5,key=f"{prefix}_cont")
    base=direct*(1+overhead/100+contingency/100)
    vat=st.number_input("VAT (%)",0.0,30.0,13.0,.5,key=f"{prefix}_vat")
    total=base*(1+vat/100)
    st.metric("Estimated total including VAT",money(total))
    st.dataframe(df, use_container_width=True, hide_index=True)
    df_download(df,f"{prefix}_estimate.csv")
    st.download_button("📄 Download PDF report",pdf_bytes(prefix.title()+" Estimate",df.to_dict("records")),
                       file_name=f"{prefix}_estimate.pdf",mime="application/pdf",key=f"{prefix}_pdf")
    return df

def header():
    st.markdown('<div class="hero"><h1>🏗️ CivilAI Nepal</h1><p>Professional civil engineering workspace • BOQ • Cost estimation • Road & bridge quantities</p></div>',unsafe_allow_html=True)
header()

with st.sidebar:
    st.markdown("## 🏗️ CivilAI Nepal")
    st.caption("Engineering • Estimation • Reporting")
    st.markdown("---")
    st.markdown("**Project workspace**")
    project_names=[p["name"] for p in st.session_state.projects]
    selected=st.selectbox("Active project",["General / Unassigned"]+project_names,key="active_project")
    st.markdown("---")
    st.caption("Phase 4B • Build 2026")
    st.caption("Core calculations work without paid AI credits.")

tabs=st.tabs([
"📊 Dashboard","📁 Projects","📋 BOQ","💰 Cost Estimator","🧱 Materials",
"🇳🇵 Nepal Rates","📄 PDF Reports","🧾 Quotation","📐 Drawing Takeoff",
"📅 Schedule","💳 Expenses","⚙️ Company","🏢 RCC Screening",
"🛣️ Road & Highway","🌉 Bridge Estimator"
])

# 1 DASHBOARD
with tabs[0]:
    st.subheader("Project overview")
    total_boq=sum(n(x.get("quantity",0))*n(x.get("rate",0)) for x in st.session_state.boq)
    exp=sum(n(x.get("amount",0)) for x in st.session_state.expenses)
    a,b,c,d=st.columns(4)
    for col,label,val in [(a,"Projects",len(st.session_state.projects)),(b,"BOQ items",len(st.session_state.boq)),(c,"BOQ value",money(total_boq)),(d,"Recorded expenses",money(exp))]:
        with col: st.markdown(f'<div class="kpi"><small>{label}</small><strong>{val}</strong></div>',unsafe_allow_html=True)
    st.markdown("### Modules")
    st.write("Use the tabs above to manage projects, prepare BOQs, calculate quantities, estimate costs and generate reports.")
    st.markdown('<div class="note">Engineering calculations are preliminary estimating aids. Verify drawings, specifications, site conditions, applicable Nepal standards and current market rates before use.</div>',unsafe_allow_html=True)
    if st.session_state.projects:
        st.dataframe(pd.DataFrame(st.session_state.projects),use_container_width=True,hide_index=True)

# 2 PROJECTS
with tabs[1]:
    st.subheader("Project register")
    with st.form("project_form"):
        x1,x2=st.columns(2)
        pname=x1.text_input("Project name")
        client=x2.text_input("Client / employer")
        location=x1.text_input("Location",placeholder="District, Province")
        ptype=x2.selectbox("Project type",["Building","Road","Bridge","Water supply","Drainage","Other"])
        start=x1.date_input("Start date",date.today())
        end=x2.date_input("Target completion",date.today()+timedelta(days=180))
        budget=st.number_input("Budget (NPR)",0.0, value=0.0, step=100000.0)
        if st.form_submit_button("➕ Add project"):
            if pname.strip():
                st.session_state.projects.append({"id":str(uuid.uuid4())[:8],"name":pname.strip(),"client":client,"location":location,"type":ptype,"start":str(start),"target":str(end),"budget":budget})
                st.success("Project added.")
            else: st.warning("Enter a project name.")
    if st.session_state.projects:
        st.dataframe(pd.DataFrame(st.session_state.projects),use_container_width=True,hide_index=True)
        pid=st.selectbox("Select project to remove",options=[p["id"] for p in st.session_state.projects],format_func=lambda v: next(p["name"] for p in st.session_state.projects if p["id"]==v))
        if st.button("🗑️ Delete selected project"):
            st.session_state.projects=[p for p in st.session_state.projects if p["id"]!=pid]
            st.rerun()

# 3 BOQ
with tabs[2]:
    st.subheader("Bill of Quantities")
    with st.form("boq_form"):
        a,b,c=st.columns([3,1,1])
        desc=a.text_input("Item description")
        unit=b.selectbox("Unit",["m","m2","m3","kg","ton","No.","LS","day"])
        qty=c.number_input("Quantity",0.0,step=0.1)
        rate=st.number_input("Rate (NPR)",0.0,step=10.0)
        if st.form_submit_button("Add BOQ item"):
            if desc.strip(): add_boq_row(desc,unit,qty,rate)
    if st.session_state.boq:
        bdf=pd.DataFrame(st.session_state.boq)
        edited=st.data_editor(bdf,use_container_width=True,num_rows="dynamic",key="boq_editor")
        if st.button("Save BOQ edits"):
            st.session_state.boq=edited.fillna(0).to_dict("records")
            for r in st.session_state.boq: r["amount"]=n(r.get("quantity"))*n(r.get("rate"))
            st.success("BOQ updated.")
        st.metric("BOQ subtotal",money(sum(n(r.get("quantity"))*n(r.get("rate")) for r in st.session_state.boq)))
        df_download(pd.DataFrame(st.session_state.boq),"civilai_boq.csv")
        if st.button("Clear all BOQ items"):
            st.session_state.boq=[]; st.rerun()
    else: st.info("Add BOQ items or send quantities from an estimator.")

# 4 COST ESTIMATOR
with tabs[3]:
    st.subheader("General project cost estimator")
    st.caption("Enter quantities and select editable rates from the Nepal Rates tab.")
    options=list(st.session_state.rates.keys())
    with st.form("general_est"):
        item=st.selectbox("Work item",options)
        unit=st.selectbox("Unit",["m","m2","m3","kg","ton","No.","LS"])
        qty=st.number_input("Quantity",0.0,step=0.1)
        rate=st.number_input("Rate (NPR)",0.0,value=float(st.session_state.rates[item]),step=10.0)
        submit=st.form_submit_button("Calculate estimate")
        if submit:
            st.session_state.setdefault("general_estimates",[])
            st.session_state.general_estimates.append({"description":item,"unit":unit,"quantity":qty,"rate":rate,"amount":qty*rate})
    if st.session_state.get("general_estimates"):
        show_estimate(st.session_state.general_estimates,"general")

# 5 MATERIALS
with tabs[4]:
    st.subheader("Material quantity calculators")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### Concrete volume")
        L=st.number_input("Length (m)",0.0,step=.1,key="mat_l")
        W=st.number_input("Width (m)",0.0,step=.1,key="mat_w")
        D=st.number_input("Depth / height (m)",0.0,step=.1,key="mat_d")
        waste=st.number_input("Wastage (%)",0.0,20.0,5.0,key="mat_waste")
        vol=L*W*D
        st.metric("Concrete incl. wastage",f"{vol*(1+waste/100):,.3f} m³")
    with c2:
        st.markdown("#### Brickwork volume")
        bl=st.number_input("Wall length (m)",0.0,step=.1,key="brick_l")
        bh=st.number_input("Wall height (m)",0.0,step=.1,key="brick_h")
        bt=st.number_input("Wall thickness (m)",0.0,step=.01,key="brick_t")
        opening=st.number_input("Opening deduction (m³)",0.0,key="brick_open")
        bv=max(0,bl*bh*bt-opening)
        st.metric("Net brickwork",f"{bv:,.3f} m³")
    st.markdown('<div class="note">Concrete and masonry material consumption depends on mix design, block/brick size, mortar joints, compaction and wastage. Use approved specifications.</div>',unsafe_allow_html=True)

# 6 RATES
with tabs[5]:
    st.subheader("Editable Nepal reference rates")
    st.warning("Illustrative starter rates only — not official, tender-approved or live market prices.")
    rdf=pd.DataFrame([{"Work item":k,"Rate (NPR)":v} for k,v in st.session_state.rates.items()])
    edit=st.data_editor(rdf,use_container_width=True,num_rows="dynamic",key="rates_editor")
    if st.button("Save rate schedule"):
        st.session_state.rates={str(r["Work item"]):n(r["Rate (NPR)"]) for _,r in edit.iterrows() if str(r["Work item"]).strip()}
        st.success("Rates saved for this session.")

# 7 REPORTS
with tabs[6]:
    st.subheader("Reports and data backup")
    if st.session_state.boq:
        rows=[]
        for r in st.session_state.boq:
            q=n(r.get("quantity")); rate=n(r.get("rate"))
            rows.append({**r,"amount":q*rate})
        st.download_button("📄 Download BOQ PDF",pdf_bytes("Project BOQ",rows),file_name="civilai_boq_report.pdf",mime="application/pdf",key="report_boq_pdf")
        df_download(pd.DataFrame(rows),"project_boq_report.csv")
    backup={k:st.session_state.get(k) for k in ["projects","boq","expenses","schedule","rates","company"]}
    st.download_button("🗂️ Download complete JSON backup",json.dumps(backup,indent=2,default=str).encode(),file_name="civilai_nepal_backup.json",mime="application/json",key="backup_json")
    uploaded=st.file_uploader("Restore a CivilAI JSON backup",type=["json"])
    if uploaded and st.button("Restore backup"):
        try:
            data=json.load(uploaded)
            for key in backup:
                if key in data: st.session_state[key]=data[key]
            st.success("Backup restored. Please review all data.")
            st.rerun()
        except Exception as e: st.error(f"Could not restore: {e}")

# 8 QUOTATION
with tabs[7]:
    st.subheader("Quotation builder")
    qclient=st.text_input("Quotation to / client",key="q_client")
    qref=st.text_input("Quotation reference",value=f"CAN-{date.today():%Y%m%d}",key="q_ref")
    if st.session_state.boq:
        qdf=pd.DataFrame(st.session_state.boq).copy()
        qdf["amount"]=qdf["quantity"].apply(n)*qdf["rate"].apply(n)
        st.dataframe(qdf,use_container_width=True,hide_index=True)
        st.metric("Quotation subtotal",money(qdf.amount.sum()))
        rows=qdf.to_dict("records")
        st.download_button("Download quotation PDF",pdf_bytes(f"Quotation {qref} — {qclient}",rows,"Subject to final scope, specifications and agreed terms."),file_name="civilai_quotation.pdf",mime="application/pdf",key="quotation_pdf")
    else: st.info("Add items in the BOQ tab to prepare a quotation.")

# 9 DRAWING TAKEOFF
with tabs[8]:
    st.subheader("Drawing quantity takeoff")
    st.caption("PDF text extraction is provided as a reference. Dimensions must be checked manually against the drawing scale and revision.")
    drawing=st.file_uploader("Upload drawing PDF",type=["pdf"],key="drawing_pdf")
    if drawing:
        try:
            from pypdf import PdfReader
            reader=PdfReader(drawing)
            text_out="\n".join((p.extract_text() or "") for p in reader.pages)
            st.write(f"Pages: {len(reader.pages)}")
            st.text_area("Extracted text (if available)",text_out,height=180)
        except Exception as e: st.error(f"PDF reading issue: {e}")
    with st.form("takeoff_form"):
        td=st.text_input("Takeoff description")
        tu=st.selectbox("Unit",["m","m2","m3","No.","kg"])
        tl=st.number_input("Length (m)",0.0,key="to_l")
        tw=st.number_input("Width (m)",0.0,key="to_w")
        th=st.number_input("Height/depth (m)",0.0,key="to_h")
        tq=st.number_input("Manual quantity override (0 = calculate)",0.0,key="to_q")
        if st.form_submit_button("Add takeoff to BOQ"):
            calc=tq if tq>0 else (tl if tu=="m" else tl*tw if tu=="m2" else tl*tw*th if tu=="m3" else 0)
            if td.strip() and calc>0: add_boq_row(td,tu,calc,0,"Drawing takeoff")
            else: st.warning("Enter a description and a positive quantity/dimension.")

# 10 SCHEDULE
with tabs[9]:
    st.subheader("Project activity schedule")
    with st.form("schedule_form"):
        task=st.text_input("Activity")
        responsible=st.text_input("Responsible person")
        sd=st.date_input("Start",date.today(),key="sched_start")
        ed=st.date_input("Finish",date.today()+timedelta(days=7),key="sched_end")
        status=st.selectbox("Status",["Not started","In progress","Completed","Delayed"])
        if st.form_submit_button("Add activity"):
            if task.strip(): st.session_state.schedule.append({"activity":task,"responsible":responsible,"start":str(sd),"finish":str(ed),"status":status})
    if st.session_state.schedule: st.dataframe(pd.DataFrame(st.session_state.schedule),use_container_width=True,hide_index=True)

# 11 EXPENSES
with tabs[10]:
    st.subheader("Expense tracking")
    with st.form("expense_form"):
        edate=st.date_input("Expense date",date.today())
        category=st.selectbox("Category",["Materials","Labour","Equipment","Transport","Fuel","Subcontract","Other"])
        detail=st.text_input("Description")
        amount=st.number_input("Amount (NPR)",0.0,step=100.0)
        if st.form_submit_button("Record expense"):
            if amount>0: st.session_state.expenses.append({"date":str(edate),"category":category,"description":detail,"amount":amount})
    if st.session_state.expenses:
        edf=pd.DataFrame(st.session_state.expenses)
        st.dataframe(edf,use_container_width=True,hide_index=True)
        st.metric("Total expenses",money(edf.amount.sum()))
        df_download(edf,"civilai_expenses.csv")

# 12 COMPANY
with tabs[11]:
    st.subheader("Company profile and branding")
    co=st.session_state.company
    co["name"]=st.text_input("Company name",co.get("name",""))
    co["address"]=st.text_area("Address",co.get("address",""))
    c1,c2=st.columns(2)
    co["phone"]=c1.text_input("Phone",co.get("phone",""))
    co["email"]=c2.text_input("Email",co.get("email",""))
    co["vat"]=st.text_input("PAN / VAT number",co.get("vat",""))
    logo=st.file_uploader("Company logo (PNG/JPG)",type=["png","jpg","jpeg"])
    if logo: st.image(logo,width=150)
    st.info("Company settings and uploaded logo are held in the current app session. Download JSON backups regularly.")

# 13 RCC SCREENING
with tabs[12]:
    st.subheader("RCC preliminary action / stress screening")
    st.markdown('<div class="note">This is not structural design. No reinforcement design, seismic detailing, deflection, shear-capacity, anchorage, slenderness or code-compliance checks are performed.</div>',unsafe_allow_html=True)
    mode=st.selectbox("Member",["Simply supported beam — UDL","Simply supported beam — midspan point load","Column — gross axial stress","One-way slab strip — UDL"])
    if mode.startswith("Simply supported"):
        span=st.number_input("Span (m)",0.1,100.0,4.0,key="rcc_span")
        if "UDL" in mode:
            load=st.number_input("Factored/service line load (kN/m)",0.0,step=1.0,key="rcc_udl")
            V=load*span/2; M=load*span**2/8
        else:
            load=st.number_input("Point load at midspan (kN)",0.0,step=1.0,key="rcc_point")
            V=load/2; M=load*span/4
        x,y=st.columns(2); x.metric("Maximum support shear",f"{V:,.2f} kN"); y.metric("Maximum moment",f"{M:,.2f} kN·m")
    elif mode=="Column — gross axial stress":
        P=st.number_input("Axial load (kN)",0.0,key="col_p")
        bx=st.number_input("Column width (mm)",1.0,value=300.0,key="col_b")
        by=st.number_input("Column depth (mm)",1.0,value=300.0,key="col_d")
        st.metric("Gross average axial stress",f"{P*1000/(bx*by):,.3f} N/mm²")
    else:
        span=st.number_input("Slab span (m)",0.1,30.0,3.5,key="slab_span")
        width=st.number_input("Strip width (m)",0.1,5.0,1.0,key="slab_width")
        load=st.number_input("Area load (kN/m²)",0.0,key="slab_load")
        w=load*width
        st.metric("Maximum moment",f"{w*span**2/8:,.2f} kN·m")
        st.metric("Maximum shear",f"{w*span/2:,.2f} kN")

# 14 ROAD / HIGHWAY
with tabs[13]:
    st.subheader("🛣️ Road and highway quantity estimator")
    st.markdown("Calculate common preliminary quantities for earthworks, pavement layers, drains, gabions and culverts.")
    road_mode=st.selectbox("Road work module",["Earthwork — average end area","Pavement layers","Side drain — trapezoidal section","Gabion protection","Pipe culvert"])
    road_rows=[]
    if road_mode=="Earthwork — average end area":
        st.markdown("#### Cut / fill volume")
        c1,c2,c3=st.columns(3)
        chain=c1.number_input("Section interval (m)",0.0,step=1.0,key="re_int")
        a1=c2.number_input("Area at section 1 (m²)",0.0,key="re_a1")
        a2=c3.number_input("Area at section 2 (m²)",0.0,key="re_a2")
        vol=chain*(a1+a2)/2
        st.metric("Average end-area volume",f"{vol:,.3f} m³")
        kind=st.selectbox("Work type",["Earth excavation","Filling and compaction"])
        rate=st.number_input("Rate (NPR/m³)",0.0,value=float(st.session_state.rates.get(kind,0)),key="re_rate")
        road_rows=[{"description":kind,"unit":"m³","quantity":vol,"rate":rate,"amount":vol*rate}]
        st.caption("For long routes, calculate each consecutive pair of cross-sections and sum the volumes. Apply prismoidal correction where required.")
    elif road_mode=="Pavement layers":
        length=st.number_input("Road length (m)",0.0,step=10.0,key="rp_len")
        width=st.number_input("Carriageway width (m)",0.0,step=.5,key="rp_wid")
        layer=st.selectbox("Layer",["Granular sub-base","Base course","Bituminous layer","PCC pavement"])
        thick=st.number_input("Compacted thickness (mm)",0.0,step=10.0,key="rp_th")
        area=length*width
        quantity=area*thick/1000 if layer!="Bituminous layer" else area
        unit="m³" if layer!="Bituminous layer" else "m²"
        default_rate=st.session_state.rates.get("Sub-base (per m3)" if layer=="Granular sub-base" else "Base course (per m3)" if layer=="Base course" else "Bituminous works (per m2)" if layer=="Bituminous layer" else "PCC (per m3)",0)
        rate=st.number_input(f"Rate (NPR/{unit})",0.0,value=float(default_rate),key="rp_rate")
        st.metric("Layer quantity",f"{quantity:,.3f} {unit}")
        road_rows=[{"description":layer,"unit":unit,"quantity":quantity,"rate":rate,"amount":quantity*rate}]
    elif road_mode=="Side drain — trapezoidal section":
        length=st.number_input("Drain length (m)",0.0,key="rd_len")
        bottom=st.number_input("Bottom width (m)",0.0,key="rd_b")
        depth=st.number_input("Depth (m)",0.0,key="rd_d")
        side=st.number_input("Horizontal side slope (H:1V)",0.0,key="rd_s")
        thickness=st.number_input("Concrete/masonry thickness (m)",0.0,key="rd_t")
        section=depth*(bottom+side*depth)
        excavation=section*length
        wetted=(bottom+2*(depth*(1+side**2)**0.5))*length
        st.metric("Excavation volume (approx.)",f"{excavation:,.3f} m³")
        st.metric("Approx. internal lining area",f"{wetted:,.3f} m²")
        rate=st.number_input("Excavation rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("Earth excavation",450)),key="rd_rate")
        road_rows=[{"description":"Drain excavation","unit":"m³","quantity":excavation,"rate":rate,"amount":excavation*rate}]
        if thickness>0:
            lining= wetted*thickness
            st.metric("Approx. lining concrete volume",f"{lining:,.3f} m³")
            lr=st.number_input("Lining rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("Drain concrete (per m3)",15500)),key="rd_lrate")
            road_rows.append({"description":"Drain lining","unit":"m³","quantity":lining,"rate":lr,"amount":lining*lr})
    elif road_mode=="Gabion protection":
        length=st.number_input("Gabion length (m)",0.0,key="rg_l")
        height=st.number_input("Gabion height (m)",0.0,key="rg_h")
        thickness=st.number_input("Gabion thickness (m)",0.0,key="rg_t")
        q=length*height*thickness
        rate=st.number_input("Gabion rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("Gabion (per m3)",8500)),key="rg_rate")
        st.metric("Gabion volume",f"{q:,.3f} m³")
        road_rows=[{"description":"Gabion protection","unit":"m³","quantity":q,"rate":rate,"amount":q*rate}]
    else:
        count=st.number_input("Number of pipes",0,step=1,key="rc_n")
        length=st.number_input("Length per pipe (m)",0.0,key="rc_l")
        dia=st.number_input("Pipe diameter (mm)",0.0,key="rc_d")
        total_len=count*length
        rate=st.number_input("Supply and installation rate (NPR/m)",0.0,value=float(st.session_state.rates.get("Pipe culvert (per m)",6500)),key="rc_rate")
        st.metric("Total pipe length",f"{total_len:,.2f} m")
        st.caption(f"Nominal diameter entered: {dia:,.0f} mm. Bedding, headwalls, excavation and backfill should be measured separately.")
        road_rows=[{"description":f"Pipe culvert Ø{dia:g} mm","unit":"m","quantity":total_len,"rate":rate,"amount":total_len*rate}]
    if road_rows:
        show_estimate(road_rows,"road")
        if st.button("➕ Add road quantities to main BOQ"):
            for r in road_rows: add_boq_row(r["description"],r["unit"],r["quantity"],r["rate"],"Road estimator")
            st.success("Road items added to BOQ.")

# 15 BRIDGE
with tabs[14]:
    st.subheader("🌉 Bridge quantity and cost estimator")
    st.markdown("Prepare a preliminary quantity schedule for bridge components. Enter dimensions from approved drawings.")
    bridge_mode=st.selectbox("Bridge component",["Deck slab","Rectangular girder / beam","Abutment or pier wall","Pile foundation","Wing wall","Manual component quantity"])
    bridge_rows=[]
    if bridge_mode=="Deck slab":
        span=st.number_input("Deck length / span (m)",0.0,key="bd_l")
        width=st.number_input("Deck width (m)",0.0,key="bd_w")
        thick=st.number_input("Slab thickness (mm)",0.0,key="bd_t")
        count=st.number_input("Number of deck slabs",1,step=1,key="bd_n")
        q=span*width*thick/1000*count
        rate=st.number_input("RCC rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("RCC (per m3)",16500)),key="bd_rate")
        st.metric("Deck slab concrete",f"{q:,.3f} m³")
        bridge_rows=[{"description":"Bridge deck slab RCC","unit":"m³","quantity":q,"rate":rate,"amount":q*rate}]
    elif bridge_mode=="Rectangular girder / beam":
        length=st.number_input("Girder length (m)",0.0,key="bg_l")
        b=st.number_input("Girder width (m)",0.0,key="bg_b")
        h=st.number_input("Girder depth (m)",0.0,key="bg_h")
        count=st.number_input("Number of girders",1,step=1,key="bg_n")
        q=length*b*h*count
        rate=st.number_input("RCC rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("RCC (per m3)",16500)),key="bg_rate")
        st.metric("Girder concrete",f"{q:,.3f} m³")
        bridge_rows=[{"description":"Bridge girder RCC","unit":"m³","quantity":q,"rate":rate,"amount":q*rate}]
    elif bridge_mode in ["Abutment or pier wall","Wing wall"]:
        length=st.number_input("Wall length (m)",0.0,key="bw_l")
        height=st.number_input("Wall height (m)",0.0,key="bw_h")
        thickness=st.number_input("Average wall thickness (m)",0.0,key="bw_t")
        count=st.number_input("Number of walls",1,step=1,key="bw_n")
        q=length*height*thickness*count
        rate=st.number_input("Concrete / masonry rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("RCC (per m3)",16500)),key="bw_rate")
        st.metric("Wall volume",f"{q:,.3f} m³")
        bridge_rows=[{"description":bridge_mode,"unit":"m³","quantity":q,"rate":rate,"amount":q*rate}]
    elif bridge_mode=="Pile foundation":
        count=st.number_input("Number of piles",0,step=1,key="bp_n")
        dia=st.number_input("Pile diameter (mm)",0.0,key="bp_d")
        length=st.number_input("Pile length (m)",0.0,key="bp_l")
        q=count*3.141592653589793*(dia/2000)**2*length
        rate=st.number_input("Pile concrete rate (NPR/m³)",0.0,value=float(st.session_state.rates.get("RCC (per m3)",16500)),key="bp_rate")
        st.metric("Pile concrete volume",f"{q:,.3f} m³")
        bridge_rows=[{"description":f"Bored pile Ø{dia:g} mm","unit":"m³","quantity":q,"rate":rate,"amount":q*rate}]
        st.caption("Does not calculate reinforcement cage, drilling spoil, casing, bentonite, testing or pile capacity.")
    else:
        desc=st.text_input("Component description",key="bm_desc")
        unit=st.selectbox("Unit",["m","m²","m³","kg","No.","LS"],key="bm_unit")
        q=st.number_input("Quantity",0.0,key="bm_q")
        rate=st.number_input("Rate (NPR/unit)",0.0,key="bm_rate")
        bridge_rows=[{"description":desc or "Bridge component","unit":unit,"quantity":q,"rate":rate,"amount":q*rate}]
    if bridge_rows:
        show_estimate(bridge_rows,"bridge")
        if st.button("➕ Add bridge quantities to main BOQ"):
            for r in bridge_rows: add_boq_row(r["description"],r["unit"],r["quantity"],r["rate"],"Bridge estimator")
            st.success("Bridge items added to BOQ.")
    st.markdown('<div class="note">Bridge estimation does not verify structural capacity, seismic performance, hydraulics, scour, bearings, expansion joints, fatigue, foundations or code compliance. A qualified bridge engineer must design and verify these elements.</div>',unsafe_allow_html=True)

st.markdown("---")
st.caption("© CivilAI Nepal • Preliminary estimating software • Always verify quantities, rates, specifications and engineering design before tender or construction.")
