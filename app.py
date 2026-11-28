import streamlit as st
import pandas as pd
import json
import io
import uuid
from datetime import datetime, date, timedelta
from html import escape
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

# =========================================================
# CIVILAI NEPAL - PHASE 4A (INTEGRATED)
# Preserves Phase 3 modules and adds preliminary RCC tools.
# =========================================================

st.set_page_config(page_title="CivilAI Nepal", page_icon="🏗️", layout="wide")

st.markdown("""
<style>
.main {background-color:#f7f9fc;}
.block-container {padding-top:1.3rem; padding-bottom:2rem;}
.hero {background:linear-gradient(120deg,#12345a,#176b87);padding:22px;border-radius:12px;color:white;margin-bottom:15px;}
.hero h1 {color:white;margin:0;font-size:32px;}
.hero p {color:#e7f2fa;margin:5px 0 0 0;}
div[data-testid="stMetric"] {background:white;padding:13px;border:1px solid #e4eaf0;border-radius:10px;}
</style>
""", unsafe_allow_html=True)

DEFAULT_RATES = [
    {"Material":"Cement","Unit":"bag","Rate":900.0},
    {"Material":"Sand","Unit":"m3","Rate":2500.0},
    {"Material":"Aggregate","Unit":"m3","Rate":2800.0},
    {"Material":"Reinforcement Steel","Unit":"kg","Rate":110.0},
    {"Material":"Bricks","Unit":"piece","Rate":18.0},
    {"Material":"Water","Unit":"m3","Rate":100.0},
    {"Material":"Mason","Unit":"day","Rate":1800.0},
    {"Material":"Helper","Unit":"day","Rate":1200.0},
    {"Material":"Carpenter","Unit":"day","Rate":2000.0},
    {"Material":"Bar Bender","Unit":"day","Rate":1800.0},
    {"Material":"Excavator","Unit":"hour","Rate":4500.0},
    {"Material":"Transport","Unit":"trip","Rate":5000.0},
]
DEFAULT_BOQ = [
    {"Item No.":1,"Description":"Earthwork excavation","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0,"Amount (NPR)":0.0},
    {"Item No.":2,"Description":"PCC work","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0,"Amount (NPR)":0.0},
    {"Item No.":3,"Description":"RCC work","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0,"Amount (NPR)":0.0},
    {"Item No.":4,"Description":"Brick masonry","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0,"Amount (NPR)":0.0},
]
DEFAULT_ACTIVITIES = [
    {"Activity":"Site clearance","Start Date":date.today().isoformat(),"Duration (days)":3,"Progress (%)":0},
    {"Activity":"Excavation","Start Date":date.today().isoformat(),"Duration (days)":7,"Progress (%)":0},
    {"Activity":"Foundation","Start Date":(date.today()+timedelta(days=7)).isoformat(),"Duration (days)":14,"Progress (%)":0},
]
DEFAULT_EXPENSES = [
    {"Date":date.today().isoformat(),"Category":"Material","Description":"Example entry - edit or delete","Quantity":0.0,"Unit":"item","Rate (NPR)":0.0,"Amount (NPR)":0.0,"Paid To":""}
]

def new_project(name="New Construction Project"):
    pid = str(uuid.uuid4())[:8]
    return {"id":pid,"name":name,"client":"","location":"","engineer":"","date":date.today().isoformat(),
            "description":"","overhead":5.0,"contingency":3.0,"vat":13.0,
            "boq":[x.copy() for x in DEFAULT_BOQ],"activities":[x.copy() for x in DEFAULT_ACTIVITIES],
            "expenses":[x.copy() for x in DEFAULT_EXPENSES],"takeoff":[]}

if "projects" not in st.session_state:
    p = new_project("My First Project")
    st.session_state.projects = {p["id"]:p}
    st.session_state.active_project = p["id"]
if "rates" not in st.session_state:
    st.session_state.rates = [x.copy() for x in DEFAULT_RATES]
if "company" not in st.session_state:
    st.session_state.company = {"name":"CivilAI Nepal","address":"Nepal","phone":"","email":"","pan":"",
        "registration":"","engineer":"","quotation_prefix":"CAN","quotation_number":1}
if "quotation_terms" not in st.session_state:
    st.session_state.quotation_terms = ("1. This quotation is based on the quantities and rates shown.\n"
        "2. Actual site conditions may affect the final cost.\n"
        "3. Payment terms shall be agreed between the parties.\n"
        "4. All measurements should be verified before execution.")
if "company_logo" not in st.session_state:
    st.session_state.company_logo = None

projects = st.session_state.projects
if not projects:
    p = new_project()
    projects[p["id"]] = p
    st.session_state.active_project = p["id"]
if st.session_state.get("active_project") not in projects:
    st.session_state.active_project = list(projects.keys())[0]
active_id = st.session_state.active_project
project = projects[active_id]

def money(value):
    try: return f"NPR {float(value):,.2f}"
    except Exception: return "NPR 0.00"

def numeric_column(df, name):
    df[name] = pd.to_numeric(df[name], errors="coerce").fillna(0)
    return df

def clean_boq(data):
    cols = ["Item No.","Description","Unit","Quantity","Rate (NPR)","Amount (NPR)"]
    df = pd.DataFrame(data)
    for c in cols:
        if c not in df.columns: df[c] = 0 if c in ["Item No.","Quantity","Rate (NPR)","Amount (NPR)"] else ""
    df = df[cols].copy()
    for c in ["Item No.","Quantity","Rate (NPR)"]: df = numeric_column(df,c)
    df["Amount (NPR)"] = df["Quantity"] * df["Rate (NPR)"]
    return df

def clean_expenses(data):
    cols = ["Date","Category","Description","Quantity","Unit","Rate (NPR)","Amount (NPR)","Paid To"]
    df = pd.DataFrame(data)
    for c in cols:
        if c not in df.columns: df[c] = 0 if c in ["Quantity","Rate (NPR)","Amount (NPR)"] else ""
    df = df[cols].copy()
    for c in ["Quantity","Rate (NPR)"]: df = numeric_column(df,c)
    df["Amount (NPR)"] = df["Quantity"] * df["Rate (NPR)"]
    return df

def clean_activities(data):
    cols = ["Activity","Start Date","Duration (days)","Progress (%)"]
    df = pd.DataFrame(data)
    for c in cols:
        if c not in df.columns: df[c] = 0 if c in ["Duration (days)","Progress (%)"] else ""
    df = df[cols].copy()
    for c in ["Duration (days)","Progress (%)"]: df = numeric_column(df,c)
    df["Progress (%)"] = df["Progress (%)"].clip(0,100)
    return df

def project_costs(p):
    df = clean_boq(p.get("boq",[]))
    direct = float(df["Amount (NPR)"].sum())
    oh = direct * float(p.get("overhead",5))/100
    contingency = direct * float(p.get("contingency",3))/100
    subtotal = direct + oh + contingency
    vat = subtotal * float(p.get("vat",13))/100
    return {"direct":direct,"overhead":oh,"contingency":contingency,"subtotal":subtotal,
            "vat":vat,"grand_total":subtotal+vat,"boq":df}

def expense_total(p):
    return float(clean_expenses(p.get("expenses",[]))["Amount (NPR)"].sum())

def safe_date(value):
    try: return date.fromisoformat(str(value))
    except Exception: return date.today()

def pdf_table(data,widths):
    t = Table(data,colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#12345a")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),0.4,colors.grey),
        ("FONTSIZE",(0,0),(-1,-1),7),("PADDING",(0,0),(-1,-1),5),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
    return t

def add_pdf_header(story,title):
    styles=getSampleStyleSheet()
    co=st.session_state.company
    story.append(Paragraph(escape(co.get("name","CivilAI Nepal")),styles["Title"]))
    contact=" | ".join([str(co.get("address","")),str(co.get("phone","")),str(co.get("email",""))])
    story.append(Paragraph(escape(contact),styles["Normal"]))
    story.append(Spacer(1,8)); story.append(Paragraph(escape(title),styles["Heading2"])); story.append(Spacer(1,12))

def make_estimate_pdf(p):
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=30,leftMargin=30,topMargin=35,bottomMargin=35)
    styles=getSampleStyleSheet(); story=[]; add_pdf_header(story,"PROJECT COST ESTIMATE")
    res=project_costs(p)
    info=[["Project",str(p.get("name",""))],["Client",str(p.get("client",""))],["Location",str(p.get("location",""))],
          ["Prepared By",str(p.get("engineer",""))],["Date",str(p.get("date",""))]]
    story.append(pdf_table(info,[110,390])); story.append(Spacer(1,14))
    story.append(Paragraph("Bill of Quantities",styles["Heading2"]))
    rows=[["No.","Description","Unit","Qty","Rate","Amount"]]
    for _,r in res["boq"].iterrows():
        rows.append([str(r["Item No."]),Paragraph(escape(str(r["Description"])),styles["BodyText"]),str(r["Unit"]),
                     f'{r["Quantity"]:,.2f}',f'{r["Rate (NPR)"]:,.2f}',f'{r["Amount (NPR)"]:,.2f}'])
    story.append(pdf_table(rows,[30,175,40,55,85,95])); story.append(Spacer(1,14))
    summary=[["Cost Description","Amount (NPR)"],["Direct Cost",f'{res["direct"]:,.2f}'],
        ["Overhead",f'{res["overhead"]:,.2f}'],["Contingency",f'{res["contingency"]:,.2f}'],
        ["Subtotal",f'{res["subtotal"]:,.2f}'],["VAT",f'{res["vat"]:,.2f}'],["Grand Total",f'{res["grand_total"]:,.2f}']]
    story.append(Paragraph("Cost Summary",styles["Heading2"])); story.append(pdf_table(summary,[300,180]))
    story.append(Spacer(1,15)); story.append(Paragraph("Indicative estimate only. Verify drawings, quantities, rates, specifications and tax treatment before contractual use.",styles["Italic"]))
    doc.build(story); buf.seek(0); return buf.getvalue()

def make_quotation_pdf(p,terms,qno):
    buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=40,leftMargin=40,topMargin=35,bottomMargin=35)
    styles=getSampleStyleSheet(); story=[]; add_pdf_header(story,"CONSTRUCTION WORK QUOTATION")
    res=project_costs(p)
    info=[["Quotation Number",qno],["Date",date.today().isoformat()],["Project",str(p.get("name",""))],
          ["Client",str(p.get("client",""))],["Location",str(p.get("location",""))]]
    story.append(pdf_table(info,[130,350])); story.append(Spacer(1,15))
    story.append(Paragraph("We are pleased to submit the following estimated construction cost for your consideration.",styles["BodyText"]))
    summary=[["Description","Amount (NPR)"],["Direct BOQ Cost",f'{res["direct"]:,.2f}'],["Overhead",f'{res["overhead"]:,.2f}'],
        ["Contingency",f'{res["contingency"]:,.2f}'],["VAT",f'{res["vat"]:,.2f}'],["TOTAL QUOTATION",f'{res["grand_total"]:,.2f}']]
    story.append(Spacer(1,12)); story.append(pdf_table(summary,[300,180])); story.append(Spacer(1,18))
    story.append(Paragraph("Terms and Conditions",styles["Heading2"]))
    for line in terms.splitlines():
        if line.strip(): story.append(Paragraph(escape(line),styles["BodyText"])); story.append(Spacer(1,5))
    story.append(Spacer(1,25)); story.append(Paragraph("Prepared By: __________________________",styles["BodyText"]))
    story.append(Spacer(1,15)); story.append(Paragraph("Client Approval: ________________________",styles["BodyText"]))
    doc.build(story); buf.seek(0); return buf.getvalue()

# Header and workspace
co=st.session_state.company
st.markdown(f'<div class="hero"><h1>🏗️ {escape(co.get("name","CivilAI Nepal"))}</h1><p>Advanced Civil Engineering • BOQ • Project Management • Cost Estimation</p></div>',unsafe_allow_html=True)
with st.sidebar:
    st.header("Project Workspace")
    ids=list(st.session_state.projects.keys())
    selected=st.selectbox("Select Active Project",ids,index=ids.index(st.session_state.active_project),
                          format_func=lambda x:st.session_state.projects[x]["name"])
    if selected != st.session_state.active_project:
        st.session_state.active_project=selected
        st.rerun()
    st.divider(); st.caption("Currency: NPR"); st.caption("CivilAI Nepal - Phase 4A")

tabs=st.tabs(["Dashboard","Projects","BOQ","Cost Estimator","Materials","Nepal Rates","PDF Reports",
              "Quotation","Drawing Takeoff","Schedule","Expenses","Company Settings","RCC Engineering"])

# 1 Dashboard
with tabs[0]:
    st.header("Project Dashboard")
    res=project_costs(project); spent=expense_total(project)
    a,b,c,d=st.columns(4)
    a.metric("Estimated Cost",money(res["grand_total"])); b.metric("Actual Expenses",money(spent))
    c.metric("Budget Balance",money(res["grand_total"]-spent)); d.metric("BOQ Items",len(res["boq"]))
    st.subheader("Project Details")
    l,r=st.columns(2)
    with l:
        st.write("**Project:**",project["name"]); st.write("**Client:**",project.get("client","")); st.write("**Location:**",project.get("location",""))
    with r:
        st.write("**Engineer:**",project.get("engineer","")); st.write("**Project Date:**",project.get("date",""))
        st.write("**Expenses Recorded:**",len(project.get("expenses",[])))
    st.subheader("Estimated Cost Breakdown")
    bd=pd.DataFrame({"Cost Component":["Direct Cost","Overhead","Contingency","VAT"],
        "Amount":[res["direct"],res["overhead"],res["contingency"],res["vat"]]})
    if res["grand_total"]>0: st.bar_chart(bd.set_index("Cost Component"))
    else: st.info("Enter BOQ quantities and rates to view cost breakdown.")
    st.subheader("Recent Expenses")
    st.dataframe(clean_expenses(project.get("expenses",[])).tail(5),use_container_width=True,hide_index=True)

# 2 Projects
with tabs[1]:
    st.header("Project Management")
    new_name=st.text_input("New project name",placeholder="Example: Kathmandu Residential Building",key="create_project_name")
    if st.button("Create New Project"):
        if new_name.strip():
            p=new_project(new_name.strip()); st.session_state.projects[p["id"]]=p
            st.session_state.active_project=p["id"]; st.success("Project created."); st.rerun()
        else: st.warning("Enter a project name.")
    st.divider(); st.subheader("Edit Current Project")
    with st.form("project_form"):
        pname=st.text_input("Project Name",value=project["name"])
        client=st.text_input("Client Name",value=project.get("client",""))
        location=st.text_input("Project Location",value=project.get("location",""))
        engineer=st.text_input("Prepared By",value=project.get("engineer",""))
        pdate=st.text_input("Project Date (YYYY-MM-DD)",value=project.get("date",""))
        desc=st.text_area("Description",value=project.get("description",""))
        save=st.form_submit_button("Save Project Details")
        if save:
            project.update({"name":pname.strip() or "Untitled Project","client":client,"location":location,
                            "engineer":engineer,"date":pdate,"description":desc})
            st.success("Project details saved."); st.rerun()
    st.divider(); st.subheader("Backup and Restore")
    backup={"application":"CivilAI Nepal","backup_date":datetime.now().isoformat(),
            "projects":st.session_state.projects,"rates":st.session_state.rates,"company":st.session_state.company,
            "quotation_terms":st.session_state.quotation_terms}
    st.download_button("Download All Projects Backup (JSON)",data=json.dumps(backup,indent=2,default=str),
                       file_name="CivilAI_Nepal_Backup.json",mime="application/json",key="backup_json")
    uploaded=st.file_uploader("Upload an earlier CivilAI JSON backup",type=["json"],key="restore_json")
    if uploaded and st.button("Restore Backup"):
        try:
            data=json.load(uploaded); restored=data.get("projects")
            if not isinstance(restored,dict) or not restored: raise ValueError("Backup contains no projects.")
            st.session_state.projects=restored; st.session_state.active_project=list(restored.keys())[0]
            if isinstance(data.get("rates"),list): st.session_state.rates=data["rates"]
            if isinstance(data.get("company"),dict): st.session_state.company=data["company"]
            if isinstance(data.get("quotation_terms"),str): st.session_state.quotation_terms=data["quotation_terms"]
            st.success("Backup restored."); st.rerun()
        except Exception as e: st.error(f"Restore failed: {e}")
    st.divider(); st.subheader("Delete Current Project")
    if len(st.session_state.projects)>1:
        confirm=st.checkbox("Confirm deletion of this project",key="confirm_delete_project")
        if st.button("Delete Project",disabled=not confirm):
            del st.session_state.projects[active_id]; st.session_state.active_project=list(st.session_state.projects.keys())[0]; st.rerun()
    else: st.info("Create another project before deleting this one.")

# 3 BOQ
with tabs[2]:
    st.header("Advanced Bill of Quantities")
    boq=clean_boq(project.get("boq",DEFAULT_BOQ))
    edited=st.data_editor(boq,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"boq_editor_{active_id}",
        column_config={"Item No.":st.column_config.NumberColumn("Item No.",min_value=1,step=1),
        "Description":st.column_config.TextColumn("Description"),"Unit":st.column_config.TextColumn("Unit"),
        "Quantity":st.column_config.NumberColumn("Quantity",min_value=0.0,format="%.3f"),
        "Rate (NPR)":st.column_config.NumberColumn("Rate (NPR)",min_value=0.0,format="%.2f"),
        "Amount (NPR)":st.column_config.NumberColumn("Amount (NPR)",disabled=True,format="%.2f")})
    edited=clean_boq(edited); st.metric("BOQ Direct Cost",money(edited["Amount (NPR)"].sum()))
    if st.button("Save BOQ"):
        project["boq"]=edited.to_dict(orient="records"); st.success("BOQ saved."); st.rerun()
    st.download_button("Download BOQ CSV",data=edited.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_BOQ.csv",mime="text/csv",key="boq_csv_tab")

# 4 Cost Estimator
with tabs[3]:
    st.header("Project Cost Estimator")
    x,y,z=st.columns(3)
    project["overhead"]=x.number_input("Overhead (%)",0.0,100.0,float(project.get("overhead",5)),0.5,key=f"overhead_{active_id}")
    project["contingency"]=y.number_input("Contingency (%)",0.0,100.0,float(project.get("contingency",3)),0.5,key=f"contingency_{active_id}")
    project["vat"]=z.number_input("VAT (%)",0.0,100.0,float(project.get("vat",13)),0.5,key=f"vat_{active_id}")
    res=project_costs(project); st.subheader("Cost Summary")
    for label,key in [("Direct Cost","direct"),("Overhead","overhead"),("Contingency","contingency"),("Subtotal","subtotal"),("VAT","vat"),("Grand Total","grand_total")]:
        st.write(f"**{label}:** {money(res[key])}")
    st.success(f"Estimated Project Cost: {money(res['grand_total'])}")
    st.caption("VAT uses a simplified percentage assumption. Confirm applicable Nepal tax treatment before issuing a quotation.")

# 5 Materials
with tabs[4]:
    st.header("Construction Material Calculators")
    rate_lookup={str(row.get("Material","")):float(row.get("Rate",0)) for row in st.session_state.rates}
    concrete,brick=st.tabs(["Concrete Calculator","Brickwork Calculator"])
    with concrete:
        st.subheader("Concrete Material Calculation")
        c1,c2=st.columns(2)
        with c1:
            length=st.number_input("Length (m)",0.0,value=5.0,key="c_length")
            width=st.number_input("Width (m)",0.0,value=4.0,key="c_width")
            depth=st.number_input("Depth (m)",0.0,value=0.15,key="c_depth")
        with c2:
            cr=st.number_input("Cement ratio",min_value=0,value=1,key="c_cr")
            sr=st.number_input("Sand ratio",min_value=0,value=2,key="c_sr")
            ar=st.number_input("Aggregate ratio",min_value=0,value=4,key="c_ar")
            dry=st.number_input("Dry volume factor",1.0,value=1.54,key="c_dry")
        if st.button("Calculate Concrete",key="calc_concrete"):
            wet=length*width*depth; total=cr+sr+ar
            if total<=0: st.error("Invalid mix ratio.")
            else:
                dv=wet*dry; cb=(dv*cr/total)/0.0347; sv=dv*sr/total; av=dv*ar/total
                mdf=pd.DataFrame([["Cement",cb,"bag",cb*rate_lookup.get("Cement",0)],
                    ["Sand",sv,"m3",sv*rate_lookup.get("Sand",0)],["Aggregate",av,"m3",av*rate_lookup.get("Aggregate",0)]],
                    columns=["Material","Quantity","Unit","Estimated Cost (NPR)"])
                st.metric("Wet Concrete",f"{wet:.3f} m³"); st.dataframe(mdf,use_container_width=True,hide_index=True)
                st.metric("Material Cost",money(mdf["Estimated Cost (NPR)"].sum()))
    with brick:
        st.subheader("Brickwork Material Calculation")
        a,b=st.columns(2)
        with a:
            wl=st.number_input("Wall length (m)",0.0,value=5.0,key="w_l")
            wh=st.number_input("Wall height (m)",0.0,value=3.0,key="w_h")
            wt=st.number_input("Wall thickness (m)",0.0,value=0.23,key="w_t")
            wastage=st.number_input("Brick wastage (%)",0.0,value=5.0,key="w_w")
        with b:
            bl=st.number_input("Brick length (mm)",1.0,value=230.0,key="w_bl")
            bw=st.number_input("Brick width (mm)",1.0,value=110.0,key="w_bw")
            bh=st.number_input("Brick height (mm)",1.0,value=75.0,key="w_bh")
            joint=st.number_input("Mortar joint (mm)",0.0,value=10.0,key="w_j")
        m1,m2=st.columns(2)
       mcr = m1.number_input(
    "Mortar cement ratio",
    min_value=0,
    value=1,
    key="w_mcr"
)
   msr = m2.number_input(
    "Mortar sand ratio",
    min_value=0,
    value=6,
    key="w_msr"
)
        if st.button("Calculate Brickwork",key="calc_brickwork"):
            wall=wl*wh*wt; unitvol=((bl+joint)*(bw+joint)*(bh+joint))/1_000_000_000
            if unitvol<=0 or mcr+msr<=0: st.error("Check dimensions and mortar ratio.")
            else:
                bricks=wall/unitvol*(1+wastage/100); solid=bricks*bl*bw*bh/1_000_000_000
                mortar=max(0,wall-solid)*1.33; cv=mortar*mcr/(mcr+msr); sv=mortar*msr/(mcr+msr); bags=cv/0.0347
                out=pd.DataFrame([["Bricks",bricks,"piece",bricks*rate_lookup.get("Bricks",0)],
                    ["Cement",bags,"bag",bags*rate_lookup.get("Cement",0)],["Sand",sv,"m3",sv*rate_lookup.get("Sand",0)]],
                    columns=["Material","Quantity","Unit","Estimated Cost (NPR)"])
                st.metric("Wall Volume",f"{wall:.3f} m³"); st.dataframe(out,use_container_width=True,hide_index=True)
                st.metric("Material Cost",money(out["Estimated Cost (NPR)"].sum()))
    st.caption("Indicative calculations only. Verify mix design, brick size, joints, wastage and site conditions.")

# 6 Nepal Rates
with tabs[5]:
    st.header("Nepal Construction Rate Database")
    st.warning("Sample rates only; not official government rates. Update using current supplier quotations and local schedules.")
    rdf=pd.DataFrame(st.session_state.rates)
    er=st.data_editor(rdf,num_rows="dynamic",use_container_width=True,hide_index=True,key="rates_editor",
        column_config={"Material":st.column_config.TextColumn("Material"),"Unit":st.column_config.TextColumn("Unit"),
                       "Rate":st.column_config.NumberColumn("Rate (NPR)",min_value=0.0)})
    if st.button("Save Rate Database"):
        er["Rate"]=pd.to_numeric(er["Rate"],errors="coerce").fillna(0)
        st.session_state.rates=er.to_dict(orient="records"); st.success("Rates saved."); st.rerun()
    st.download_button("Download Rates CSV",data=er.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Nepal_Rates.csv",mime="text/csv",key="rates_csv")

# 7 PDF Reports
with tabs[6]:
    st.header("Professional PDF Reports")
    res=project_costs(project); st.metric("Project Estimate",money(res["grand_total"]))
    st.write("Estimate report includes project information, BOQ and cost summary.")
    try:
        pdf=make_estimate_pdf(project)
        st.download_button("Download Estimate PDF",data=pdf,file_name="CivilAI_Nepal_Estimate.pdf",
                           mime="application/pdf",key="estimate_pdf_download")
    except Exception as e: st.error(f"PDF error: {e}")
    st.download_button("Download BOQ CSV",data=res["boq"].to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Nepal_BOQ.csv",mime="text/csv",key="boq_csv_pdf_tab")

# 8 Quotation
with tabs[7]:
    st.header("Client Quotation Generator")
    co=st.session_state.company
    qno=f'{co.get("quotation_prefix","CAN")}-{int(co.get("quotation_number",1)):04d}'
    st.write("**Quotation Number:**",qno); st.write("**Client:**",project.get("client",""))
    st.metric("Quotation Amount",money(project_costs(project)["grand_total"]))
    st.text_area("Terms and Conditions",key="quotation_terms",height=170)
    if st.button("Generate Quotation PDF",key="generate_quotation"):
        try:
            qpdf=make_quotation_pdf(project,st.session_state.quotation_terms,qno)
            st.session_state["generated_quotation_pdf"]=qpdf
            st.session_state["generated_quotation_name"]=qno
            st.session_state.company["quotation_number"]=int(co.get("quotation_number",1))+1
            st.success(f"Quotation {qno} generated. Use the download button below.")
        except Exception as e: st.error(f"Quotation generation error: {e}")
    if st.session_state.get("generated_quotation_pdf"):
        st.download_button("Download Client Quotation PDF",data=st.session_state.generated_quotation_pdf,
            file_name=f'{st.session_state.get("generated_quotation_name","quotation")}.pdf',
            mime="application/pdf",key="quotation_pdf_download")

# 9 Drawing Takeoff
with tabs[8]:
    st.header("Drawing and Quantity Takeoff")
    st.write("Upload a PDF drawing to extract selectable text where available.")
    drawing=st.file_uploader("Upload drawing PDF",type=["pdf"],key="drawing_pdf")
    if drawing is not None and st.button("Extract PDF Text",key="extract_drawing_text"):
        try:
            reader=PdfReader(drawing); pages=[]
            for i,page in enumerate(reader.pages): pages.append(f"PAGE {i+1}\n{page.extract_text() or ''}")
            extracted="\n\n".join(pages)
            if extracted.strip():
                st.text_area("Extracted PDF Text",extracted,height=300,key="extracted_drawing_text")
                st.download_button("Download Extracted Text",data=extracted,file_name="drawing_extracted_text.txt",
                                   mime="text/plain",key="drawing_text_download")
            else: st.warning("No selectable text found. This may be a scanned drawing; enter measurements manually.")
        except Exception as e: st.error(f"Could not read PDF: {e}")
    st.divider(); st.subheader("Manual Quantity Takeoff Worksheet")
    takeoff_cols=["Drawing Reference","Description","Unit","Calculation Method","Length","Width","Height / Depth","Manual Quantity","Quantity"]
    saved=project.get("takeoff",[])
    tdf=pd.DataFrame(saved)
    if tdf.empty:
        tdf=pd.DataFrame([{"Drawing Reference":"","Description":"","Unit":"m3","Calculation Method":"Volume",
            "Length":0.0,"Width":0.0,"Height / Depth":0.0,"Manual Quantity":0.0,"Quantity":0.0}])
    for col in takeoff_cols:
        if col not in tdf.columns: tdf[col] = "" if col in ["Drawing Reference","Description","Unit","Calculation Method"] else 0.0
    tdf=tdf[takeoff_cols]
    et=st.data_editor(tdf,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"takeoff_editor_{active_id}",
        column_config={"Calculation Method":st.column_config.SelectboxColumn(options=["Volume","Area","Length","Manual"]),
            "Quantity":st.column_config.NumberColumn("Calculated Quantity",disabled=True)})
    if st.button("Calculate and Save Takeoff",key="save_takeoff"):
        for col in ["Length","Width","Height / Depth","Manual Quantity"]:
            et[col]=pd.to_numeric(et[col],errors="coerce").fillna(0)
        def calc_takeoff(row):
            method=row["Calculation Method"]
            if method=="Volume": return row["Length"]*row["Width"]*row["Height / Depth"]
            if method=="Area": return row["Length"]*row["Width"]
            if method=="Length": return row["Length"]
            return row["Manual Quantity"]
        et["Quantity"]=et.apply(calc_takeoff,axis=1)
        project["takeoff"]=et.to_dict(orient="records"); st.success("Takeoff saved."); st.rerun()
    st.info("PDF text extraction does not measure drawing geometry. Verify scale, units, revisions and measurements manually.")

# 10 Schedule
with tabs[9]:
    st.header("Construction Project Schedule")
    sched=clean_activities(project.get("activities",DEFAULT_ACTIVITIES))
    es=st.data_editor(sched,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"schedule_editor_{active_id}",
        column_config={"Activity":st.column_config.TextColumn("Activity"),
            "Start Date":st.column_config.TextColumn("Start Date YYYY-MM-DD"),
            "Duration (days)":st.column_config.NumberColumn("Duration (days)",min_value=0,step=1),
            "Progress (%)":st.column_config.NumberColumn("Progress (%)",min_value=0,max_value=100,step=5)})
    es=clean_activities(es)
    if st.button("Save Project Schedule",key="save_schedule"):
        project["activities"]=es.to_dict(orient="records"); st.success("Schedule saved."); st.rerun()
    if not es.empty:
        st.metric("Average Activity Progress",f'{float(es["Progress (%)"].mean()):.1f}%')
        st.bar_chart(es.set_index("Activity")[["Progress (%)"]])
        sout=es.copy()
        sout["End Date"]=sout.apply(lambda r:(safe_date(r["Start Date"])+timedelta(days=max(0,int(r["Duration (days)"]))-1)).isoformat(),axis=1)
        st.dataframe(sout,use_container_width=True,hide_index=True)
        st.download_button("Download Schedule CSV",data=sout.to_csv(index=False).encode("utf-8"),
            file_name="CivilAI_Project_Schedule.csv",mime="text/csv",key="schedule_csv")

# 11 Expenses
with tabs[10]:
    st.header("Project Expense and Payment Tracking")
    edf=clean_expenses(project.get("expenses",[]))
    ee=st.data_editor(edf,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"expenses_editor_{active_id}",
        column_config={"Date":st.column_config.TextColumn("Date YYYY-MM-DD"),
            "Category":st.column_config.SelectboxColumn("Category",options=["Material","Labour","Equipment","Transport","Other"]),
            "Description":st.column_config.TextColumn("Description"),
            "Quantity":st.column_config.NumberColumn("Quantity",min_value=0.0),
            "Unit":st.column_config.TextColumn("Unit"),"Rate (NPR)":st.column_config.NumberColumn("Rate (NPR)",min_value=0.0),
            "Amount (NPR)":st.column_config.NumberColumn("Amount (NPR)",disabled=True),
            "Paid To":st.column_config.TextColumn("Paid To / Supplier")})
    ee=clean_expenses(ee); total=float(ee["Amount (NPR)"].sum()); budget=project_costs(project)["grand_total"]
    e1,e2,e3=st.columns(3); e1.metric("Total Expenses",money(total)); e2.metric("Estimated Budget",money(budget)); e3.metric("Budget Remaining",money(budget-total))
    if st.button("Save Expenses",key="save_expenses"):
        project["expenses"]=ee.to_dict(orient="records"); st.success("Expenses saved."); st.rerun()
    st.download_button("Download Expense Report CSV",data=ee.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Project_Expenses.csv",mime="text/csv",key="expenses_csv")
    if not ee.empty:
        cat=ee.groupby("Category")["Amount (NPR)"].sum().reset_index()
        st.subheader("Expense Category Summary"); st.bar_chart(cat.set_index("Category"))

# 12 Company Settings
with tabs[11]:
    st.header("Company Profile and Branding")
    co=st.session_state.company
    with st.form("company_settings_form"):
        company_name=st.text_input("Company / Consultancy Name",value=co.get("name",""))
        company_address=st.text_area("Company Address",value=co.get("address",""))
        phone=st.text_input("Phone Number",value=co.get("phone",""))
        email=st.text_input("Email Address",value=co.get("email",""))
        pan=st.text_input("PAN / VAT Number",value=co.get("pan",""))
        registration=st.text_input("Company Registration Number",value=co.get("registration",""))
        engineer_name=st.text_input("Responsible Engineer",value=co.get("engineer",""))
        prefix=st.text_input("Quotation Number Prefix",value=co.get("quotation_prefix","CAN"))
        qnumber=st.number_input("Next Quotation Number",min_value=1,value=int(co.get("quotation_number",1)),step=1)
        save_co=st.form_submit_button("Save Company Profile")
        if save_co:
            st.session_state.company={"name":company_name,"address":company_address,"phone":phone,"email":email,
                "pan":pan,"registration":registration,"engineer":engineer_name,"quotation_prefix":prefix or "CAN",
                "quotation_number":int(qnumber)}
            st.success("Company profile saved."); st.rerun()
    st.divider(); st.subheader("Company Logo")
    logo=st.file_uploader("Upload company logo (PNG or JPG)",type=["png","jpg","jpeg"],key="company_logo_upload")
    if logo is not None:
        st.session_state.company_logo=logo.getvalue(); st.image(st.session_state.company_logo,width=180)
        st.success("Logo loaded for this session.")
    elif st.session_state.company_logo: st.image(st.session_state.company_logo,width=180)
    st.caption("Company settings and logo are held in the current app session. Download backups regularly.")

# 13 RCC Engineering
with tabs[12]:
    st.header("Preliminary RCC Engineering Calculators")
    st.warning("Educational/preliminary tools only. These are NOT complete code-compliant structural designs. Have a qualified structural engineer verify loads, combinations, detailing, durability, seismic requirements and applicable Nepal/project design standards before construction.")
    subtabs=st.tabs(["Beam Analysis","Column Axial Check","One-way Slab Strip"])
    with subtabs[0]:
        st.subheader("Simply Supported Beam — UDL and Midspan Point Load")
        st.caption("Elastic analysis for a simply supported beam. Positive sagging moment; supports assumed ideal.")
        L=st.number_input("Beam span L (m)",min_value=0.1,value=5.0,step=0.1,key="rcc_beam_L")
        w=st.number_input("Factored or service UDL w (kN/m)",min_value=0.0,value=10.0,step=0.5,key="rcc_beam_w")
        P=st.number_input("Point load at midspan P (kN)",min_value=0.0,value=0.0,step=1.0,key="rcc_beam_P")
        if st.button("Calculate Beam Actions",key="rcc_beam_calc"):
            Vmax=w*L/2+P/2
            Mmax=w*L**2/8+P*L/4
            st.session_state["rcc_beam_result"]={"Vmax":Vmax,"Mmax":Mmax,"L":L,"w":w,"P":P}
        if st.session_state.get("rcc_beam_result"):
            rr=st.session_state["rcc_beam_result"]
            a,b=st.columns(2); a.metric("Maximum support shear",f'{rr["Vmax"]:.2f} kN'); b.metric("Maximum midspan moment",f'{rr["Mmax"]:.2f} kN·m')
            st.write(f'Assumed loading: L = {rr["L"]:.2f} m, UDL = {rr["w"]:.2f} kN/m, midspan point load = {rr["P"]:.2f} kN.')
            st.caption("This calculates actions only; it does not design reinforcement, check deflection, shear capacity, anchorage or seismic detailing.")
    with subtabs[1]:
        st.subheader("Short Column — Average Axial Stress Screening")
        N=st.number_input("Axial load N (kN)",min_value=0.0,value=500.0,step=10.0,key="rcc_col_N")
        bcol=st.number_input("Column width b (mm)",min_value=1.0,value=300.0,step=10.0,key="rcc_col_b")
        hcol=st.number_input("Column depth h (mm)",min_value=1.0,value=300.0,step=10.0,key="rcc_col_h")
        if st.button("Check Average Axial Stress",key="rcc_col_calc"):
            area=bcol*hcol
            stress=N*1000/area
            st.session_state["rcc_col_result"]={"area":area,"stress":stress,"N":N}
        if st.session_state.get("rcc_col_result"):
            rr=st.session_state["rcc_col_result"]
            st.metric("Gross concrete area",f'{rr["area"]:,.0f} mm²')
            st.metric("Average axial stress",f'{rr["stress"]:.2f} N/mm² (MPa)')
            st.caption("Not a column capacity design. No moment interaction, slenderness, reinforcement, confinement, second-order effects, load combinations or seismic checks are included.")
    with subtabs[2]:
        st.subheader("One-way Slab Strip — Simply Supported UDL")
        span=st.number_input("Effective span (m)",min_value=0.1,value=3.5,step=0.1,key="rcc_slab_span")
        width_strip=st.number_input("Strip width (m)",min_value=0.1,value=1.0,step=0.1,key="rcc_slab_width")
        dead=st.number_input("Dead load (kN/m²)",min_value=0.0,value=4.0,step=0.1,key="rcc_slab_dead")
        live=st.number_input("Live load (kN/m²)",min_value=0.0,value=2.0,step=0.1,key="rcc_slab_live")
        if st.button("Calculate Slab Strip Actions",key="rcc_slab_calc"):
            line_load=(dead+live)*width_strip
            shear=line_load*span/2
            moment=line_load*span**2/8
            st.session_state["rcc_slab_result"]={"line":line_load,"shear":shear,"moment":moment}
        if st.session_state.get("rcc_slab_result"):
            rr=st.session_state["rcc_slab_result"]
            a,b=st.columns(2); a.metric("Maximum shear",f'{rr["shear"]:.2f} kN'); b.metric("Maximum moment",f'{rr["moment"]:.2f} kN·m')
            st.write(f'Equivalent line load on strip: {rr["line"]:.2f} kN/m.')
            st.caption("This is a one-way simply supported strip action calculation only. It does not design slab thickness, reinforcement, deflection, punching shear or two-way behavior.")

st.divider()
st.markdown("""<center><b>CivilAI Nepal - Advanced Construction Management Edition</b><br>Built for Nepal 🇳🇵<br>BOQ • Cost Estimation • Project Management • Quantity Takeoff • Preliminary RCC Tools</center>""",unsafe_allow_html=True)
st.caption("Engineering disclaimer: Indicative calculations and project records only. This app does not replace approved drawings, applicable design standards, professional engineering judgement, verified site measurements or official rate analysis.")
