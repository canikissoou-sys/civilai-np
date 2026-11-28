import streamlit as st
import pandas as pd
import io
import math
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# OpenAI is optional for calculators; required for AI assistant
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# ============================================================
# CIVILAI NEPAL - MAIN CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CivilAI Nepal | Engineering Suite",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_NAME = "CivilAI Nepal"
CURRENCY = "NPR"


# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
.main-title {
    font-size: 35px;
    font-weight: 800;
    color: #12345a;
    text-align: center;
}
.sub-title {
    text-align: center;
    color: #64748b;
    font-size: 15px;
}
.module-card {
    background: #ffffff;
    padding: 15px;
    border-radius: 12px;
    border-left: 5px solid #1769aa;
    margin-bottom: 10px;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    padding: 12px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# GENERAL FUNCTIONS
# ============================================================

def money(value):
    return f"NPR {value:,.2f}"


def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def make_pdf(title, dataframe, subtitle="CivilAI Nepal Engineering Report"):
    """Create a downloadable PDF report."""
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "<b>CivilAI Nepal</b>",
        styles["Title"]
    ))
    elements.append(Paragraph(title, styles["Heading2"]))
    elements.append(Paragraph(subtitle, styles["Normal"]))
    elements.append(Spacer(1, 12))

    data = [list(dataframe.columns)]

    for _, row in dataframe.iterrows():
        data.append([
            str(value)[:100] for value in row.tolist()
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#edf3f8")])
    ]))

    elements.append(table)
    elements.append(Spacer(1, 15))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        styles["Normal"]
    ))
    elements.append(Paragraph(
        "For preliminary estimation only. Verify quantities, rates and specifications before construction.",
        styles["Italic"]
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def report_downloads(dataframe, filename, title):
    csv_data = dataframe.to_csv(index=False).encode("utf-8-sig")
    pdf_data = make_pdf(title, dataframe)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📥 Download CSV",
            csv_data,
            file_name=f"{filename}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        st.download_button(
            "📄 Download PDF",
            pdf_data,
            file_name=f"{filename}.pdf",
            mime="application/pdf",
            use_container_width=True
        )


def calculate_concrete(volume, cement_ratio, sand_ratio, aggregate_ratio):
    """Nominal mix estimate using dry-volume factor 1.54."""
    total_ratio = cement_ratio + sand_ratio + aggregate_ratio

    if total_ratio <= 0:
        return None

    dry_volume = volume * 1.54

    cement_volume = dry_volume * cement_ratio / total_ratio
    sand_volume = dry_volume * sand_ratio / total_ratio
    aggregate_volume = dry_volume * aggregate_ratio / total_ratio

    cement_bags = cement_volume / 0.0347

    return {
        "Wet concrete volume (m³)": volume,
        "Dry material volume (m³)": dry_volume,
        "Cement (bags)": cement_bags,
        "Sand (m³)": sand_volume,
        "Aggregate (m³)": aggregate_volume
    }


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🏗️ CIVILAI NEPAL</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">AI-Powered Civil Engineering, '
    'Estimation and Construction Management Platform</div>',
    unsafe_allow_html=True
)

st.divider()

with st.sidebar:
    st.title("🏗️ CivilAI Nepal")
    st.caption("Professional Engineering Suite")
    st.divider()

    st.markdown("### Platform Information")
    st.write("🇳🇵 Designed for Nepal")
    st.write("💰 Currency: NPR")
    st.write("📄 PDF and CSV reports")
    st.write("🤖 AI Engineering Assistant")

    st.divider()

    st.markdown("### Important Notice")
    st.caption(
        "All calculations are preliminary estimates. "
        "Professional engineering verification is required."
    )

    st.divider()
    st.caption("CivilAI Nepal © 2026")


# ============================================================
# SIX MAIN MODULES
# ============================================================

tabs = st.tabs([
    "🧱 Concrete Calculator",
    "🧱 Brickwork Calculator",
    "🤖 AI Engineering Assistant",
    "📋 BOQ Generator",
    "💰 Project Cost Estimator",
    "📊 Detailed BOQ & Materials"
])


# ============================================================
# MODULE 1 - CONCRETE CALCULATOR
# ============================================================

with tabs[0]:

    st.header("Concrete Quantity Calculator")
    st.write(
        "Calculate concrete volume, cement, sand and aggregate "
        "for preliminary nominal-mix estimation."
    )

    col1, col2 = st.columns(2)

    with col1:
        length = st.number_input(
            "Length (m)", min_value=0.0, value=5.0, step=0.1,
            key="con_length"
        )
        width = st.number_input(
            "Width (m)", min_value=0.0, value=3.0, step=0.1,
            key="con_width"
        )
        depth = st.number_input(
            "Depth / Thickness (m)", min_value=0.0, value=0.15,
            step=0.01, key="con_depth"
        )

    with col2:
        cement_ratio = st.number_input(
            "Cement ratio", min_value=0.1, value=1.0,
            step=0.1, key="con_cement"
        )
        sand_ratio = st.number_input(
            "Sand ratio", min_value=0.1, value=2.0,
            step=0.1, key="con_sand"
        )
        aggregate_ratio = st.number_input(
            "Aggregate ratio", min_value=0.1, value=4.0,
            step=0.1, key="con_aggregate"
        )

    if st.button("Calculate Concrete", key="calculate_concrete",
                 type="primary"):

        volume = length * width * depth

        result = calculate_concrete(
            volume, cement_ratio, sand_ratio, aggregate_ratio
        )

        if result:
            st.session_state.concrete_result = result

    if "concrete_result" in st.session_state:
        result = st.session_state.concrete_result

        st.divider()
        st.subheader("Concrete Calculation Results")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Concrete Volume",
            f"{result['Wet concrete volume (m³)']:.3f} m³"
        )
        c2.metric(
            "Cement",
            f"{result['Cement (bags)']:.2f} bags"
        )
        c3.metric(
            "Sand",
            f"{result['Sand (m³)']:.3f} m³"
        )

        st.metric(
            "Aggregate",
            f"{result['Aggregate (m³)']:.3f} m³"
        )

        df = pd.DataFrame(
            list(result.items()),
            columns=["Description", "Quantity"]
        )

        report_downloads(
            df, "concrete_calculation", "Concrete Quantity Report"
        )

    st.info(
        "Note: The 1.54 dry-volume factor and nominal mix ratios are "
        "estimation assumptions. Actual concrete mix design must be "
        "based on approved specifications and engineering requirements."
    )


# ============================================================
# MODULE 2 - BRICKWORK CALCULATOR
# ============================================================

with tabs[1]:

    st.header("Brickwork Quantity Calculator")
    st.write("Estimate bricks, cement and sand for masonry work.")

    col1, col2 = st.columns(2)

    with col1:
        wall_length = st.number_input(
            "Wall Length (m)", min_value=0.0, value=5.0,
            step=0.1, key="brick_length"
        )
        wall_height = st.number_input(
            "Wall Height (m)", min_value=0.0, value=3.0,
            step=0.1, key="brick_height"
        )
        wall_thickness = st.number_input(
            "Wall Thickness (m)", min_value=0.01, value=0.23,
            step=0.01, key="brick_thickness"
        )

    with col2:
        brick_length = st.number_input(
            "Brick Length (mm)", min_value=1, value=230,
            key="brick_unit_length"
        )
        brick_width = st.number_input(
            "Brick Width (mm)", min_value=1, value=110,
            key="brick_unit_width"
        )
        brick_height = st.number_input(
            "Brick Height (mm)", min_value=1, value=75,
            key="brick_unit_height"
        )

        mortar_thickness = st.number_input(
            "Mortar Joint (mm)", min_value=0, value=10,
            key="brick_mortar"
        )

    mortar_cement = st.number_input(
        "Mortar cement ratio", min_value=0.1, value=1.0,
        key="mortar_cement"
    )

    mortar_sand = st.number_input(
        "Mortar sand ratio", min_value=0.1, value=6.0,
        key="mortar_sand"
    )

    wastage = st.slider(
        "Brick wastage (%)", 0, 15, 5,
        key="brick_wastage"
    )

    if st.button("Calculate Brickwork", type="primary",
                 key="calculate_brickwork"):

        wall_volume = (
            wall_length * wall_height * wall_thickness
        )

        brick_volume = (
            (brick_length + mortar_thickness)
            * (brick_width + mortar_thickness)
            * (brick_height + mortar_thickness)
        ) / 1_000_000_000

        bricks = math.ceil(
            wall_volume / brick_volume * (1 + wastage / 100)
        )

        actual_brick_volume = (
            brick_length * brick_width * brick_height
        ) / 1_000_000_000

        masonry_brick_volume = (
            bricks * actual_brick_volume
        )

        wet_mortar_volume = max(
            0, wall_volume - masonry_brick_volume
        )

        dry_mortar_volume = wet_mortar_volume * 1.33
        ratio_total = mortar_cement + mortar_sand

        cement_volume = (
            dry_mortar_volume * mortar_cement / ratio_total
        )
        sand_volume = (
            dry_mortar_volume * mortar_sand / ratio_total
        )

        cement_bags = cement_volume / 0.0347

        result = {
            "Wall volume (m³)": wall_volume,
            "Bricks (including wastage)": bricks,
            "Wet mortar volume (m³)": wet_mortar_volume,
            "Cement (bags)": cement_bags,
            "Sand (m³)": sand_volume
        }

        st.session_state.brick_result = result

    if "brick_result" in st.session_state:

        result = st.session_state.brick_result

        st.divider()
        st.subheader("Brickwork Results")

        c1, c2, c3 = st.columns(3)

        c1.metric("Bricks", f"{result['Bricks (including wastage)']:,}")
        c2.metric("Cement", f"{result['Cement (bags)']:.2f} bags")
        c3.metric("Sand", f"{result['Sand (m³)']:.3f} m³")

        df = pd.DataFrame(
            list(result.items()),
            columns=["Description", "Quantity"]
        )

        report_downloads(
            df, "brickwork_calculation", "Brickwork Quantity Report"
        )

    st.info(
        "Actual brick dimensions, joint thickness, bond, openings, "
        "mortar consumption and wastage must be verified on site."
    )


# ============================================================
# MODULE 3 - AI ENGINEERING ASSISTANT
# ============================================================

with tabs[2]:

    st.header("AI Civil Engineering Assistant")

    st.write(
        "Ask questions about civil engineering, construction, "
        "quantity estimation, materials, Nepal building practices "
        "and project management."
    )

    api_key = None

    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        api_key = None

    if OpenAI is None:
        st.error("OpenAI package is missing. Check requirements.txt.")

    elif not api_key:
        st.warning(
            "OpenAI API key not found. Add OPENAI_API_KEY to "
            "your Streamlit application Secrets."
        )

    else:
        st.success("AI configuration detected.")

        if "ai_messages" not in st.session_state:
            st.session_state.ai_messages = []

        for message in st.session_state.ai_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.text_area(
            "Enter your engineering question",
            placeholder=(
                "Example: How much cement is required for "
                "10 cubic metres of 1:2:4 concrete?"
            ),
            key="engineering_question"
        )

        col1, col2 = st.columns(2)

        with col1:
            ask_button = st.button(
                "🤖 Ask CivilAI",
                type="primary",
                use_container_width=True
            )

        with col2:
            if st.button("Clear Conversation",
                         use_container_width=True):
                st.session_state.ai_messages = []
                st.rerun()

        if ask_button:

            if not question.strip():
                st.warning("Please enter a question.")

            else:
                st.session_state.ai_messages.append({
                    "role": "user",
                    "content": question
                })

                try:
                    client = OpenAI(api_key=api_key)

                    with st.spinner("CivilAI is preparing your answer..."):

                        conversation = [
                            {
                                "role": "system",
                                "content": (
                                    "You are CivilAI Nepal, a professional "
                                    "civil engineering assistant. Give "
                                    "clear, practical answers. Use SI units "
                                    "and NPR where relevant. Consider "
                                    "Nepal construction practices and "
                                    "applicable Nepal standards when "
                                    "relevant. Do not invent code clauses "
                                    "or prices. Clearly state assumptions. "
                                    "Never present preliminary calculations "
                                    "as certified structural designs. "
                                    "Recommend qualified engineering review "
                                    "for safety-critical decisions."
                                )
                            }
                        ]

                        conversation.extend(
                            st.session_state.ai_messages[-12:]
                        )

                        response = client.responses.create(
                            model="gpt-4.1-mini",
                            input=conversation
                        )

                        answer = response.output_text

                    st.session_state.ai_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    st.rerun()

                except Exception as e:
                    st.error(
                        "AI request failed. Check API credits, billing, "
                        "API key and internet connection."
                    )
                    st.caption(str(e))

    st.divider()
    st.caption(
        "AI answers are advisory. Verify engineering decisions "
        "against applicable codes and approved project documents."
    )


# ============================================================
# MODULE 4 - BOQ GENERATOR
# ============================================================

with tabs[3]:

    st.header("Bill of Quantities (BOQ) Generator")

    st.write(
        "Prepare an item-wise BOQ with quantities, unit rates "
        "and total amounts."
    )

    default_boq = pd.DataFrame([
        {"Item": "Earthwork excavation", "Unit": "m³",
         "Quantity": 10.0, "Rate (NPR)": 500.0},
        {"Item": "PCC work", "Unit": "m³",
         "Quantity": 2.0, "Rate (NPR)": 12000.0},
        {"Item": "RCC work", "Unit": "m³",
         "Quantity": 5.0, "Rate (NPR)": 18000.0},
        {"Item": "Brick masonry", "Unit": "m³",
         "Quantity": 10.0, "Rate (NPR)": 15000.0},
        {"Item": "Plaster work", "Unit": "m²",
         "Quantity": 50.0, "Rate (NPR)": 450.0}
    ])

    if "boq_data" not in st.session_state:
        st.session_state.boq_data = default_boq.copy()

    st.markdown("### Edit BOQ Items")

    edited_boq = st.data_editor(
        st.session_state.boq_data,
        num_rows="dynamic",
        use_container_width=True,
        key="boq_editor"
    )

    if st.button("Generate BOQ", type="primary",
                 key="generate_boq"):

        df = edited_boq.copy()

        for col in ["Quantity", "Rate (NPR)"]:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0)

        df["Amount (NPR)"] = (
            df["Quantity"] * df["Rate (NPR)"]
        )

        st.session_state.generated_boq = df
        st.session_state.boq_data = edited_boq.copy()

    if "generated_boq" in st.session_state:

        df = st.session_state.generated_boq.copy()

        st.divider()
        st.subheader("Generated BOQ")

        total = df["Amount (NPR)"].sum()

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.metric("BOQ Subtotal", money(total))

        report_downloads(
            df, "civilai_nepal_boq", "Bill of Quantities"
        )


# ============================================================
# MODULE 5 - PROJECT COST ESTIMATOR
# ============================================================

with tabs[4]:

    st.header("Nepal Construction Project Cost Estimator")

    st.write(
        "Estimate construction costs using entered quantities "
        "and local unit rates."
    )

    project_name = st.text_input(
        "Project Name", value="New Construction Project",
        key="project_name"
    )

    st.markdown("### Construction Cost Inputs")

    cost_items = [
        ("Earthwork", "m³"),
        ("PCC", "m³"),
        ("RCC", "m³"),
        ("Brickwork", "m³"),
        ("Plaster", "m²"),
        ("Flooring", "m²"),
        ("Painting", "m²"),
        ("Electrical work", "LS"),
        ("Plumbing work", "LS"),
        ("Other works", "LS")
    ]

    entered_items = []

    for i, (item, unit) in enumerate(cost_items):

        with st.expander(item, expanded=(i < 3)):

            c1, c2 = st.columns(2)

            with c1:
                qty = st.number_input(
                    f"{item} Quantity ({unit})",
                    min_value=0.0,
                    value=0.0,
                    step=1.0,
                    key=f"cost_qty_{i}"
                )

            with c2:
                rate = st.number_input(
                    f"{item} Rate (NPR/{unit})",
                    min_value=0.0,
                    value=0.0,
                    step=100.0,
                    key=f"cost_rate_{i}"
                )

            entered_items.append({
                "Item": item,
                "Unit": unit,
                "Quantity": qty,
                "Rate (NPR)": rate,
                "Amount (NPR)": qty * rate
            })

    st.divider()
    st.markdown("### Additional Project Charges")

    col1, col2, col3 = st.columns(3)

    with col1:
        overhead = st.number_input(
            "Overhead (%)", min_value=0.0,
            value=5.0, step=0.5, key="overhead"
        )

    with col2:
        contingency = st.number_input(
            "Contingency (%)", min_value=0.0,
            value=5.0, step=0.5, key="contingency"
        )

    with col3:
        vat = st.number_input(
            "VAT (%)", min_value=0.0,
            value=13.0, step=0.5, key="vat"
        )

    if st.button(
        "Calculate Project Cost",
        type="primary",
        key="calculate_project_cost"
    ):

        df = pd.DataFrame(entered_items)

        subtotal = df["Amount (NPR)"].sum()
        overhead_amount = subtotal * overhead / 100
        contingency_amount = subtotal * contingency / 100

        taxable_amount = (
            subtotal + overhead_amount + contingency_amount
        )

        vat_amount = taxable_amount * vat / 100
        grand_total = taxable_amount + vat_amount

        summary = pd.DataFrame([
            ["Construction Subtotal", subtotal],
            ["Overhead", overhead_amount],
            ["Contingency", contingency_amount],
            ["Taxable Amount", taxable_amount],
            ["VAT", vat_amount],
            ["Estimated Grand Total", grand_total]
        ], columns=["Description", "Amount (NPR)"])

        st.session_state.cost_details = df
        st.session_state.cost_summary = summary
        st.session_state.cost_total = grand_total
        st.session_state.cost_project_name = project_name

    if "cost_summary" in st.session_state:

        st.divider()
        st.subheader("Project Cost Summary")

        st.metric(
            "Estimated Project Cost",
            money(st.session_state.cost_total)
        )

        st.dataframe(
            st.session_state.cost_details,
            use_container_width=True,
            hide_index=True
        )

        st.dataframe(
            st.session_state.cost_summary,
            use_container_width=True,
            hide_index=True
        )

        report_df = pd.concat([
            st.session_state.cost_details,
            pd.DataFrame([{
                "Item": "PROJECT TOTAL",
                "Unit": "",
                "Quantity": 0,
                "Rate (NPR)": 0,
                "Amount (NPR)": st.session_state.cost_total
            }])
        ], ignore_index=True)

        report_downloads(
            report_df,
            "civilai_project_cost_estimate",
            f"Project Cost Estimate - {st.session_state.cost_project_name}"
        )

    st.info(
        "VAT, overhead and contingency are editable assumptions. "
        "Confirm the applicable tax treatment, approved rates and "
        "contract conditions before using the estimate."
    )


# ============================================================
# MODULE 6 - DETAILED BOQ & MATERIALS
# ============================================================

with tabs[5]:

    st.header("Detailed BOQ & Material Estimation")

    st.write(
        "Prepare a detailed material schedule for concrete and "
        "brickwork, and combine the results into one report."
    )

    st.markdown("### A. Concrete Materials")

    c1, c2 = st.columns(2)

    with c1:
        concrete_volume = st.number_input(
            "Concrete Quantity (m³)",
            min_value=0.0, value=10.0,
            step=0.5, key="detail_concrete_volume"
        )

    with c2:
        mix = st.selectbox(
            "Concrete Mix Ratio",
            ["1:1.5:3", "1:2:4", "1:3:6"],
            key="detail_concrete_mix"
        )

    ratio_map = {
        "1:1.5:3": (1, 1.5, 3),
        "1:2:4": (1, 2, 4),
        "1:3:6": (1, 3, 6)
    }

    cr, sr, ar = ratio_map[mix]

    concrete_materials = calculate_concrete(
        concrete_volume, cr, sr, ar
    )

    st.markdown("### B. Brickwork Materials")

    brickwork_volume = st.number_input(
        "Brickwork Quantity (m³)",
        min_value=0.0, value=5.0,
        step=0.5, key="detail_brick_volume"
    )

    brick_unit_volume = (
        0.23 * 0.11 * 0.075
    )

    bricks = math.ceil(
        brickwork_volume / (
            (0.23 + 0.01)
            * (0.11 + 0.01)
            * (0.075 + 0.01)
        )
    ) if brickwork_volume > 0 else 0

    wet_mortar = max(
        0,
        brickwork_volume - bricks * brick_unit_volume
    )

    dry_mortar = wet_mortar * 1.33

    brick_cement_volume = dry_mortar / 7
    brick_sand_volume = dry_mortar * 6 / 7

    brick_cement_bags = brick_cement_volume / 0.0347

    st.markdown("### C. Material Rate Inputs")

    c1, c2, c3 = st.columns(3)

    with c1:
        cement_rate = st.number_input(
            "Cement Rate (NPR/bag)",
            min_value=0.0, value=900.0,
            step=10.0, key="detail_cement_rate"
        )

    with c2:
        sand_rate = st.number_input(
            "Sand Rate (NPR/m³)",
            min_value=0.0, value=2500.0,
            step=100.0, key="detail_sand_rate"
        )

    with c3:
        aggregate_rate = st.number_input(
            "Aggregate Rate (NPR/m³)",
            min_value=0.0, value=3000.0,
            step=100.0, key="detail_aggregate_rate"
        )

    brick_rate = st.number_input(
        "Brick Rate (NPR/brick)",
        min_value=0.0, value=20.0,
        step=1.0, key="detail_brick_rate"
    )

    if st.button(
        "Generate Detailed Material Report",
        type="primary",
        key="generate_material_report"
    ):

        concrete_materials = calculate_concrete(
            concrete_volume, cr, sr, ar
        )

        materials = [
            {
                "Material": "Concrete Cement",
                "Quantity": concrete_materials["Cement (bags)"],
                "Unit": "Bags",
                "Rate (NPR)": cement_rate
            },
            {
                "Material": "Concrete Sand",
                "Quantity": concrete_materials["Sand (m³)"],
                "Unit": "m³",
                "Rate (NPR)": sand_rate
            },
            {
                "Material": "Concrete Aggregate",
                "Quantity": concrete_materials["Aggregate (m³)"],
                "Unit": "m³",
                "Rate (NPR)": aggregate_rate
            },
            {
                "Material": "Brickwork Cement",
                "Quantity": brick_cement_bags,
                "Unit": "Bags",
                "Rate (NPR)": cement_rate
            },
            {
                "Material": "Brickwork Sand",
                "Quantity": brick_sand_volume,
                "Unit": "m³",
                "Rate (NPR)": sand_rate
            },
            {
                "Material": "Bricks",
                "Quantity": bricks,
                "Unit": "Nos.",
                "Rate (NPR)": brick_rate
            }
        ]

        material_df = pd.DataFrame(materials)

        material_df["Amount (NPR)"] = (
            material_df["Quantity"] * material_df["Rate (NPR)"]
        )

        st.session_state.material_report = material_df

    if "material_report" in st.session_state:

        df = st.session_state.material_report

        st.divider()
        st.subheader("Detailed Material Schedule")

        st.dataframe(
            df.style.format({
                "Quantity": "{:,.3f}",
                "Rate (NPR)": "{:,.2f}",
                "Amount (NPR)": "{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        total_material_cost = df["Amount (NPR)"].sum()

        st.metric(
            "Total Estimated Material Cost",
            money(total_material_cost)
        )

        report_downloads(
            df,
            "civilai_detailed_material_report",
            "Detailed BOQ and Material Schedule"
        )

    st.info(
        "Material formulas are simplified preliminary estimates. "
        "They do not replace detailed drawings, specifications, "
        "approved mix designs or site measurements."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center; color:#64748b; padding:10px;">
    <b>CivilAI Nepal</b><br>
    AI-Powered Civil Engineering Platform<br>
    Built for Nepal 🇳🇵<br>
    <small>© 2026 CivilAI Nepal | Preliminary engineering estimates only</small>
</div>
""", unsafe_allow_html=True)
