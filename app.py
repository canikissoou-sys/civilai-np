import streamlit as st
import pandas as pd
import json
import io
import uuid
from datetime import datetime
from html import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# =========================================================
# CIVILAI NEPAL - PROFESSIONAL CONSTRUCTION MANAGEMENT
# =========================================================

st.set_page_config(
    page_title="CivilAI Nepal",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #12345a;
}
.subtitle {
    color: #526477;
    font-size: 15px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e5eaf0;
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


def new_project(name="New Construction Project"):
    project_id = str(uuid.uuid4())[:8]
    return {
        "id": project_id,
        "name": name,
        "client": "",
        "location": "",
        "engineer": "",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "description": "",
        "overhead": 5.0,
        "contingency": 3.0,
        "vat": 13.0,
        "boq": DEFAULT_BOQ.copy()
    }


# =========================================================
# SESSION STATE
# =========================================================

if "projects" not in st.session_state:
    first = new_project("My First Project")
    st.session_state.projects = {first["id"]: first}
    st.session_state.active_project = first["id"]

if "rates" not in st.session_state:
    st.session_state.rates = DEFAULT_RATES.copy()

if "quotation_terms" not in st.session_state:
    st.session_state.quotation_terms = (
        "1. This quotation is based on the quantities and rates shown.\n"
        "2. Actual site conditions may affect the final cost.\n"
        "3. Payment terms shall be agreed between the parties.\n"
        "4. All measurements should be verified before execution."
    )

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
# HELPER FUNCTIONS
# =========================================================

def money(value):
    try:
        return f"NPR {float(value):,.2f}"
    except Exception:
        return "NPR 0.00"


def clean_boq(data):
    df = pd.DataFrame(data)

    required = [
        "Item No.",
        "Description",
        "Unit",
        "Quantity",
        "Rate (NPR)",
        "Amount (NPR)"
    ]

    for col in required:
        if col not in df.columns:
            df[col] = 0 if col != "Description" and col != "Unit" else ""

    df = df[required].copy()

    for col in ["Quantity", "Rate (NPR)", "Amount (NPR)"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["Amount (NPR)"] = (
        df["Quantity"] * df["Rate (NPR)"]
    )

    return df


def project_costs(p):
    df = clean_boq(p.get("boq", []))
    direct = float(df["Amount (NPR)"].sum())

    overhead = direct * float(p.get("overhead", 5)) / 100
    contingency = direct * float(p.get("contingency", 3)) / 100

    subtotal = direct + overhead + contingency
    vat = subtotal * float(p.get("vat", 13)) / 100
    grand_total = subtotal + vat

    return {
        "direct": direct,
        "overhead": overhead,
        "contingency": contingency,
        "subtotal": subtotal,
        "vat": vat,
        "grand_total": grand_total,
        "boq": df
    }


def make_pdf(p):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(
        "<b>CIVILAI NEPAL</b>",
        styles["Title"]
    ))
    story.append(Paragraph(
        "Construction Cost Estimate and BOQ Report",
        styles["Heading2"]
    ))
    story.append(Spacer(1, 12))

    details = [
        ["Project", escape(str(p.get("name", "")))],
        ["Client", escape(str(p.get("client", "")))],
        ["Location", escape(str(p.get("location", "")))],
        ["Engineer", escape(str(p.get("engineer", "")))],
        ["Date", escape(str(p.get("date", "")))],
    ]

    detail_table = Table(details, colWidths=[110, 390])
    detail_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e8eef5")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(detail_table)
    story.append(Spacer(1, 15))

    result = project_costs(p)
    df = result["boq"]

    story.append(Paragraph("Bill of Quantities", styles["Heading2"]))

    table_data = [[
        "No.", "Description", "Unit",
        "Quantity", "Rate (NPR)", "Amount (NPR)"
    ]]

    for _, row in df.iterrows():
        table_data.append([
            str(row["Item No."]),
            Paragraph(escape(str(row["Description"])), styles["BodyText"]),
            str(row["Unit"]),
            f'{row["Quantity"]:,.2f}',
            f'{row["Rate (NPR)"]:,.2f}',
            f'{row["Amount (NPR)"]:,.2f}'
        ])

    boq_table = Table(
        table_data,
        colWidths=[30, 175, 45, 65, 80, 90],
        repeatRows=1
    )
    boq_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(boq_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Cost Summary", styles["Heading2"]))

    summary = [
        ["Description", "Amount (NPR)"],
        ["Direct Cost", f'{result["direct"]:,.2f}'],
        ["Overhead", f'{result["overhead"]:,.2f}'],
        ["Contingency", f'{result["contingency"]:,.2f}'],
        ["Subtotal", f'{result["subtotal"]:,.2f}'],
        ["VAT", f'{result["vat"]:,.2f}'],
        ["Grand Total", f'{result["grand_total"]:,.2f}'],
    ]

    summary_table = Table(summary, colWidths=[300, 180])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(summary_table)

    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Note: This is an indicative estimate. Verify drawings, "
        "quantities, current local market rates, specifications and "
        "applicable tax requirements before contractual use.",
        styles["Italic"]
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def make_quotation_pdf(p, terms):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    result = project_costs(p)

    story.append(Paragraph(
        "<b>CIVILAI NEPAL</b>",
        styles["Title"]
    ))
    story.append(Paragraph(
        "CONSTRUCTION WORK QUOTATION",
        styles["Heading2"]
    ))
    story.append(Spacer(1, 15))

    info = [
        ["Quotation Date", datetime.now().strftime("%Y-%m-%d")],
        ["Project", escape(str(p.get("name", "")))],
        ["Client", escape(str(p.get("client", "")))],
        ["Location", escape(str(p.get("location", "")))],
    ]

    t = Table(info, colWidths=[130, 350])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e8eef5")),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))

    story.append(Paragraph(
        "We are pleased to submit the following estimated "
        "construction cost for your consideration.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 12))

    summary = [
        ["Cost Description", "Amount (NPR)"],
        ["Direct BOQ Cost", f'{result["direct"]:,.2f}'],
        ["Overhead", f'{result["overhead"]:,.2f}'],
        ["Contingency", f'{result["contingency"]:,.2f}'],
        ["VAT", f'{result["vat"]:,.2f}'],
        ["TOTAL QUOTATION", f'{result["grand_total"]:,.2f}'],
    ]

    table = Table(summary, colWidths=[300, 180])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e8eef5")),
    ]))
    story.append(table)
    story.append(Spacer(1, 20))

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

st.markdown(
    '<div class="main-title">🏗️ CivilAI Nepal</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Professional Civil Engineering, BOQ, '
    'Cost Estimation and Project Management Platform</div>',
    unsafe_allow_html=True
)

st.divider()

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.header("🏗️ CivilAI Nepal")

    project_ids = list(st.session_state.projects.keys())

    selected_id = st.selectbox(
        "Active Project",
        project_ids,
        index=project_ids.index(st.session_state.active_project),
        format_func=lambda x: st.session_state.projects[x]["name"]
    )

    if selected_id != st.session_state.active_project:
        st.session_state.active_project = selected_id
        st.rerun()

    st.caption("Current project")
    st.write(project["name"])

    st.divider()
    st.caption("Currency: Nepalese Rupees (NPR)")
    st.caption("Version: Professional Edition")


# =========================================================
# TABS
# =========================================================

tabs = st.tabs([
    "📊 Dashboard",
    "📁 Projects",
    "📋 BOQ",
    "💰 Cost Estimator",
    "🧱 Materials",
    "📈 Nepal Rates",
    "📄 PDF Reports",
    "📝 Quotation"
])


# =========================================================
# TAB 1: DASHBOARD
# =========================================================

with tabs[0]:
    st.header("Project Dashboard")

    result = project_costs(project)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Direct Cost", money(result["direct"]))
    c2.metric("Overhead", money(result["overhead"]))
    c3.metric("VAT", money(result["vat"]))
    c4.metric("Estimated Total", money(result["grand_total"]))

    st.subheader("Current Project Information")

    info1, info2 = st.columns(2)

    with info1:
        st.write("**Project:**", project["name"])
        st.write("**Client:**", project.get("client", ""))
        st.write("**Location:**", project.get("location", ""))

    with info2:
        st.write("**Engineer:**", project.get("engineer", ""))
        st.write("**Date:**", project.get("date", ""))
        st.write("**BOQ Items:**", len(result["boq"]))

    st.subheader("Cost Distribution")

    chart_data = pd.DataFrame({
        "Cost Component": [
            "Direct Cost",
            "Overhead",
            "Contingency",
            "VAT"
        ],
        "Amount (NPR)": [
            result["direct"],
            result["overhead"],
            result["contingency"],
            result["vat"]
        ]
    })

    if result["grand_total"] > 0:
        st.bar_chart(
            chart_data.set_index("Cost Component")
        )
    else:
        st.info("Add BOQ quantities and rates to view the cost chart.")

    st.subheader("BOQ Overview")
    st.dataframe(
        result["boq"],
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# TAB 2: PROJECT MANAGEMENT
# =========================================================

with tabs[1]:
    st.header("Project Management")

    st.subheader("Create a New Project")

    new_name = st.text_input(
        "New project name",
        placeholder="Example: Residential Building - Kathmandu",
        key="new_project_name"
    )

    if st.button("➕ Create Project", use_container_width=True):
        if new_name.strip():
            new_p = new_project(new_name.strip())
            st.session_state.projects[new_p["id"]] = new_p
            st.session_state.active_project = new_p["id"]
            st.success("New project created successfully.")
            st.rerun()
        else:
            st.warning("Please enter a project name.")

    st.divider()
    st.subheader("Edit Current Project Details")

    with st.form("project_details_form"):
        pname = st.text_input("Project Name", value=project["name"])
        client = st.text_input("Client Name", value=project.get("client", ""))
        location = st.text_input("Project Location", value=project.get("location", ""))
        engineer = st.text_input("Prepared By / Engineer", value=project.get("engineer", ""))
        pdate = st.text_input("Project Date (YYYY-MM-DD)", value=project.get("date", ""))
        description = st.text_area(
            "Project Description",
            value=project.get("description", "")
        )

        submitted = st.form_submit_button(
            "Save Project Details",
            use_container_width=True
        )

        if submitted:
            project["name"] = pname.strip() or "Untitled Project"
            project["client"] = client
            project["location"] = location
            project["engineer"] = engineer
            project["date"] = pdate
            project["description"] = description
            st.success("Project details saved.")
            st.rerun()

    st.divider()
    st.subheader("Project Backup and Restore")

    backup_data = {
        "application": "CivilAI Nepal",
        "backup_date": datetime.now().isoformat(),
        "projects": st.session_state.projects,
        "rates": st.session_state.rates
    }

    st.download_button(
        "⬇️ Download All Projects Backup (JSON)",
        data=json.dumps(backup_data, indent=2),
        file_name="civilai_nepal_backup.json",
        mime="application/json",
        use_container_width=True
    )

    uploaded_backup = st.file_uploader(
        "Restore projects from JSON backup",
        type=["json"],
        key="backup_uploader"
    )

    if uploaded_backup is not None:
        if st.button("Restore Backup", use_container_width=True):
            try:
                backup = json.load(uploaded_backup)

                if "projects" not in backup:
                    raise ValueError("This file is not a valid CivilAI backup.")

                restored = backup["projects"]

                if not isinstance(restored, dict) or not restored:
                    raise ValueError("No projects were found in this backup.")

                st.session_state.projects = restored

                if "rates" in backup:
                    st.session_state.rates = backup["rates"]

                st.session_state.active_project = list(restored.keys())[0]
                st.success("Backup restored successfully.")
                st.rerun()

            except Exception as e:
                st.error(f"Could not restore backup: {e}")

    st.divider()
    st.subheader("Delete Current Project")

    if len(st.session_state.projects) > 1:
        confirm_delete = st.checkbox(
            "I understand that deleting this project will remove it from this session."
        )

        if st.button(
            "🗑️ Delete Current Project",
            disabled=not confirm_delete
        ):
            del st.session_state.projects[active_id]
            st.session_state.active_project = list(
                st.session_state.projects.keys()
            )[0]
            st.rerun()
    else:
        st.info("Create another project before deleting this one.")


# =========================================================
# TAB 3: BOQ GENERATOR
# =========================================================

with tabs[2]:
    st.header("Advanced Bill of Quantities")

    st.write(
        "Enter work descriptions, units, quantities and rates. "
        "Amounts are calculated automatically."
    )

    boq_df = clean_boq(project.get("boq", DEFAULT_BOQ))

    edited_boq = st.data_editor(
        boq_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"boq_editor_{active_id}",
        column_config={
            "Item No.": st.column_config.NumberColumn(
                "Item No.", min_value=1, step=1
            ),
            "Description": st.column_config.TextColumn("Description"),
            "Unit": st.column_config.TextColumn("Unit"),
            "Quantity": st.column_config.NumberColumn(
                "Quantity", min_value=0.0, format="%.3f"
            ),
            "Rate (NPR)": st.column_config.NumberColumn(
                "Rate (NPR)", min_value=0.0, format="%.2f"
            ),
            "Amount (NPR)": st.column_config.NumberColumn(
                "Amount (NPR)", format="%.2f", disabled=True
            )
        }
    )

    edited_boq = clean_boq(edited_boq)

    st.metric(
        "BOQ Direct Total",
        money(edited_boq["Amount (NPR)"].sum())
    )

    if st.button("💾 Save BOQ to Current Project", use_container_width=True):
        project["boq"] = edited_boq.to_dict(orient="records")
        st.success("BOQ saved to current project.")
        st.rerun()

    st.download_button(
        "Download BOQ as CSV",
        data=edited_boq.to_csv(index=False).encode("utf-8"),
        file_name="civilai_nepal_boq.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# TAB 4: COST ESTIMATOR
# =========================================================

with tabs[3]:
    st.header("Professional Project Cost Estimator")

    st.write("Set the project cost percentages below.")

    col1, col2, col3 = st.columns(3)

    with col1:
        overhead = st.number_input(
            "Overhead (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(project.get("overhead", 5)),
            step=0.5
        )

    with col2:
        contingency = st.number_input(
            "Contingency (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(project.get("contingency", 3)),
            step=0.5
        )

    with col3:
        vat = st.number_input(
            "VAT (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(project.get("vat", 13)),
            step=0.5
        )

    project["overhead"] = overhead
    project["contingency"] = contingency
    project["vat"] = vat

    result = project_costs(project)

    st.divider()
    st.subheader("Cost Summary")

    a, b = st.columns(2)

    with a:
        st.metric("Direct Cost", money(result["direct"]))
        st.metric("Overhead", money(result["overhead"]))
        st.metric("Contingency", money(result["contingency"]))

    with b:
        st.metric("Subtotal", money(result["subtotal"]))
        st.metric("VAT", money(result["vat"]))
        st.metric("Grand Total", money(result["grand_total"]))

    st.success(
        f"Estimated Project Cost: {money(result['grand_total'])}"
    )

    st.caption(
        "The VAT calculation is a simplified estimate. Confirm the "
        "applicable tax treatment and whether VAT applies to each cost "
        "component before using this estimate commercially."
    )


# =========================================================
# TAB 5: MATERIAL CALCULATORS
# =========================================================

with tabs[4]:
    st.header("Construction Material Calculators")

    concrete_tab, brick_tab = st.tabs([
        "Concrete Calculator",
        "Brickwork Calculator"
    ])

    rate_lookup = {
        row["Material"]: float(row["Rate"])
        for row in st.session_state.rates
    }

    with concrete_tab:
        st.subheader("Concrete Quantity and Material Calculator")

        c1, c2 = st.columns(2)

        with c1:
            length = st.number_input("Length (m)", min_value=0.0, value=5.0)
            width = st.number_input("Width (m)", min_value=0.0, value=4.0)
            depth = st.number_input("Depth / Thickness (m)", min_value=0.0, value=0.15)

        with c2:
            cement_ratio = st.number_input("Cement Ratio", min_value=1, value=1)
            sand_ratio = st.number_input("Sand Ratio", min_value=0, value=2)
            aggregate_ratio = st.number_input("Aggregate Ratio", min_value=0, value=4)
            dry_factor = st.number_input(
                "Dry Volume Factor",
                min_value=1.0,
                value=1.54
            )

        if st.button("Calculate Concrete Materials", key="concrete_calculate"):
            wet_volume = length * width * depth
            dry_volume = wet_volume * dry_factor
            total_ratio = cement_ratio + sand_ratio + aggregate_ratio

            if total_ratio <= 0:
                st.error("Mix ratio must be greater than zero.")
            else:
                cement_volume = dry_volume * cement_ratio / total_ratio
                sand_volume = dry_volume * sand_ratio / total_ratio
                aggregate_volume = dry_volume * aggregate_ratio / total_ratio

                cement_bags = cement_volume / 0.0347

                cement_cost = cement_bags * rate_lookup.get("Cement", 0)
                sand_cost = sand_volume * rate_lookup.get("Sand", 0)
                aggregate_cost = aggregate_volume * rate_lookup.get("Aggregate", 0)

                st.subheader("Concrete Material Results")

                x1, x2, x3 = st.columns(3)
                x1.metric("Wet Concrete", f"{wet_volume:.3f} m³")
                x2.metric("Dry Volume", f"{dry_volume:.3f} m³")
                x3.metric("Cement Bags", f"{cement_bags:.2f}")

                materials = pd.DataFrame([
                    ["Cement", f"{cement_bags:.2f}", "bag", cement_cost],
                    ["Sand", f"{sand_volume:.3f}", "m³", sand_cost],
                    ["Aggregate", f"{aggregate_volume:.3f}", "m³", aggregate_cost],
                ], columns=["Material", "Quantity", "Unit", "Estimated Cost (NPR)"])

                st.dataframe(materials, use_container_width=True, hide_index=True)
                st.metric(
                    "Estimated Material Cost",
                    money(cement_cost + sand_cost + aggregate_cost)
                )

    with brick_tab:
        st.subheader("Brickwork Material Calculator")

        b1, b2 = st.columns(2)

        with b1:
            wall_length = st.number_input(
                "Wall Length (m)", min_value=0.0, value=5.0
            )
            wall_height = st.number_input(
                "Wall Height (m)", min_value=0.0, value=3.0
            )
            wall_thickness = st.number_input(
                "Wall Thickness (m)", min_value=0.0, value=0.23
            )

        with b2:
            brick_length = st.number_input(
                "Brick Length (mm)", min_value=1.0, value=230.0
            )
            brick_width = st.number_input(
                "Brick Width (mm)", min_value=1.0, value=110.0
            )
            brick_height = st.number_input(
                "Brick Height (mm)", min_value=1.0, value=75.0
            )
            joint = st.number_input(
                "Mortar Joint (mm)", min_value=0.0, value=10.0
            )
            brick_wastage = st.number_input(
                "Brick Wastage (%)", min_value=0.0, value=5.0
            )

        mortar_col1, mortar_col2 = st.columns(2)

        with mortar_col1:
            mortar_cement = st.number_input(
                "Mortar Cement Ratio", min_value=1, value=1
            )

        with mortar_col2:
            mortar_sand = st.number_input(
                "Mortar Sand Ratio", min_value=1, value=6
            )

        if st.button("Calculate Brickwork Materials"):
            wall_volume = wall_length * wall_height * wall_thickness

            brick_unit_volume = (
                (brick_length + joint)
                * (brick_width + joint)
                * (brick_height + joint)
            ) / 1_000_000_000

            if brick_unit_volume <= 0:
                st.error("Invalid brick dimensions.")
            else:
                number_bricks = wall_volume / brick_unit_volume
                number_bricks *= (1 + brick_wastage / 100)

                actual_brick_volume = (
                    number_bricks
                    * brick_length
                    * brick_width
                    * brick_height
                    / 1_000_000_000
                )

                mortar_volume = max(
                    0,
                    wall_volume - actual_brick_volume
                ) * 1.33

                ratio_total = mortar_cement + mortar_sand

                cement_vol = mortar_volume * mortar_cement / ratio_total
                sand_vol = mortar_volume * mortar_sand / ratio_total
                cement_bags = cement_vol / 0.0347

                brick_cost = number_bricks * rate_lookup.get("Bricks", 0)
                cement_cost = cement_bags * rate_lookup.get("Cement", 0)
                sand_cost = sand_vol * rate_lookup.get("Sand", 0)

                st.subheader("Brickwork Results")

                r1, r2, r3 = st.columns(3)
                r1.metric("Wall Volume", f"{wall_volume:.3f} m³")
                r2.metric("Bricks", f"{number_bricks:,.0f}")
                r3.metric("Cement Bags", f"{cement_bags:.2f}")

                brick_results = pd.DataFrame([
                    ["Bricks", f"{number_bricks:,.0f}", "piece", brick_cost],
                    ["Cement", f"{cement_bags:.2f}", "bag", cement_cost],
                    ["Sand", f"{sand_vol:.3f}", "m³", sand_cost],
                ], columns=["Material", "Quantity", "Unit", "Estimated Cost (NPR)"])

                st.dataframe(
                    brick_results,
                    use_container_width=True,
                    hide_index=True
                )

                st.metric(
                    "Estimated Material Cost",
                    money(brick_cost + cement_cost + sand_cost)
                )

    st.caption(
        "These calculators use simplified assumptions. Confirm actual "
        "brick sizes, mortar joints, mix design, wastage, site conditions "
        "and specifications before construction."
    )


# =========================================================
# TAB 6: NEPAL RATE DATABASE
# =========================================================

with tabs[5]:
    st.header("Nepal Construction Rate Database")

    st.info(
        "These are editable sample rates, not verified official market rates. "
        "Update them according to your district, supplier quotations and "
        "current market conditions."
    )

    rate_df = pd.DataFrame(st.session_state.rates)

    edited_rates = st.data_editor(
        rate_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="nepal_rate_editor",
        column_config={
            "Material": st.column_config.TextColumn("Material"),
            "Unit": st.column_config.TextColumn("Unit"),
            "Rate": st.column_config.NumberColumn(
                "Rate (NPR)", min_value=0.0, format="%.2f"
            )
        }
    )

    if st.button("💾 Save Nepal Rates", use_container_width=True):
        edited_rates["Rate"] = pd.to_numeric(
            edited_rates["Rate"], errors="coerce"
        ).fillna(0)

        st.session_state.rates = edited_rates.to_dict(orient="records")
        st.success("Rate database updated.")
        st.rerun()

    st.download_button(
        "Download Rate Database CSV",
        data=edited_rates.to_csv(index=False).encode("utf-8"),
        file_name="civilai_nepal_rates.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# TAB 7: PDF REPORTS
# =========================================================

with tabs[6]:
    st.header("Professional PDF Reports")

    report_result = project_costs(project)

    st.subheader("Estimate Summary")
    st.metric(
        "Total Estimated Project Cost",
        money(report_result["grand_total"])
    )

    st.write("The PDF report includes:")
    st.write("- Project and client information")
    st.write("- BOQ item descriptions and quantities")
    st.write("- Item-wise rates and amounts")
    st.write("- Direct cost, overhead and contingency")
    st.write("- VAT and grand total")

    if st.button("Generate Project Estimate PDF", use_container_width=True):
        try:
            pdf_data = make_pdf(project)

            st.download_button(
                "⬇️ Download Project Estimate PDF",
                data=pdf_data,
                file_name="CivilAI_Nepal_Project_Estimate.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"PDF generation failed: {e}")

    st.divider()

    st.subheader("Download Project BOQ")

    boq_export = clean_boq(project.get("boq", []))

    st.download_button(
        "⬇️ Download BOQ CSV",
        data=boq_export.to_csv(index=False).encode("utf-8"),
        file_name="CivilAI_Nepal_Project_BOQ.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# TAB 8: QUOTATION GENERATOR
# =========================================================

with tabs[7]:
    st.header("Professional Quotation Generator")

    st.write(
        "Prepare a quotation using the current project's saved BOQ "
        "and cost percentages."
    )

    st.text_area(
        "Quotation Terms and Conditions",
        key="quotation_terms",
        height=180
    )

    quotation_result = project_costs(project)

    st.subheader("Quotation Amount")
    st.metric(
        "Total Quotation Amount",
        money(quotation_result["grand_total"])
    )

    if st.button("Generate Client Quotation PDF", use_container_width=True):
        try:
            quotation_pdf = make_quotation_pdf(
                project,
                st.session_state.quotation_terms
            )

            st.download_button(
                "⬇️ Download Client Quotation",
                data=quotation_pdf,
                file_name="CivilAI_Nepal_Quotation.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"Quotation generation failed: {e}")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<center>
<b>CivilAI Nepal</b><br>
Professional Civil Engineering and Construction Estimation Platform<br>
Developed for Nepal 🇳🇵
</center>
""", unsafe_allow_html=True)

st.caption(
    "Engineering notice: This software provides indicative calculations "
    "and estimates. It does not replace approved drawings, structural "
    "design, engineering judgement, site measurements, specifications, "
    "official rate analysis or professional verification."
)
