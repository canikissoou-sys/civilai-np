import streamlit as st
import pandas as pd
import json
import io
import uuid
from datetime import date, datetime, timedelta
from html import escape
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

st.set_page_config(page_title="CivilAI Nepal", page_icon="🏗️", layout="wide")

st.markdown("""
<style>
.main{background:#f7f9fc}.block-container{padding-top:1.2rem}
.hero{background:linear-gradient(120deg,#12345a,#176b87);padding:22px;border-radius:12px;color:white}
.hero h1{color:white;margin:0}.hero p{color:#e7f2fa;margin:5px 0 0}
div[data-testid="stMetric"]{background:white;padding:12px;border:1px solid #e4eaf0;border-radius:10px}
</style>
""", unsafe_allow_html=True)

DEFAULT_RATES = [
    {"Material":"Cement","Unit":"bag","Rate":900.0},{"Material":"Sand","Unit":"m3","Rate":2500.0},
    {"Material":"Aggregate","Unit":"m3","Rate":2800.0},{"Material":"Reinforcement Steel","Unit":"kg","Rate":110.0},
    {"Material":"Bricks","Unit":"piece","Rate":18.0},{"Material":"Water","Unit":"m3","Rate":100.0},
    {"Material":"Mason","Unit":"day","Rate":1800.0},{"Material":"Helper","Unit":"day","Rate":1200.0},
    {"Material":"Carpenter","Unit":"day","Rate":2000.0},{"Material":"Bar Bender","Unit":"day","Rate":1800.0},
    {"Material":"Excavator","Unit":"hour","Rate":4500.0},{"Material":"Transport","Unit":"trip","Rate":5000.0}
]
DEFAULT_BOQ = [
    {"Item No.":1,"Description":"Earthwork excavation","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0},
    {"Item No.":2,"Description":"PCC work","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0},
    {"Item No.":3,"Description":"RCC work","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0},
    {"Item No.":4,"Description":"Brick masonry","Unit":"m3","Quantity":0.0,"Rate (NPR)":0.0}
]
DEFAULT_ACTIVITIES = [
    {"Activity":"Site clearance","Start Date":date.today().isoformat(),"Duration (days)":3,"Progress (%)":0},
    {"Activity":"Excavation","Start Date":date.today().isoformat(),"Duration (days)":7,"Progress (%)":0},
    {"Activity":"Foundation","Start Date":(date.today()+timedelta(days=7)).isoformat(),"Duration (days)":14,"Progress (%)":0}
]

def new_project(name="New Construction Project"):
    pid=str(uuid.uuid4())[:8]
    return {"id":pid,"name":name,"client":"","location":"","engineer":"","date":date.today().isoformat(),
            "description":"","overhead":5.0,"contingency":3.0,"vat":13.0,
            "boq":[x.copy() for x in DEFAULT_BOQ],"activities":[x.copy() for x in DEFAULT_ACTIVITIES],
            "expenses":[],"takeoff":[]}

if "projects" not in st.session_state:
    p=new_project("My First Project")
    st.session_state.projects={p["id"]:p}; st.session_state.active_project=p["id"]
if "rates" not in st.session_state: st.session_state.rates=[x.copy() for x in DEFAULT_RATES]
if "company" not in st.session_state:
    st.session_state.company={"name":"CivilAI Nepal","address":"Nepal","phone":"","email":"","pan":"",
                              "registration":"","engineer":"","quotation_prefix":"CAN","quotation_number":1}
if "quotation_terms" not in st.session_state:
    st.session_state.quotation_terms="1. Quantities and rates are subject to verification.\n2. Site conditions may affect final cost.\n3. Payment terms shall be agreed by the parties."
if "company_logo" not in st.session_state: st.session_state.company_logo=None

projects=st.session_state.projects
if not projects:
    p=new_project(); projects[p["id"]]=p; st.session_state.active_project=p["id"]
if st.session_state.active_project not in projects: st.session_state.active_project=list(projects)[0]
active_id=st.session_state.active_project
project=projects[active_id]

def money(v):
    try:return f"NPR {float(v):,.2f}"
    except:return "NPR 0.00"

def numeric(df,col):
    df[col]=pd.to_numeric(df[col],errors="coerce").fillna(0)
    return df

def clean_boq(data):
    cols=["Item No.","Description","Unit","Quantity","Rate (NPR)","Amount (NPR)"]
    df=pd.DataFrame(data)
    for c in cols:
        if c not in df: df[c]=0 if c in ["Item No.","Quantity","Rate (NPR)","Amount (NPR)"] else ""
    df=df[cols].copy()
    for c in ["Item No.","Quantity","Rate (NPR)"]: df=numeric(df,c)
    df["Amount (NPR)"]=df["Quantity"]*df["Rate (NPR)"]
    return df

def clean_expenses(data):
    cols=["Date","Category","Description","Quantity","Unit","Rate (NPR)","Amount (NPR)","Paid To"]
    df=pd.DataFrame(data)
    for c in cols:
        if c not in df: df[c]=0 if c in ["Quantity","Rate (NPR)","Amount (NPR)"] else ""
    df=df[cols].copy()
    for c in ["Quantity","Rate (NPR)"]: df=numeric(df,c)
    df["Amount (NPR)"]=df["Quantity"]*df["Rate (NPR)"]
    return df

def clean_activities(data):
    cols=["Activity","Start Date","Duration (days)","Progress (%)"]
    df=pd.DataFrame(data)
    for c in cols:
        if c not in df: df[c]=0 if c in ["Duration (days)","Progress (%)"] else ""
    df=df[cols].copy()
    for c in ["Duration (days)","Progress (%)"]: df=numeric(df,c)
    df["Progress (%)"]=df["Progress (%)"].clip(0,100)
    return df

def costs(p):
    df=clean_boq(p.get("boq",[])); direct=float(df["Amount (NPR)"].sum())
    oh=direct*float(p.get("overhead",5))/100; con=direct*float(p.get("contingency",3))/100
    sub=direct+oh+con; vat=sub*float(p.get("vat",13))/100
    return {"direct":direct,"overhead":oh,"contingency":con,"subtotal":sub,"vat":vat,"grand_total":sub+vat,"boq":df}

def expenses_total(p): return float(clean_expenses(p.get("expenses",[]))["Amount (NPR)"].sum())

def pdf_table(data,widths):
    t=Table(data,colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#12345a")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),
        ("FONTSIZE",(0,0),(-1,-1),7),("PADDING",(0,0),(-1,-1),5),("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
    return t

def make_estimate_pdf(p):
    b=io.BytesIO(); doc=SimpleDocTemplate(b,pagesize=A4,rightMargin=30,leftMargin=30,topMargin=35,bottomMargin=35)
    s=getSampleStyleSheet(); story=[]; co=st.session_state.company; r=costs(p)
    story += [Paragraph(escape(co.get("name","CivilAI Nepal")),s["Title"]),
              Paragraph(escape(" | ".join([str(co.get("address","")),str(co.get("phone","")),str(co.get("email",""))])),s["Normal"]),
              Spacer(1,10),Paragraph("PROJECT COST ESTIMATE",s["Heading2"]),Spacer(1,10)]
    story.append(pdf_table([["Project",p["name"]],["Client",p.get("client","")],["Location",p.get("location","")],
                            ["Prepared By",p.get("engineer","")],["Date",p.get("date","")]], [110,390]))
    rows=[["No.","Description","Unit","Qty","Rate","Amount"]]
    for _,x in r["boq"].iterrows():
        rows.append([str(x["Item No."]),Paragraph(escape(str(x["Description"])),s["BodyText"]),str(x["Unit"]),
                     f'{x["Quantity"]:,.2f}',f'{x["Rate (NPR)"]:,.2f}',f'{x["Amount (NPR)"]:,.2f}'])
    story += [Spacer(1,12),pdf_table(rows,[30,175,40,55,85,95]),Spacer(1,12)]
    summary=[["Cost Component","Amount (NPR)"]]+[[k,f'{r[v]:,.2f}'] for k,v in
             [("Direct Cost","direct"),("Overhead","overhead"),("Contingency","contingency"),
              ("Subtotal","subtotal"),("VAT","vat"),("Grand Total","grand_total")]]
    story.append(pdf_table(summary,[300,180]))
    story.append(Paragraph("Indicative estimate. Verify quantities, specifications, rates and tax treatment before contractual use.",s["Italic"]))
    doc.build(story); b.seek(0); return b.getvalue()

def make_quotation_pdf(p,terms,qno):
    b=io.BytesIO(); doc=SimpleDocTemplate(b,pagesize=A4); s=getSampleStyleSheet(); r=costs(p)
    story=[Paragraph(escape(st.session_state.company.get("name","CivilAI Nepal")),s["Title"]),
           Paragraph("CONSTRUCTION WORK QUOTATION",s["Heading2"]),Spacer(1,12)]
    story.append(pdf_table([["Quotation No.",qno],["Date",date.today().isoformat()],["Project",p["name"]],
                            ["Client",p.get("client","")],["Location",p.get("location","")]], [130,350]))
    summary=[["Description","Amount (NPR)"]]+[[k,f'{r[v]:,.2f}'] for k,v in
             [("Direct BOQ Cost","direct"),("Overhead","overhead"),("Contingency","contingency"),
              ("VAT","vat"),("TOTAL QUOTATION","grand_total")]]
    story += [Spacer(1,14),pdf_table(summary,[300,180]),Spacer(1,15),Paragraph("Terms and Conditions",s["Heading2"])]
    for line in terms.splitlines():
        if line.strip(): story.append(Paragraph(escape(line),s["BodyText"]))
    story += [Spacer(1,25),Paragraph("Prepared By: __________________________",s["BodyText"]),
              Spacer(1,15),Paragraph("Client Approval: ________________________",s["BodyText"])]
    doc.build(story); b.seek(0); return b.getvalue()

co=st.session_state.company
st.markdown(f'<div class="hero"><h1>🏗️ {escape(co.get("name","CivilAI Nepal"))}</h1><p>Advanced Civil Engineering • BOQ • Project Management • Cost Estimation</p></div>',unsafe_allow_html=True)
with st.sidebar:
    st.header("Project Workspace")
    ids=list(projects)
    selected=st.selectbox("Select Active Project",ids,index=ids.index(active_id),format_func=lambda x:projects[x]["name"])
    if selected!=active_id: st.session_state.active_project=selected; st.rerun()
    st.divider(); st.caption("Currency: NPR"); st.caption("CivilAI Nepal • Phase 4A")

tabs=st.tabs(["Dashboard","Projects","BOQ","Cost Estimator","Materials","Nepal Rates","PDF Reports","Quotation",
              "Drawing Takeoff","Schedule","Expenses","Company Settings","RCC Engineering"])

# 1 Dashboard
with tabs[0]:
    st.header("Project Dashboard"); r=costs(project); spent=expenses_total(project)
    a,b,c,d=st.columns(4); a.metric("Estimated Cost",money(r["grand_total"])); b.metric("Actual Expenses",money(spent))
    c.metric("Budget Balance",money(r["grand_total"]-spent)); d.metric("BOQ Items",len(r["boq"]))
    x,y=st.columns(2)
    with x: st.write("**Project:**",project["name"]); st.write("**Client:**",project.get("client","")); st.write("**Location:**",project.get("location",""))
    with y: st.write("**Engineer:**",project.get("engineer","")); st.write("**Project Date:**",project.get("date",""))
    st.subheader("Cost Breakdown")
    if r["grand_total"]>0: st.bar_chart(pd.DataFrame({"Amount":[r["direct"],r["overhead"],r["contingency"],r["vat"]]},index=["Direct","Overhead","Contingency","VAT"]))
    else: st.info("Enter BOQ quantities and rates to view cost breakdown.")
    st.subheader("Recent Expenses"); st.dataframe(clean_expenses(project.get("expenses",[])).tail(5),use_container_width=True,hide_index=True)

# 2 Projects
with tabs[1]:
    st.header("Project Management")
    nn=st.text_input("New project name",key="new_project_name")
    if st.button("Create New Project"):
        if nn.strip():
            p=new_project(nn.strip()); projects[p["id"]]=p; st.session_state.active_project=p["id"]; st.rerun()
        else: st.warning("Enter a project name.")
    with st.form("project_form"):
        pname=st.text_input("Project Name",project["name"]); client=st.text_input("Client Name",project.get("client",""))
        loc=st.text_input("Project Location",project.get("location","")); eng=st.text_input("Prepared By",project.get("engineer",""))
        pdate=st.text_input("Project Date YYYY-MM-DD",project.get("date","")); desc=st.text_area("Description",project.get("description",""))
        if st.form_submit_button("Save Project Details"):
            project.update({"name":pname.strip() or "Untitled Project","client":client,"location":loc,"engineer":eng,"date":pdate,"description":desc}); st.rerun()
    st.divider(); st.subheader("Backup and Restore")
    backup={"application":"CivilAI Nepal","backup_date":datetime.now().isoformat(),"projects":projects,
            "rates":st.session_state.rates,"company":st.session_state.company}
    st.download_button("Download All Projects Backup (JSON)",json.dumps(backup,indent=2),file_name="CivilAI_Nepal_Backup.json",mime="application/json")
    uploaded=st.file_uploader("Upload earlier JSON backup",type=["json"],key="restore_json")
    if uploaded and st.button("Restore Backup"):
        try:
            data=json.load(uploaded); restored=data.get("projects")
            if not isinstance(restored,dict) or not restored: raise ValueError("Backup contains no projects.")
            st.session_state.projects=restored; st.session_state.active_project=list(restored)[0]
            if isinstance(data.get("rates"),list): st.session_state.rates=data["rates"]
            if isinstance(data.get("company"),dict): st.session_state.company=data["company"]
            st.success("Backup restored."); st.rerun()
        except Exception as e: st.error(f"Restore failed: {e}")
    if len(projects)>1:
        confirm=st.checkbox("Confirm deletion of current project")
        if st.button("Delete Current Project",disabled=not confirm):
            del projects[active_id]; st.session_state.active_project=list(projects)[0]; st.rerun()

# 3 BOQ
with tabs[2]:
    st.header("Bill of Quantities"); df=clean_boq(project.get("boq",DEFAULT_BOQ))
    edit=st.data_editor(df,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"boq_{active_id}",
        column_config={"Amount (NPR)":st.column_config.NumberColumn(disabled=True)})
    edit=clean_boq(edit); st.metric("BOQ Direct Cost",money(edit["Amount (NPR)"].sum()))
    if st.button("Save BOQ"): project["boq"]=edit.to_dict("records"); st.success("BOQ saved."); st.rerun()
    st.download_button("Download BOQ CSV",edit.to_csv(index=False).encode(),file_name="CivilAI_BOQ.csv",mime="text/csv")

# 4 Cost
with tabs[3]:
    st.header("Project Cost Estimator"); x,y,z=st.columns(3)
    project["overhead"]=x.number_input("Overhead (%)",0.,100.,float(project.get("overhead",5)),.5)
    project["contingency"]=y.number_input("Contingency (%)",0.,100.,float(project.get("contingency",3)),.5)
    project["vat"]=z.number_input("VAT (%)",0.,100.,float(project.get("vat",13)),.5)
    r=costs(project)
    for label,key in [("Direct Cost","direct"),("Overhead","overhead"),("Contingency","contingency"),("Subtotal","subtotal"),("VAT","vat"),("Grand Total","grand_total")]:
        st.write(f"**{label}:** {money(r[key])}")
    st.success(f"Estimated Project Cost: {money(r['grand_total'])}")
    st.caption("VAT is a simplified assumption. Confirm applicable Nepal tax treatment before issuing quotations.")

# 5 Materials
with tabs[4]:
    st.header("Construction Material Calculators")
    lookup={str(x.get("Material","")):float(x.get("Rate",0)) for x in st.session_state.rates}
    concrete,brick=st.tabs(["Concrete Calculator","Brickwork Calculator"])
    with concrete:
        l=st.number_input("Length (m)",0.,value=5.,key="cl"); w=st.number_input("Width (m)",0.,value=4.,key="cw")
        dep=st.number_input("Depth (m)",0.,value=.15,key="cd"); cr=st.number_input("Cement ratio",1,key="ccr")
        sr=st.number_input("Sand ratio",0,key="csr"); ar=st.number_input("Aggregate ratio",0,key="car")
        dry=st.number_input("Dry volume factor",1.,value=1.54,key="dry")
        if st.button("Calculate Concrete"):
            wet=l*w*dep; total=cr+sr+ar
            if total<=0: st.error("Invalid mix ratio.")
            else:
                dv=wet*dry; bags=(dv*cr/total)/.0347; sand=dv*sr/total; agg=dv*ar/total
                out=pd.DataFrame([["Cement",bags,"bag",bags*lookup.get("Cement",0)],["Sand",sand,"m3",sand*lookup.get("Sand",0)],
                                  ["Aggregate",agg,"m3",agg*lookup.get("Aggregate",0)]],columns=["Material","Quantity","Unit","Estimated Cost (NPR)"])
                st.metric("Wet Concrete",f"{wet:.3f} m³"); st.dataframe(out,use_container_width=True,hide_index=True)
                st.metric("Material Cost",money(out["Estimated Cost (NPR)"].sum()))
    with brick:
        wl=st.number_input("Wall length (m)",0.,value=5.,key="wl"); wh=st.number_input("Wall height (m)",0.,value=3.,key="wh")
        wt=st.number_input("Wall thickness (m)",0.,value=.23,key="wt"); waste=st.number_input("Brick wastage (%)",0.,value=5.,key="ww")
        bl=st.number_input("Brick length (mm)",1.,value=230.,key="bl"); bw=st.number_input("Brick width (mm)",1.,value=110.,key="bw")
        bh=st.number_input("Brick height (mm)",1.,value=75.,key="bh"); joint=st.number_input("Mortar joint (mm)",0.,value=10.,key="joint")
        mcr=st.number_input("Mortar cement ratio",1,key="mcr"); msr=st.number_input("Mortar sand ratio",1,key="msr")
        if st.button("Calculate Brickwork"):
            volume=wl*wh*wt; unit=((bl+joint)*(bw+joint)*(bh+joint))/1e9
            if unit<=0 or mcr+msr<=0: st.error("Check dimensions and mortar ratio.")
            else:
                bricks=volume/unit*(1+waste/100); solid=bricks*bl*bw*bh/1e9; mortar=max(0,volume-solid)*1.33
                bags=(mortar*mcr/(mcr+msr))/.0347; sand=mortar*msr/(mcr+msr)
                out=pd.DataFrame([["Bricks",bricks,"piece",bricks*lookup.get("Bricks",0)],["Cement",bags,"bag",bags*lookup.get("Cement",0)],
                                  ["Sand",sand,"m3",sand*lookup.get("Sand",0)]],columns=["Material","Quantity","Unit","Estimated Cost (NPR)"])
                st.metric("Wall Volume",f"{volume:.3f} m³"); st.dataframe(out,use_container_width=True,hide_index=True)
                st.metric("Material Cost",money(out["Estimated Cost (NPR)"].sum()))
    st.caption("Indicative quantities only. Verify mix design, dimensions, wastage and site conditions.")

# 6 Rates
with tabs[5]:
    st.header("Nepal Construction Rate Database")
    st.warning("Sample rates only; not official government rates. Replace with verified local quotations.")
    rdf=pd.DataFrame(st.session_state.rates)
    er=st.data_editor(rdf,num_rows="dynamic",use_container_width=True,hide_index=True,key="rates_editor")
    if st.button("Save Rate Database"):
        er["Rate"]=pd.to_numeric(er["Rate"],errors="coerce").fillna(0); st.session_state.rates=er.to_dict("records"); st.rerun()
    st.download_button("Download Rates CSV",er.to_csv(index=False).encode(),file_name="CivilAI_Rates.csv",mime="text/csv")

# 7 Reports
with tabs[6]:
    st.header("Professional PDF Reports"); r=costs(project); st.metric("Project Estimate",money(r["grand_total"]))
    if st.button("Prepare Estimate PDF"):
        try: st.session_state.estimate_pdf=make_estimate_pdf(project)
        except Exception as e: st.error(f"PDF error: {e}")
    if st.session_state.get("estimate_pdf"):
        st.download_button("Download Estimate PDF",st.session_state.estimate_pdf,file_name="CivilAI_Nepal_Estimate.pdf",mime="application/pdf")
    st.download_button("Download BOQ CSV",r["boq"].to_csv(index=False).encode(),file_name="CivilAI_BOQ.csv",mime="text/csv")

# 8 Quotation
with tabs[7]:
    st.header("Client Quotation Generator"); co=st.session_state.company
    qno=f'{co.get("quotation_prefix","CAN")}-{int(co.get("quotation_number",1)):04d}'
    st.write("**Quotation Number:**",qno); st.metric("Quotation Amount",money(costs(project)["grand_total"]))
    st.text_area("Terms and Conditions",key="quotation_terms",height=160)
    if st.button("Generate Quotation PDF"):
        try:
            st.session_state.quotation_pdf=make_quotation_pdf(project,st.session_state.quotation_terms,qno)
            st.session_state.quotation_pdf_name=qno+".pdf"
            co["quotation_number"]=int(co.get("quotation_number",1))+1
        except Exception as e: st.error(f"Quotation error: {e}")
    if st.session_state.get("quotation_pdf"):
        st.download_button("Download Client Quotation PDF",st.session_state.quotation_pdf,
                           file_name=st.session_state.get("quotation_pdf_name","Quotation.pdf"),mime="application/pdf")

# 9 Drawing Takeoff
with tabs[8]:
    st.header("Drawing and Quantity Takeoff")
    drawing=st.file_uploader("Upload drawing PDF",type=["pdf"],key="drawing_upload")
    if drawing and st.button("Extract PDF Text"):
        try:
            reader=PdfReader(drawing); extracted="\n\n".join(f"PAGE {i+1}\n{pg.extract_text() or ''}" for i,pg in enumerate(reader.pages))
            if extracted.strip():
                st.text_area("Extracted PDF Text",extracted,height=250)
                st.download_button("Download Extracted Text",extracted,file_name="drawing_text.txt")
            else: st.warning("No selectable text found. It may be a scanned drawing.")
        except Exception as e: st.error(f"PDF read error: {e}")
    st.subheader("Manual Takeoff Worksheet")
    cols=["Drawing Reference","Description","Unit","Length","Width","Height / Depth","Quantity","Calculation Method"]
    tdf=pd.DataFrame(project.get("takeoff",[]))
    if tdf.empty: tdf=pd.DataFrame([{"Drawing Reference":"","Description":"","Unit":"m3","Length":0.,"Width":0.,"Height / Depth":0.,"Quantity":0.,"Calculation Method":"Volume"}])
    for col in cols:
        if col not in tdf: tdf[col]="Volume" if col=="Calculation Method" else (0 if col in ["Length","Width","Height / Depth","Quantity"] else "")
    et=st.data_editor(tdf[cols],num_rows="dynamic",use_container_width=True,hide_index=True,key=f"takeoff_editor_{active_id}",
                      column_config={"Calculation Method":st.column_config.SelectboxColumn(options=["Volume","Area","Length","Manual"])})
    if st.button("Calculate and Save Takeoff"):
        def qty(row):
            method=row["Calculation Method"]
            if method=="Volume": return row["Length"]*row["Width"]*row["Height / Depth"]
            if method=="Area": return row["Length"]*row["Width"]
            if method=="Length": return row["Length"]
            return row["Quantity"]
        for col in ["Length","Width","Height / Depth","Quantity"]: et[col]=pd.to_numeric(et[col],errors="coerce").fillna(0)
        et["Quantity"]=et.apply(qty,axis=1); project["takeoff"]=et.to_dict("records"); st.success("Takeoff saved."); st.rerun()
    st.info("PDF text extraction does not measure geometry. Verify drawing scale, units, revisions and every measurement manually.")

# 10 Schedule
with tabs[9]:
    st.header("Construction Project Schedule"); sdf=clean_activities(project.get("activities",DEFAULT_ACTIVITIES))
    es=st.data_editor(sdf,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"schedule_{active_id}")
    es=clean_activities(es)
    if st.button("Save Project Schedule"): project["activities"]=es.to_dict("records"); st.rerun()
    if not es.empty:
        st.metric("Average Activity Progress",f'{es["Progress (%)"].mean():.1f}%')
        st.bar_chart(es.set_index("Activity")[["Progress (%)"]])
        so=es.copy()
        def enddate(row):
            try: start=date.fromisoformat(str(row["Start Date"])); return (start+timedelta(days=max(1,int(row["Duration (days)"]))-1)).isoformat()
            except: return ""
        so["End Date"]=so.apply(enddate,axis=1); st.dataframe(so,use_container_width=True,hide_index=True)
        st.download_button("Download Schedule CSV",so.to_csv(index=False).encode(),file_name="CivilAI_Schedule.csv")

# 11 Expenses
with tabs[10]:
    st.header("Project Expense and Payment Tracking"); edf=clean_expenses(project.get("expenses",[]))
    ee=st.data_editor(edf,num_rows="dynamic",use_container_width=True,hide_index=True,key=f"expenses_{active_id}")
    ee=clean_expenses(ee); total=float(ee["Amount (NPR)"].sum()); budget=costs(project)["grand_total"]
    a,b,c=st.columns(3); a.metric("Total Expenses",money(total)); b.metric("Estimated Budget",money(budget)); c.metric("Budget Remaining",money(budget-total))
    if st.button("Save Expenses"): project["expenses"]=ee.to_dict("records"); st.rerun()
    st.download_button("Download Expense CSV",ee.to_csv(index=False).encode(),file_name="CivilAI_Expenses.csv")
    if not ee.empty: st.bar_chart(ee.groupby("Category")["Amount (NPR)"].sum())

# 12 Company Settings
with tabs[11]:
    st.header("Company Profile and Branding"); co=st.session_state.company
    with st.form("company_form"):
        name=st.text_input("Company / Consultancy Name",co.get("name","")); address=st.text_area("Company Address",co.get("address",""))
        phone=st.text_input("Phone",co.get("phone","")); email=st.text_input("Email",co.get("email",""))
        pan=st.text_input("PAN / VAT Number",co.get("pan","")); reg=st.text_input("Registration Number",co.get("registration",""))
        engineer=st.text_input("Responsible Engineer",co.get("engineer","")); prefix=st.text_input("Quotation Prefix",co.get("quotation_prefix","CAN"))
        qnum=st.number_input("Next Quotation Number",1,value=int(co.get("quotation_number",1)))
        if st.form_submit_button("Save Company Profile"):
            st.session_state.company={"name":name,"address":address,"phone":phone,"email":email,"pan":pan,
                                      "registration":reg,"engineer":engineer,"quotation_prefix":prefix or "CAN","quotation_number":int(qnum)}
            st.success("Company profile saved."); st.rerun()
    logo=st.file_uploader("Upload company logo (PNG/JPG)",type=["png","jpg","jpeg"],key="logo_upload")
    if logo: st.session_state.company_logo=logo.getvalue()
    if st.session_state.company_logo: st.image(st.session_state.company_logo,width=180)
    st.caption("Session data may be lost after a server restart. Download JSON backups regularly.")

# 13 RCC Engineering
with tabs[12]:
    st.header("Preliminary RCC Engineering Calculators")
    st.warning("IMPORTANT: Educational/preliminary calculations only. These tools do NOT perform a complete code-compliant RCC design, reinforcement detailing, stability check or approval. Do not use outputs directly for construction. A qualified structural engineer must verify the design using the project-approved Nepal Building Code / applicable standard and actual site data.")
    mode=st.radio("Choose calculator",["Beam – simply supported","Column – axial stress screening","Slab – one-way strip screening"],horizontal=False)
    st.caption("Units: kN, m, mm and MPa. The beam/slab equations below assume a simply supported member with uniformly distributed load only.")
    if mode=="Beam – simply supported":
        st.subheader("Simply Supported Beam – UDL Analysis")
        a,b=st.columns(2)
        with a:
            span=st.number_input("Clear span L (m)",min_value=0.1,value=4.0,step=0.1,key="beam_span")
            udl=st.number_input("Total service UDL w (kN/m)",min_value=0.0,value=20.0,step=1.0,key="beam_udl")
        with b:
            width=st.number_input("Beam width b (mm) – optional section record",min_value=1.0,value=230.0,key="beam_b")
            depth=st.number_input("Overall depth h (mm) – optional section record",min_value=1.0,value=450.0,key="beam_h")
        if st.button("Calculate Beam Actions"):
            moment=udl*span**2/8
            shear=udl*span/2
            st.metric("Maximum positive bending moment",f"{moment:.2f} kN·m")
            st.metric("Maximum support shear",f"{shear:.2f} kN")
            st.write(f"Section record: {width:.0f} mm × {depth:.0f} mm")
            st.latex(r"M_{max}=wL^2/8,\\quad V_{max}=wL/2")
            st.info("This is elastic action analysis for one load case, not a beam design. It excludes load combinations, self-weight unless included in w, point loads, continuity, torsion, deflection, shear capacity, reinforcement, anchorage and seismic detailing.")
    elif mode=="Column – axial stress screening":
        st.subheader("Rectangular Column – Average Axial Stress")
        a,b=st.columns(2)
        with a:
            bx=st.number_input("Column dimension b (mm)",min_value=1.0,value=300.0,key="col_b")
            dx=st.number_input("Column dimension D (mm)",min_value=1.0,value=450.0,key="col_d")
        with b:
            load=st.number_input("Applied axial load P (kN)",min_value=0.0,value=600.0,step=10.0,key="col_p")
            fck=st.number_input("Concrete grade fck (MPa) – reference only",min_value=1.0,value=25.0,key="col_fck")
        if st.button("Calculate Column Stress"):
            area=bx*dx
            stress=load*1000/area
            st.metric("Gross section area",f"{area:,.0f} mm²")
            st.metric("Average applied axial stress",f"{stress:.3f} MPa")
            st.metric("Entered concrete grade (reference)",f"{fck:.1f} MPa")
            st.latex(r"\\sigma=P/A_g")
            st.warning("Do not compare this simple average stress with concrete strength as a pass/fail design check. This ignores eccentricity, slenderness, moments, reinforcement, confinement, biaxial effects, second-order effects, load factors and code limits.")
    else:
        st.subheader("One-Way Slab – 1 m Wide Strip UDL Analysis")
        a,b=st.columns(2)
        with a:
            slab_span=st.number_input("Effective span L (m)",min_value=0.1,value=3.5,step=0.1,key="slab_span")
            area_load=st.number_input("Total service area load (kN/m²)",min_value=0.0,value=6.0,step=0.5,key="slab_load")
        with b:
            thickness=st.number_input("Slab thickness (mm) – record only",min_value=1.0,value=150.0,key="slab_t")
            strip=st.number_input("Strip width (m)",min_value=0.1,value=1.0,key="slab_strip")
        if st.button("Calculate Slab Strip Actions"):
            line_load=area_load*strip
            moment=line_load*slab_span**2/8
            shear=line_load*slab_span/2
            st.metric("Strip line load",f"{line_load:.2f} kN/m")
            st.metric("Maximum moment",f"{moment:.2f} kN·m")
            st.metric("Maximum support shear",f"{shear:.2f} kN")
            st.write(f"Slab thickness entered: {thickness:.0f} mm")
            st.latex(r"w=q\\,b_s,\\quad M_{max}=wL^2/8")
            st.info("This is a simply supported one-way strip under uniform service load only. It is not a slab design. It excludes two-way action, continuity, openings, concentrated loads, load factors, deflection, punching shear, reinforcement, durability and seismic detailing.")
    st.divider()
    st.subheader("Engineering calculation record")
    st.write("Record the project, drawing revision, design standard, load assumptions, material grades and engineer's review separately before relying on any design.")
    st.caption("No automated code-compliance or reinforcement design is provided in this Phase 4A release.")

st.divider()
st.markdown("<center><b>CivilAI Nepal – Advanced Construction Management & Preliminary Engineering Edition</b><br>Built for Nepal 🇳🇵<br>BOQ • Estimation • Project Management • Preliminary RCC Analysis</center>",unsafe_allow_html=True)
st.caption("Engineering disclaimer: Outputs are indicative only and do not replace approved drawings, applicable design standards, professional engineering judgement, verified measurements or qualified review.")
