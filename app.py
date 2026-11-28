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
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# =========================================================
# CIVILAI NEPAL - PHASE 3
# =========================================================

st.set_page_config(
    page_title="CivilAI Nepal",
    page_icon="🏗️",
    layout="wide"
)

st.markdown("""
<style>
.main {background-color:#f7f9fc;}
.block-container {padding-top:1.3rem; padding-bottom:2rem;}
.hero {
    background:linear-gradient(120deg,#12345a,#176b87);
    padding:22px;
    border-radius:12px;
    color:white;
    margin-bottom:15px;
}
.hero h1 {color:white; margin:0; font-size:32px;}
.hero p {color:#e7f2fa; margin:5px 0 0 0;}
div[data-testid="stMetric"] {
    background:white;
    padding:13px;
    border:1px solid #e4eaf0;
    border-radius:10px;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# DEFAULT DATA
# =========================================================

DEFAULT_RATES = [
    {"Material": "Cement", "Unit": "bag", "Rate": 900.0},
    {"Material": "Sand", "Unit": "m3", "Rate": 2500.0},
    {"Material": "Aggregate", "Unit": "m3", "Rate": 2800.0},
    {"Material": "Reinforcement Steel", "Unit": "kg", "Rate": 110.0},
    {"Material": "Bricks", "Unit": "piece", "Rate": 18.0},
    {"Material": "Water", "Unit": "m3", "Rate": 100.0},
    {"Material": "Mason", "Unit": "day", "Rate": 1800.0},
    {"Material": "Helper", "Unit": "day", "Rate": 1200.0},
    {"Material": "Carpenter", "Unit": "day", "Rate": 2000.0},
    {"Material": "Bar Bender", "Unit": "day", "Rate": 1800.0},
    {"Material": "Excavator", "Unit": "hour", "Rate": 4500.0},
    {"Material": "Transport", "Unit": "trip", "Rate": 5000.0},
]

DEFAULT_BOQ = [
    {
        "Item No.": 1,
        "Description": "Earthwork excavation",
        "Unit": "m3",
        "Quantity": 0.0,
        "Rate (NPR)": 0.0,
        "Amount (NPR)": 0.0
    },
    {
        "Item No.": 2,
        "Description": "PCC work",
        "Unit": "m3",
        "Quantity": 0.0,
        "Rate (NPR)": 0.0,
        "Amount (NPR)": 0.0
    },
    {
        "Item No.": 3,
        "Description": "RCC work",
        "Unit": "m3",
        "Quantity": 0.0,
        "Rate (NPR)": 0.0,
        "Amount (NPR)": 0.0
    },
    {
        "Item No.": 4,
        "Description": "Brick masonry",
        "Unit": "m3",
        "Quantity": 0.0,
        "Rate (NPR)": 0.0,
        "Amount (NPR)": 0.0
    },
]

DEFAULT_ACTIVITIES = [
    {
        "Activity": "Site clearance",
        "Start Date": date.today().isoformat(),
        "Duration (days)": 3,
        "Progress (%)": 0
    },
    {
        "Activity": "Excavation",
        "Start Date": date.today().isoformat(),
        "Duration (days)": 7,
        "Progress (%)": 0
    },
    {
        "Activity": "Foundation",
        "Start Date": (date.today() + timedelta(days=7)).isoformat(),
        "Duration (days)": 14,
        "Progress (%)": 0
    },
]

DEFAULT_EXPENSES = [
    {
        "Date": date.today().isoformat(),
        "Category": "Material",
        "Description": "Example entry - edit or delete",
        "Quantity": 0.0,
        "Unit": "item",
        "Rate (NPR)": 0.0,
        "Amount (NPR)": 0.0,
        "Paid To": ""
    }
]


# =========================================================
# INITIALIZATION
# =========================================================

def new_project(name="New Construction Project"):
    pid = str(uuid.uuid4())[:8]
    return {
        "id": pid,
        "name": name,
        "client": "",
        "location": "",
        "engineer": "",
        "date": date.today().isoformat(),
        "description": "",
        "overhead": 5.0,
        "contingency": 3.0,
        "vat": 13.0,
        "boq": [x.copy() for x in DEFAULT_BOQ],
        "activities": [x.copy() for x in DEFAULT_ACTIVITIES],
        "expenses": [x.copy() for x in DEFAULT_EXPENSES],
        "takeoff": []
    }


if "projects" not in st.session_state:
    p = new_project("My First Project")
    st.session_state.projects = {p["id"]: p}
    st.session_state.active_project = p["id"]

if "rates" not in st.session_state:
    st.session_state.rates = [x.copy() for x in DEFAULT_RATES]

if "company" not in st.session_state:
    st.session_state.company = {
        "name": "CivilAI Nepal",
        "address": "Nepal",
        "phone": "",
        "email": "",
        "pan": "",
        "registration": "",
        "engineer": "",
        "quotation_prefix": "CAN",
        "quotation_number": 1
    }

if "quotation_terms" not in st.session_state:
    st.session_state.quotation_terms = (
        "1. This quotation is based on the quantities and rates shown.\n"
        "2. Actual site conditions may affect the final cost.\n"
        "3. Payment terms shall be agreed between the parties.\n"
        "4. All measurements should be verified before execution."
    )

if "company_logo" not in st.session_state:
    st.session_state.company_logo = None


# =========================================================
# CURRENT PROJECT
# =========================================================

projects = st.session_state.projects

if not projects:
    p = new_project()
    projects[p["id"]] = p
    st.session_state.active_project = p["id"]

if st.session_state.active_project not in projects:
    st.session_state.active_project = list(projects.keys())[0]

active_id = st.session_state.active_project
project = projects[active_id]


# =========================================================
# GENERAL HELPERS
# =========================================================

def money(value):
    try:
        return f"NPR {float(value):,.2f}"
    except Exception:
        return "NPR 0.00"


def numeric_column(df, name):
    df[name] = pd.to_numeric(df[name], errors="coerce").fillna(0)
    return df


def clean_boq(data):
    columns = [
        "Item No.", "Description", "Unit",
        "Quantity", "Rate (NPR)", "Amount (NPR)"
    ]

    df = pd.DataFrame(data)

    for col in columns:
        if col not in df.columns:
            df[col] = 0 if col in [
                "Item No.", "Quantity", "Rate (NPR)", "Amount (NPR)"
            ] else ""

    df = df[columns].copy()

    for col in ["Item No.", "Quantity", "Rate (NPR)"]:
        df = numeric_column(df, col)

    df["Amount (NPR)"] = df["Quantity"] * df["Rate (NPR)"]
    return df


def clean_expenses(data):
    columns = [
        "Date", "Category", "Description", "Quantity",
        "Unit", "Rate (NPR)", "Amount (NPR)", "Paid To"
    ]

    df = pd.DataFrame(data)

    for col in columns:
        if col not in df.columns:
            df[col] = 0 if col in [
                "Quantity", "Rate (NPR)", "Amount (NPR)"
            ] else ""

    df = df[columns].copy()

    for col in ["Quantity", "Rate (NPR)"]:
        df = numeric_column(df, col)

    df["Amount (NPR)"] = df["Quantity"] * df["Rate (NPR)"]
    return df


def clean_activities(data):
    columns = [
        "Activity", "Start Date", "Duration (days)", "Progress (%)"
    ]

    df = pd.DataFrame(data)

    for col in columns:
        if col not in df.columns:
            df[col] = 0 if col in [
                "Duration (days)", "Progress (%)"
            ] else ""

    df = df[columns].copy()
    df = numeric_column(df, "Duration (days)")
    df = numeric_column(df, "Progress (%)")
    df["Progress (%)"] = df["Progress (%)"].clip(0, 100)
    return df


def project_costs(p):
    df = clean_boq(p.get("boq", []))
    direct = float(df["Amount (NPR)"].sum())

    overhead = direct * float(p.get("overhead", 5)) / 100
    contingency = direct * float(p.get("contingency", 3)) / 100
    subtotal = direct + overhead + contingency
    vat = subtotal * float(p.get("vat", 13)) / 100

    return {
        "direct": direct,
        "overhead": overhead,
        "contingency": contingency,
        "subtotal": subtotal,
        "vat": vat,
        "grand_total": subtotal + vat,
        "boq": df
    }


def expense_total(p):
    df = clean_expenses(p.get("expenses", []))
    return float(df["Amount (NPR)"].sum())


def safe_date(value):
    try:
        return date.fromisoformat(str(value))
    except Exception:
        return date.today()


# =========================================================
# PDF REPORT HELPERS
# =========================================================

def add_pdf_header(story, title):
    styles = getSampleStyleSheet()
    company = st.session_state.company

    story.append(Paragraph(
        escape(company.get("name", "CivilAI Nepal")),
        styles["Title"]
    ))

    contact = " | ".join([
        str(company.get("address", "")),
        str(company.get("phone", "")),
        str(company.get("email", ""))
    ])

    story.append(Paragraph(escape(contact), styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph(escape(title), styles["Heading2"]))
    story.append(Spacer(1, 12))


def pdf_table(data, widths):
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return table


def make_estimate_pdf(p):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=30, leftMargin=30,
        topMargin=35, bottomMargin=35
    )

    styles = getSampleStyleSheet()
    story = []
    add_pdf_header(story, "PROJECT COST ESTIMATE")

    result = project_costs(p)

    info = [
        ["Project", str(p.get("name", ""))],
        ["Client", str(p.get("client", ""))],
        ["Location", str(p.get("location", ""))],
        ["Prepared By", str(p.get("engineer", ""))],
        ["Date", str(p.get("date", ""))]
    ]

    story.append(pdf_table(info, [110, 390]))
    story.append(Spacer(1, 14))
    story.append(Paragraph("Bill of Quantities", styles["Heading2"]))

    rows = [[
        "No.", "Description", "Unit",
        "Qty", "Rate", "Amount"
    ]]

    for _, r in result["boq"].iterrows():
        rows.append([
            str(r["Item No."]),
            Paragraph(escape(str(r["Description"])), styles["BodyText"]),
            str(r["Unit"]),
            f'{r["Quantity"]:,.2f}',
            f'{r["Rate (NPR)"]:,.2f}',
            f'{r["Amount (NPR)"]:,.2f}'
        ])

    story.append(pdf_table(rows, [30, 175, 40, 55, 85, 95]))
    story.append(Spacer(1, 14))

    summary = [
        ["Cost Description", "Amount (NPR)"],
        ["Direct Cost", f'{result["direct"]:,.2f}'],
        ["Overhead", f'{result["overhead"]:,.2f}'],
        ["Contingency", f'{result["contingency"]:,.2f}'],
        ["Subtotal", f'{result["subtotal"]:,.2f}'],
        ["VAT", f'{result["vat"]:,.2f}'],
        ["Grand Total", f'{result["grand_total"]:,.2f}']
    ]

    story.append(Paragraph("Cost Summary", styles["Heading2"]))
    story.append(pdf_table(summary, [300, 180]))
    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Note: This is an indicative estimate. Verify drawings, "
        "quantities, rates, specifications and tax treatment before "
        "contractual use.",
        styles["Italic"]
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def make_quotation_pdf(p, terms, quotation_no):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=40, leftMargin=40,
        topMargin=35, bottomMargin=35
    )

    styles = getSampleStyleSheet()
    story = []
    add_pdf_header(story, "CONSTRUCTION WORK QUOTATION")

    result = project_costs(p)

    info = [
        ["Quotation Number", quotation_no],
        ["Date", date.today().isoformat()],
        ["Project", str(p.get("name", ""))],
        ["Client", str(p.get("client", ""))],
        ["Location", str(p.get("location", ""))]
    ]

    story.append(pdf_table(info, [130, 350]))
    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "We are pleased to submit the following estimated "
        "construction cost for your consideration.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 12))

    summary = [
        ["Description", "Amount (NPR)"],
        ["Direct BOQ Cost", f'{result["direct"]:,.2f}'],
        ["Overhead", f'{result["overhead"]:,.2f}'],
        ["Contingency", f'{result["contingency"]:,.2f}'],
        ["VAT", f'{result["vat"]:,.2f}'],
        ["TOTAL QUOTATION", f'{result["grand_total"]:,.2f}']
    ]

    story.append(pdf_table(summary, [300, 180]))
    story.append(Spacer(1, 18))
    story.append(Paragraph("Terms and Conditions", styles["Heading2"]))

    for line in terms.splitlines():
        if line.strip():
            story.append(Paragraph(escape(line), styles["BodyText"]))
            story.append(Spacer(1, 5))

    story.append(Spacer(1, 25))
    story.append(Paragraph("Prepared By: __________________________", styles["BodyText"]))
    story.append(Spacer(1, 15))
    story.append(Paragraph("Client Approval: ________________________", styles["BodyText"]))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


# =========================================================
# HEADER
# =========================================================

company = st.session_state.company

st.markdown(f"""
<div class="hero">
<h1>🏗️ {escape(company.get("name", "CivilAI Nepal"))}</h1>
<p>Advanced Civil Engineering • BOQ • Project Management • Cost Estimation</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.header("Project Workspace")

    ids = list(st.session_state.projects.keys())
    selected = st.selectbox(
        "Select Active Project",
        ids,
        index=ids.index(st.session_state.active_project),
        format_func=lambda x: st.session_state.projects[x]["name"]
    )

    if selected != st.session_state.active_project:
        st.session_state.active_project = selected
        st.rerun()

    st.divider()
    st.caption("Currency: NPR")
    st.caption("CivilAI Nepal - Phase 3")


# =========================================================
# TABS
# =========================================================

tabs = st.tabs([
    "Dashboard",
    "Projects",
    "BOQ",
    "Cost Estimator",
    "Materials",
    "Nepal Rates",
    "PDF Reports",
    "Quotation",
    "Drawing Takeoff",
    "Schedule",
    "Expenses",
    "Company Settings"
])


# =========================================================
# TAB 1: DASHBOARD
# =========================================================

with tabs[0]:
    st.header("Project Dashboard")

    result = project_costs(project)
    spent = expense_total(project)

    a, b, c, d = st.columns(4)
    a.metric("Estimated Cost", money(result["grand_total"]))
    b.metric("Actual Expenses", money(spent))
    c.metric("Budget Balance", money(result["grand_total"] - spent))
    c4 = len(clean_boq(project.get("boq", [])))
    d.metric("BOQ Items", c4)

    st.subheader("Project Details")

    left, right = st.columns(2)

    with left:
        st.write("**Project:**", project["name"])
        st.write("**Client:**", project.get("client", ""))
        st.write("**Location:**", project.get("location", ""))

    with right:
        st.write("**Engineer:**", project.get("engineer", ""))
        st.write("**Start / Project Date:**", project.get("date", ""))
        st.write("**Expenses Recorded:**", len(project.get("expenses", [])))

    st.subheader("Estimated Cost Breakdown")

    breakdown = pd.DataFrame({
        "Cost Component": ["Direct Cost", "Overhead", "Contingency", "VAT"],
        "Amount": [
            result["direct"],
            result["overhead"],
            result["contingency"],
            result["vat"]
        ]
    })

    if result["grand_total"] > 0:
        st.bar_chart(breakdown.set_index("Cost Component"))
    else:
        st.info("Enter BOQ quantities and rates to view cost breakdown.")

    st.subheader("Recent Expenses")
    exp_df = clean_expenses(project.get("expenses", []))
    st.dataframe(exp_df.tail(5), use_container_width=True, hide_index=True)


# =========================================================
# TAB 2: PROJECTS
# =========================================================

with tabs[1]:
    st.header("Project Management")

    st.subheader("Create Project")

    new_name = st.text_input(
        "New project name",
        placeholder="Example: Kathmandu Residential Building",
        key="create_project_name"
    )

    if st.button("Create New Project"):
        if new_name.strip():
            p = new_project(new_name.strip())
            st.session_state.projects[p["id"]] = p
            st.session_state.active_project = p["id"]
            st.success("Project created.")
            st.rerun()
        else:
            st.warning("Enter a project name.")

    st.divider()
    st.subheader("Edit Current Project")

    with st.form("project_form"):
        pname = st.text_input("Project Name", value=project["name"])
        client = st.text_input("Client Name", value=project.get("client", ""))
        location = st.text_input("Project Location", value=project.get("location", ""))
        engineer = st.text_input("Prepared By", value=project.get("engineer", ""))
        pdate = st.text_input("Project Date (YYYY-MM-DD)", value=project.get("date", ""))
        desc = st.text_area("Description", value=project.get("description", ""))

        save_project = st.form_submit_button("Save Project Details")

        if save_project:
            project["name"] = pname.strip() or "Untitled Project"
            project["client"] = client
            project["location"] = location
            project["engineer"] = engineer
            project["date"] = pdate
            project["description"] = desc
            st.success("Project details saved.")
            st.rerun()

    st.divider()
    st.subheader("Backup and Restore")

    backup = {
        "application": "CivilAI Nepal",
        "backup_date": datetime.now().isoformat(),
        "projects": st.session_state.projects,
        "rates": st.session_state.rates,
        "company": st.session_state.company
    }

    st.download_button(
        "Download All Projects Backup (JSON)",
        data=json.dumps(backup, indent=2),
        file_name="CivilAI_Nepal_Phase3_Backup.json",
        mime="application/json"
    )

    uploaded = st.file_uploader(
        "Upload an earlier CivilAI JSON backup",
        type=["json"],
        key="restore_phase3"
    )

    if uploaded is not None and st.button("Restore Backup"):
        try:
            data = json.load(uploaded)
            restored = data.get("projects")

            if not isinstance(restored, dict) or not restored:
                raise ValueError("Backup contains no projects.")

            st.session_state.projects = restored
            st.session_state.active_project = list(restored.keys())[0]

            if isinstance(data.get("rates"), list):
                st.session_state.rates = data["rates"]

            if isinstance(data.get("company"), dict):
                st.session_state.company = data["company"]

            st.success("Backup restored.")
            st.rerun()

        except Exception as e:
            st.error(f"Restore failed: {e}")

    st.divider()
    st.subheader("Delete Current Project")

    if len(st.session_state.projects) > 1:
        confirm = st.checkbox("Confirm deletion of this project")

        if st.button("Delete Project", disabled=not confirm):
            del st.session_state.projects[active_id]
            st.session_state.active_project = list(
                st.session_state.projects.keys()
            )[0]
            st.rerun()
    else:
        st.info("Create another project before deleting this one.")


# =========================================================
# TAB 3: BOQ
# =========================================================

with tabs[2]:
    st.header("Advanced Bill of Quantities")

    boq = clean_boq(project.get("boq", DEFAULT_BOQ))

    edited = st.data_editor(
        boq,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"phase3_boq_{active_id}",
        column_config={
            "Item No.": st.column_config.NumberColumn("Item No.", min_value=1, step=1),
            "Description": st.column_config.TextColumn("Description"),
            "Unit": st.column_config.TextColumn("Unit"),
            "Quantity": st.column_config.NumberColumn("Quantity", min_value=0.0, format="%.3f"),
            "Rate (NPR)": st.column_config.NumberColumn("Rate (NPR)", min_value=0.0, format="%.2f"),
            "Amount (NPR)": st.column_config.NumberColumn("Amount (NPR)", disabled=True, format="%.2f")
        }
    )

    edited = clean_boq(edited)

    st.metric("BOQ Direct Cost", money(edited["Amount (NPR)"].sum()))

    if st.button("Save BOQ"):
        project["boq"] = edited.to_dict(orient="records")
        st.success("BOQ saved.")
        st.rerun()

    st.download_button(
        "Download BOQ CSV",
        data=edited.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_BOQ.csv",
        mime="text/csv"
    )


# =========================================================
# TAB 4: COST ESTIMATOR
# =========================================================

with tabs[3]:
    st.header("Project Cost Estimator")

    x, y, z = st.columns(3)

    with x:
        project["overhead"] = st.number_input(
            "Overhead (%)", 0.0, 100.0,
            float(project.get("overhead", 5)), 0.5
        )

    with y:
        project["contingency"] = st.number_input(
            "Contingency (%)", 0.0, 100.0,
            float(project.get("contingency", 3)), 0.5
        )

    with z:
        project["vat"] = st.number_input(
            "VAT (%)", 0.0, 100.0,
            float(project.get("vat", 13)), 0.5
        )

    result = project_costs(project)

    st.subheader("Cost Summary")

    for label, key in [
        ("Direct Cost", "direct"),
        ("Overhead", "overhead"),
        ("Contingency", "contingency"),
        ("Subtotal", "subtotal"),
        ("VAT", "vat"),
        ("Grand Total", "grand_total")
    ]:
        st.write(f"**{label}:** {money(result[key])}")

    st.success(f"Estimated Project Cost: {money(result['grand_total'])}")

    st.caption(
        "VAT is calculated using a simplified percentage assumption. "
        "Confirm applicable Nepal tax treatment before issuing a quotation."
    )


# =========================================================
# TAB 5: MATERIAL CALCULATORS
# =========================================================

with tabs[4]:
    st.header("Construction Material Calculators")

    rate_lookup = {
        str(row.get("Material", "")): float(row.get("Rate", 0))
        for row in st.session_state.rates
    }

    concrete, brick = st.tabs(["Concrete Calculator", "Brickwork Calculator"])

    with concrete:
        st.subheader("Concrete Material Calculation")

        c1, c2 = st.columns(2)

        with c1:
            length = st.number_input("Length (m)", 0.0, value=5.0, key="c_length")
            width = st.number_input("Width (m)", 0.0, value=4.0, key="c_width")
            depth = st.number_input("Depth (m)", 0.0, value=0.15, key="c_depth")

        with c2:
            cr = st.number_input("Cement ratio", 1, value=1, key="c_cr")
            sr = st.number_input("Sand ratio", 0, value=2, key="c_sr")
            ar = st.number_input("Aggregate ratio", 0, value=4, key="c_ar")
            dry = st.number_input("Dry volume factor", 1.0, value=1.54, key="c_dry")

        if st.button("Calculate Concrete", key="calc_concrete"):
            wet = length * width * depth
            total_ratio = cr + sr + ar

            if total_ratio <= 0:
                st.error("Invalid mix ratio.")
            else:
                dry_volume = wet * dry
                cement_bags = (dry_volume * cr / total_ratio) / 0.0347
                sand_volume = dry_volume * sr / total_ratio
                aggregate_volume = dry_volume * ar / total_ratio

                material_df = pd.DataFrame([
                    ["Cement", cement_bags, "bag", cement_bags * rate_lookup.get("Cement", 0)],
                    ["Sand", sand_volume, "m3", sand_volume * rate_lookup.get("Sand", 0)],
                    ["Aggregate", aggregate_volume, "m3", aggregate_volume * rate_lookup.get("Aggregate", 0)]
                ], columns=["Material", "Quantity", "Unit", "Estimated Cost (NPR)"])

                st.metric("Wet Concrete", f"{wet:.3f} m³")
                st.dataframe(material_df, use_container_width=True, hide_index=True)
                st.metric("Material Cost", money(material_df["Estimated Cost (NPR)"].sum()))

    with brick:
        st.subheader("Brickwork Material Calculation")

        a, b = st.columns(2)

        with a:
            wl = st.number_input("Wall length (m)", 0.0, value=5.0, key="w_l")
            wh = st.number_input("Wall height (m)", 0.0, value=3.0, key="w_h")
            wt = st.number_input("Wall thickness (m)", 0.0, value=0.23, key="w_t")
            wastage = st.number_input("Brick wastage (%)", 0.0, value=5.0, key="w_w")

        with b:
            bl = st.number_input("Brick length (mm)", 1.0, value=230.0, key="w_bl")
            bw = st.number_input("Brick width (mm)", 1.0, value=110.0, key="w_bw")
            bh = st.number_input("Brick height (mm)", 1.0, value=75.0, key="w_bh")
            joint = st.number_input("Mortar joint (mm)", 0.0, value=10.0, key="w_j")

        mr1, mr2 = st.columns(2)
        with mr1:
            mcr = st.number_input("Mortar cement ratio", 1, value=1, key="w_mcr")
        with mr2:
            msr = st.number_input("Mortar sand ratio", 1, value=6, key="w_msr")

        if st.button("Calculate Brickwork"):
            wall_volume = wl * wh * wt
            brick_volume = (
                (bl + joint) * (bw + joint) * (bh + joint)
            ) / 1_000_000_000

            if brick_volume <= 0 or mcr + msr <= 0:
                st.error("Check dimensions and mortar ratio.")
            else:
                bricks = wall_volume / brick_volume
                bricks *= 1 + wastage / 100

                solid_brick_volume = (
                    bricks * bl * bw * bh / 1_000_000_000
                )

                mortar = max(0, wall_volume - solid_brick_volume) * 1.33
                cement_volume = mortar * mcr / (mcr + msr)
                sand_volume = mortar * msr / (mcr + msr)
                cement_bags = cement_volume / 0.0347

                rows = [
                    ["Bricks", bricks, "piece", bricks * rate_lookup.get("Bricks", 0)],
                    ["Cement", cement_bags, "bag", cement_bags * rate_lookup.get("Cement", 0)],
                    ["Sand", sand_volume, "m3", sand_volume * rate_lookup.get("Sand", 0)]
                ]

                out = pd.DataFrame(
                    rows,
                    columns=["Material", "Quantity", "Unit", "Estimated Cost (NPR)"]
                )

                st.metric("Wall Volume", f"{wall_volume:.3f} m³")
                st.dataframe(out, use_container_width=True, hide_index=True)
                st.metric("Material Cost", money(out["Estimated Cost (NPR)"].sum()))

    st.caption(
        "These are indicative calculations. Verify mix design, brick size, "
        "joint thickness, wastage and site conditions."
    )


# =========================================================
# TAB 6: NEPAL RATE DATABASE
# =========================================================

with tabs[5]:
    st.header("Nepal Construction Rate Database")

    st.warning(
        "Sample rates only. These are not official government rates. "
        "Update rates using current supplier quotations and local schedules."
    )

    rates_df = pd.DataFrame(st.session_state.rates)

    edited_rates = st.data_editor(
        rates_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="phase3_rates",
        column_config={
            "Material": st.column_config.TextColumn("Material"),
            "Unit": st.column_config.TextColumn("Unit"),
            "Rate": st.column_config.NumberColumn("Rate (NPR)", min_value=0.0)
        }
    )

    if st.button("Save Rate Database"):
        edited_rates["Rate"] = pd.to_numeric(
            edited_rates["Rate"], errors="coerce"
        ).fillna(0)
        st.session_state.rates = edited_rates.to_dict(orient="records")
        st.success("Rates saved.")
        st.rerun()

    st.download_button(
        "Download Rates CSV",
        data=edited_rates.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Nepal_Rates.csv",
        mime="text/csv"
    )


# =========================================================
# TAB 7: PDF REPORTS
# =========================================================

with tabs[6]:
    st.header("Professional PDF Reports")

    result = project_costs(project)
    st.metric("Project Estimate", money(result["grand_total"]))

    st.write("Your estimate report includes project information, BOQ and cost summary.")

    if st.button("Prepare Estimate PDF"):
        try:
            pdf = make_estimate_pdf(project)
            st.download_button(
                "Download Estimate PDF",
                data=pdf,
                file_name="CivilAI_Nepal_Estimate.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"PDF error: {e}")

    st.download_button(
        "Download BOQ CSV",
        data=result["boq"].to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Nepal_BOQ.csv",
        mime="text/csv"
    )


# =========================================================
# TAB 8: QUOTATION
# =========================================================

with tabs[7]:
    st.header("Client Quotation Generator")

    company = st.session_state.company
    quotation_no = (
        str(company.get("quotation_prefix", "CAN"))
        + "-"
        + str(company.get("quotation_number", 1)).zfill(4)
    )

    st.write("**Quotation Number:**", quotation_no)
    st.write("**Client:**", project.get("client", ""))
    st.metric("Quotation Amount", money(project_costs(project)["grand_total"]))

    st.text_area(
        "Terms and Conditions",
        key="quotation_terms",
        height=170
    )

    if st.button("Generate Quotation PDF"):
        try:
            pdf = make_quotation_pdf(
                project,
                st.session_state.quotation_terms,
                quotation_no
            )

            st.download_button(
                "Download Client Quotation PDF",
                data=pdf,
                file_name=f"{quotation_no}.pdf",
                mime="application/pdf"
            )

            company["quotation_number"] = int(
                company.get("quotation_number", 1)
            ) + 1

        except Exception as e:
            st.error(f"Quotation generation error: {e}")


# =========================================================
# TAB 9: DRAWING AND QUANTITY TAKEOFF
# =========================================================

with tabs[8]:
    st.header("Drawing and Quantity Takeoff")

    st.write(
        "Upload a PDF drawing to extract selectable text where available. "
        "Use the extracted information to prepare a verified quantity takeoff."
    )

    drawing = st.file_uploader(
        "Upload drawing PDF",
        type=["pdf"],
        key="drawing_pdf"
    )

    if drawing is not None:
        if st.button("Extract PDF Text"):
            try:
                reader = PdfReader(drawing)
                text_pages = []

                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text() or ""
                    text_pages.append(
                        f"PAGE {i + 1}\n{page_text}"
                    )

                extracted = "\n\n".join(text_pages)

                if extracted.strip():
                    st.text_area(
                        "Extracted PDF Text",
                        extracted,
                        height=300
                    )
                    st.download_button(
                        "Download Extracted Text",
                        data=extracted,
                        file_name="drawing_extracted_text.txt",
                        mime="text/plain"
                    )
                else:
                    st.warning(
                        "No selectable text was found. This may be a scanned "
                        "drawing. Enter measurements manually below."
                    )

            except Exception as e:
                st.error(f"Could not read PDF: {e}")

    st.divider()
    st.subheader("Manual Quantity Takeoff Worksheet")

    takeoff_df = pd.DataFrame(
        project.get("takeoff", []),
        columns=[
            "Drawing Reference", "Description", "Unit",
            "Length", "Width", "Height / Depth", "Quantity"
        ]
    )

    if takeoff_df.empty:
        takeoff_df = pd.DataFrame([{
            "Drawing Reference": "",
            "Description": "",
            "Unit": "m3",
            "Length": 0.0,
            "Width": 0.0,
            "Height / Depth": 0.0,
            "Quantity": 0.0
        }])

    edited_takeoff = st.data_editor(
        takeoff_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"takeoff_{active_id}"
    )

    for col in ["Length", "Width", "Height / Depth", "Quantity"]:
        if col in edited_takeoff.columns:
            edited_takeoff[col] = pd.to_numeric(
                edited_takeoff[col], errors="coerce"
            ).fillna(0)

    if st.button("Calculate and Save Takeoff"):
        edited_takeoff["Quantity"] = (
            edited_takeoff["Length"]
            * edited_takeoff["Width"]
            * edited_takeoff["Height / Depth"]
        )

        project["takeoff"] = edited_takeoff.to_dict(orient="records")
        st.success("Takeoff worksheet saved.")
        st.rerun()

    st.info(
        "PDF text extraction does not measure drawing geometry. "
        "Scanned drawings and dimensions must be checked manually. "
        "Verify scale, units, drawing revisions and all measurements."
    )


# =========================================================
# TAB 10: PROJECT SCHEDULE
# =========================================================

with tabs[9]:
    st.header("Construction Project Schedule")

    schedule = clean_activities(project.get("activities", DEFAULT_ACTIVITIES))

    edited_schedule = st.data_editor(
        schedule,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"schedule_{active_id}",
        column_config={
            "Activity": st.column_config.TextColumn("Activity"),
            "Start Date": st.column_config.TextColumn("Start Date YYYY-MM-DD"),
            "Duration (days)": st.column_config.NumberColumn(
                "Duration (days)", min_value=0, step=1
            ),
            "Progress (%)": st.column_config.NumberColumn(
                "Progress (%)", min_value=0, max_value=100, step=5
            )
        }
    )

    edited_schedule = clean_activities(edited_schedule)

    if st.button("Save Project Schedule"):
        project["activities"] = edited_schedule.to_dict(orient="records")
        st.success("Project schedule saved.")
        st.rerun()

    st.subheader("Activity Completion")

    if not edited_schedule.empty:
        avg_progress = float(edited_schedule["Progress (%)"].mean())
        st.metric("Average Activity Progress", f"{avg_progress:.1f}%")

        st.bar_chart(
            edited_schedule.set_index("Activity")[["Progress (%)"]]
        )

        schedule_output = edited_schedule.copy()
        schedule_output["End Date"] = schedule_output.apply(
            lambda r: (
                safe_date(r["Start Date"])
                + timedelta(days=max(0, int(r["Duration (days)"])) - 1)
            ).isoformat(),
            axis=1
        )

        st.dataframe(
            schedule_output,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Schedule CSV",
            data=schedule_output.to_csv(index=False).encode("utf-8"),
            file_name="CivilAI_Project_Schedule.csv",
            mime="text/csv"
        )


# =========================================================
# TAB 11: EXPENSES AND PAYMENTS
# =========================================================

with tabs[10]:
    st.header("Project Expense and Payment Tracking")

    expense_df = clean_expenses(project.get("expenses", []))

    edited_expenses = st.data_editor(
        expense_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"expenses_{active_id}",
        column_config={
            "Date": st.column_config.TextColumn("Date YYYY-MM-DD"),
            "Category": st.column_config.SelectboxColumn(
                "Category",
                options=[
                    "Material", "Labour", "Equipment",
                    "Transport", "Other"
                ]
            ),
            "Description": st.column_config.TextColumn("Description"),
            "Quantity": st.column_config.NumberColumn("Quantity", min_value=0.0),
            "Unit": st.column_config.TextColumn("Unit"),
            "Rate (NPR)": st.column_config.NumberColumn("Rate (NPR)", min_value=0.0),
            "Amount (NPR)": st.column_config.NumberColumn(
                "Amount (NPR)", disabled=True
            ),
            "Paid To": st.column_config.TextColumn("Paid To / Supplier")
        }
    )

    edited_expenses = clean_expenses(edited_expenses)

    total_expenses = float(edited_expenses["Amount (NPR)"].sum())
    estimate = project_costs(project)["grand_total"]

    e1, e2, e3 = st.columns(3)
    e1.metric("Total Expenses", money(total_expenses))
    e2.metric("Estimated Budget", money(estimate))
    e3.metric("Budget Remaining", money(estimate - total_expenses))

    if st.button("Save Expenses"):
        project["expenses"] = edited_expenses.to_dict(orient="records")
        st.success("Expenses saved.")
        st.rerun()

    st.download_button(
        "Download Expense Report CSV",
        data=edited_expenses.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Project_Expenses.csv",
        mime="text/csv"
    )

    if not edited_expenses.empty:
        st.subheader("Expense Category Summary")
        category_summary = (
            edited_expenses.groupby("Category")["Amount (NPR)"]
            .sum()
            .reset_index()
        )
        st.bar_chart(
            category_summary.set_index("Category")
        )


# =========================================================
# TAB 12: COMPANY SETTINGS
# =========================================================

with tabs[11]:
    st.header("Company Profile and Branding")

    company = st.session_state.company

    with st.form("company_settings_form"):
        company_name = st.text_input(
            "Company / Consultancy Name",
            value=company.get("name", "")
        )

        company_address = st.text_area(
            "Company Address",
            value=company.get("address", "")
        )

        phone = st.text_input(
            "Phone Number",
            value=company.get("phone", "")
        )

        email = st.text_input(
            "Email Address",
            value=company.get("email", "")
        )

        pan = st.text_input(
            "PAN / VAT Number",
            value=company.get("pan", "")
        )

        registration = st.text_input(
            "Company Registration Number",
            value=company.get("registration", "")
        )

        engineer_name = st.text_input(
            "Responsible Engineer",
            value=company.get("engineer", "")
        )

        prefix = st.text_input(
            "Quotation Number Prefix",
            value=company.get("quotation_prefix", "CAN")
        )

        qnumber = st.number_input(
            "Next Quotation Number",
            min_value=1,
            value=int(company.get("quotation_number", 1)),
            step=1
        )

        save_company = st.form_submit_button("Save Company Profile")

        if save_company:
            st.session_state.company = {
                "name": company_name,
                "address": company_address,
                "phone": phone,
                "email": email,
                "pan": pan,
                "registration": registration,
                "engineer": engineer_name,
                "quotation_prefix": prefix or "CAN",
                "quotation_number": int(qnumber)
            }

            st.success("Company profile saved.")
            st.rerun()

    st.divider()
    st.subheader("Company Logo")

    logo = st.file_uploader(
        "Upload company logo (PNG or JPG)",
        type=["png", "jpg", "jpeg"],
        key="company_logo_upload"
    )

    if logo is not None:
        st.session_state.company_logo = logo.getvalue()
        st.image(st.session_state.company_logo, width=180)
        st.success("Logo loaded for this session.")

    elif st.session_state.company_logo:
        st.image(st.session_state.company_logo, width=180)

    st.caption(
        "Company details and logo are held in the current app session. "
        "Keep your information in a separate backup because a server restart "
        "can clear session data."
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<center>
<b>CivilAI Nepal - Advanced Construction Management Edition</b><br>
Built for Nepal 🇳🇵<br>
BOQ • Cost Estimation • Project Management • Quantity Takeoff
</center>
""", unsafe_allow_html=True)

st.caption(
    "Engineering disclaimer: This application provides indicative "
    "calculations and project records. It does not replace approved "
    "drawings, structural design, professional engineering judgement, "
    "verified site measurements, specifications or official rate analysis."
)
