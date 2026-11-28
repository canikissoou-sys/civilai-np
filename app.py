import io
import math
from datetime import datetime

import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CivilAI Nepal | Engineering Suite",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_NAME = "CivilAI Nepal"
CURRENCY = "NPR"
DRY_VOLUME_FACTOR = 1.54
CEMENT_BAG_VOLUME = 0.0347

# Sample editable rates, NOT official market rates.
DEFAULT_MATERIAL_RATES = pd.DataFrame([
    {"Material": "Cement", "Unit": "Bag", "Rate (NPR)": 900.0},
    {"Material": "Sand", "Unit": "m³", "Rate (NPR)": 2500.0},
    {"Material": "Aggregate", "Unit": "m³", "Rate (NPR)": 3000.0},
    {"Material": "Brick", "Unit": "Piece", "Rate (NPR)": 20.0},
    {"Material": "Steel reinforcement", "Unit": "kg", "Rate (NPR)": 110.0},
    {"Material": "Stone", "Unit": "m³", "Rate (NPR)": 2800.0},
    {"Material": "Timber", "Unit": "ft³", "Rate (NPR)": 3500.0},
])

DEFAULT_BOQ = pd.DataFrame([
    {"Item": "Earthwork excavation", "Unit": "m³",
     "Quantity": 10.0, "Rate (NPR)": 500.0},
    {"Item": "PCC work", "Unit": "m³",
     "Quantity": 2.0, "Rate (NPR)": 12000.0},
    {"Item": "RCC work", "Unit": "m³",
     "Quantity": 5.0, "Rate (NPR)": 18000.0},
    {"Item": "Brick masonry", "Unit": "m³",
     "Quantity": 10.0, "Rate (NPR)": 15000.0},
    {"Item": "Plaster work", "Unit": "m²",
     "Quantity": 50.0, "Rate (NPR)": 450.0},
])

LABOUR_DEFAULTS = [
    ("Mason", 1500.0),
    ("Helper", 1000.0),
    ("Carpenter", 1500.0),
    ("Electrician", 1800.0),
    ("Plumber", 1800.0),
    ("Painter", 1400.0),
]

EQUIPMENT_DEFAULTS = [
    ("Excavator", 25000.0),
    ("Concrete mixer", 1500.0),
    ("Concrete vibrator", 1000.0),
    ("Tipper / Dumper", 8000.0),
    ("Water pump", 1000.0),
]


# ============================================================
# 2. DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
.hero {
    background: linear-gradient(120deg, #102b4e, #1769aa);
    color: white;
    padding: 26px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 15px;
}
.hero h1 {
    font-size: 35px;
    font-weight: 800;
    margin: 0;
}
.hero p {
    font-size: 15px;
    margin-top: 8px;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    padding: 13px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. GENERAL FUNCTIONS
# ============================================================

def money(value):
    return f"NPR {float(value):,.2f}"


def number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def safe_dataframe(df):
    return df.copy() if isinstance(df, pd.DataFrame) else pd.DataFrame()


def calculate_concrete(volume, cement_ratio, sand_ratio, aggregate_ratio):
    total_ratio = cement_ratio + sand_ratio + aggregate_ratio

    if volume < 0 or total_ratio <= 0:
        raise ValueError("Concrete volume and mix ratios must be valid.")

    dry_volume = volume * DRY_VOLUME_FACTOR

    cement_volume = dry_volume * cement_ratio / total_ratio
    sand_volume = dry_volume * sand_ratio / total_ratio
    aggregate_volume = dry_volume * aggregate_ratio / total_ratio

    return {
        "Concrete volume": volume,
        "Dry material volume": dry_volume,
        "Cement": cement_volume / CEMENT_BAG_VOLUME,
        "Sand": sand_volume,
        "Aggregate": aggregate_volume,
    }


def calculate_brickwork(
    wall_volume,
    brick_length,
    brick_width,
    brick_height,
    joint,
    wastage,
    cement_ratio=1,
    sand_ratio=6,
):
    if wall_volume < 0:
        raise ValueError("Wall volume cannot be negative.")

    if min(brick_length, brick_width, brick_height) <= 0:
        raise ValueError("Brick dimensions must be positive.")

    if min(cement_ratio, sand_ratio) <= 0:
        raise ValueError("Mortar mix ratios must be positive.")

    unit_with_mortar = (
        (brick_length + joint)
        * (brick_width + joint)
        * (brick_height + joint)
    )

    actual_brick_volume = brick_length * brick_width * brick_height

    if unit_with_mortar <= 0:
        raise ValueError("Invalid brick dimensions.")

    base_bricks = wall_volume * 1_000_000_000 / unit_with_mortar

    # Calculate mortar using the theoretical brick count,
    # before adding the separate wastage allowance.
    masonry_brick_volume = (
        base_bricks * actual_brick_volume / 1_000_000_000
    )

    mortar_volume = max(0, wall_volume - masonry_brick_volume)

    dry_mortar = mortar_volume * 1.33
    ratio_total = cement_ratio + sand_ratio

    cement_volume = dry_mortar * cement_ratio / ratio_total
    sand_volume = dry_mortar * sand_ratio / ratio_total

    bricks_with_wastage = math.ceil(
        base_bricks * (1 + wastage / 100)
    )

    return {
        "Wall volume": wall_volume,
        "Bricks": bricks_with_wastage,
        "Mortar volume": mortar_volume,
        "Cement": cement_volume / CEMENT_BAG_VOLUME,
        "Sand": sand_volume,
    }


def make_pdf(title, dataframe, project_name="CivilAI Nepal",
             project_location="Nepal"):
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=28,
        leftMargin=28,
        topMargin=28,
        bottomMargin=28,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "<b>CIVILAI NEPAL</b>",
        styles["Title"],
    ))
    elements.append(Paragraph(title, styles["Heading2"]))
    elements.append(Paragraph(
        f"Project: {project_name} | Location: {project_location}",
        styles["Normal"],
    ))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        styles["Normal"],
    ))
    elements.append(Spacer(1, 14))

    clean_df = dataframe.copy().fillna("")

    data = [list(clean_df.columns)]

    for _, row in clean_df.iterrows():
        data.append([
            str(value)[:100] for value in row.tolist()
        ])

    if len(data[0]) > 7:
        raise ValueError("Too many report columns.")

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#edf3f8"),
        ]),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(
        "Preliminary estimate only. Verify measurements, rates, "
        "specifications, taxes and engineering requirements before "
        "tender, contract or construction use.",
        styles["Italic"],
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def download_reports(df, filename, title,
                     project_name="CivilAI Nepal",
                     location="Nepal"):
    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    try:
        pdf_data = make_pdf(
            title, df, project_name, location
        )

        c1, c2 = st.columns(2)

        with c1:
            st.download_button(
                "📥 Download CSV",
                data=csv_data,
                file_name=f"{filename}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with c2:
            st.download_button(
                "📄 Download PDF",
                data=pdf_data,
                file_name=f"{filename}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    except Exception as error:
        st.error(f"Report generation error: {error}")

        st.download_button(
            "📥 Download CSV",
            data=csv_data,
            file_name=f"{filename}.csv",
            mime="text/csv",
        )


def normalize_boq(df):
    df = df.copy()

    for col in ["Quantity", "Rate (NPR)"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).fillna(0)

    df["Amount (NPR)"] = (
        df["Quantity"] * df["Rate (NPR)"]
    )

    return df


def show_warning():
    st.caption(
        "Engineering notice: Results are preliminary estimates. "
        "They are not certified designs or approved construction "
        "documents. Verify calculations and applicable Nepal "
        "standards with qualified professionals."
    )


# ============================================================
# 4. SESSION INITIALIZATION
# ============================================================

if "boq_data" not in st.session_state:
    st.session_state.boq_data = DEFAULT_BOQ.copy()

if "material_rates" not in st.session_state:
    st.session_state.material_rates = DEFAULT_MATERIAL_RATES.copy()

if "ai_messages" not in st.session_state:
    st.session_state.ai_messages = []

if "project_records" not in st.session_state:
    st.session_state.project_records = []


# ============================================================
# 5. APPLICATION HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <h1>🏗️ CIVILAI NEPAL</h1>
    <p>AI-Powered Civil Engineering, Construction Estimation
    and Project Management Platform</p>
    <p>Professional Engineering Tools | Nepal 🇳🇵</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🏗️ CivilAI Nepal")
    st.caption("Professional Engineering Suite")

    st.divider()

    st.markdown("### Platform")
    st.write("🇳🇵 Nepal Construction")
    st.write("💰 Nepalese Rupees (NPR)")
    st.write("📋 BOQ and Estimation")
    st.write("📄 PDF and CSV Reports")
    st.write("🤖 Optional AI Assistant")

    st.divider()

    st.markdown("### Engineering Notice")
    st.caption(
        "Verify rates, quantities, tax treatment and structural "
        "designs before professional use."
    )

    st.divider()
    st.caption("CivilAI Nepal © 2026")


# ============================================================
# 6. SIX MAIN MODULES
# ============================================================

tabs = st.tabs([
    "🧱 Concrete",
    "🧱 Brickwork",
    "🤖 AI Assistant",
    "📋 BOQ Generator",
    "💰 Cost Estimator",
    "📊 Detailed BOQ",
])


# ============================================================
# MODULE 1 - CONCRETE CALCULATOR
# ============================================================

with tabs[0]:

    st.header("Concrete Quantity Calculator")

    st.write(
        "Calculate concrete volume and preliminary cement, "
        "sand and aggregate quantities."
    )

    c1, c2 = st.columns(2)

    with c1:
        length = st.number_input(
            "Length (m)", min_value=0.0, value=5.0,
            step=0.1, key="con_length"
        )
        width = st.number_input(
            "Width (m)", min_value=0.0, value=3.0,
            step=0.1, key="con_width"
        )
        depth = st.number_input(
            "Depth / Thickness (m)", min_value=0.0,
            value=0.15, step=0.01, key="con_depth"
        )

    with c2:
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

    if st.button(
        "Calculate Concrete",
        type="primary",
        key="con_calculate",
    ):
        volume = length * width * depth

        try:
            result = calculate_concrete(
                volume,
                cement_ratio,
                sand_ratio,
                aggregate_ratio,
            )
            st.session_state.concrete_result = result

        except ValueError as error:
            st.error(str(error))

    if "concrete_result" in st.session_state:

        result = st.session_state.concrete_result

        st.divider()
        st.subheader("Concrete Calculation Results")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Concrete Volume",
            f"{result['Concrete volume']:.3f} m³"
        )
        c2.metric(
            "Cement",
            f"{result['Cement']:.2f} bags"
        )
        c3.metric(
            "Sand",
            f"{result['Sand']:.3f} m³"
        )

        st.metric(
            "Aggregate",
            f"{result['Aggregate']:.3f} m³"
        )

        df = pd.DataFrame([
            ["Concrete volume", result["Concrete volume"], "m³"],
            ["Dry material volume", result["Dry material volume"], "m³"],
            ["Cement", result["Cement"], "Bags"],
            ["Sand", result["Sand"], "m³"],
            ["Aggregate", result["Aggregate"], "m³"],
        ], columns=["Description", "Quantity", "Unit"])

        download_reports(
            df, "concrete_report", "Concrete Quantity Report"
        )

    show_warning()


# ============================================================
# MODULE 2 - BRICKWORK CALCULATOR
# ============================================================

with tabs[1]:

    st.header("Brickwork Quantity Calculator")

    c1, c2 = st.columns(2)

    with c1:
        wall_length = st.number_input(
            "Wall Length (m)", min_value=0.0,
            value=5.0, key="brick_length_wall"
        )
        wall_height = st.number_input(
            "Wall Height (m)", min_value=0.0,
            value=3.0, key="brick_height_wall"
        )
        wall_thickness = st.number_input(
            "Wall Thickness (m)", min_value=0.0,
            value=0.23, key="brick_thickness_wall"
        )

    with c2:
        unit_length = st.number_input(
            "Brick Length (mm)", min_value=1,
            value=230, key="brick_unit_length"
        )
        unit_width = st.number_input(
            "Brick Width (mm)", min_value=1,
            value=110, key="brick_unit_width"
        )
        unit_height = st.number_input(
            "Brick Height (mm)", min_value=1,
            value=75, key="brick_unit_height"
        )

    joint = st.number_input(
        "Mortar joint thickness (mm)",
        min_value=0, value=10, key="brick_joint"
    )

    wastage = st.slider(
        "Brick wastage (%)",
        min_value=0, max_value=20, value=5,
        key="brick_wastage"
    )

    c1, c2 = st.columns(2)

    with c1:
        mortar_cement = st.number_input(
            "Mortar cement ratio",
            min_value=0.1, value=1.0,
            key="brick_cement_ratio"
        )

    with c2:
        mortar_sand = st.number_input(
            "Mortar sand ratio",
            min_value=0.1, value=6.0,
            key="brick_sand_ratio"
        )

    if st.button(
        "Calculate Brickwork",
        type="primary",
        key="brick_calculate",
    ):

        volume = wall_length * wall_height * wall_thickness

        try:
            result = calculate_brickwork(
                volume,
                unit_length,
                unit_width,
                unit_height,
                joint,
                wastage,
                mortar_cement,
                mortar_sand,
            )

            st.session_state.brick_result = result

        except ValueError as error:
            st.error(str(error))

    if "brick_result" in st.session_state:

        result = st.session_state.brick_result

        st.divider()
        st.subheader("Brickwork Results")

        c1, c2, c3 = st.columns(3)

        c1.metric("Bricks", f"{result['Bricks']:,}")
        c2.metric("Cement", f"{result['Cement']:.2f} bags")
        c3.metric("Sand", f"{result['Sand']:.3f} m³")

        df = pd.DataFrame([
            ["Wall volume", result["Wall volume"], "m³"],
            ["Bricks including wastage", result["Bricks"], "Pieces"],
            ["Mortar volume", result["Mortar volume"], "m³"],
            ["Cement", result["Cement"], "Bags"],
            ["Sand", result["Sand"], "m³"],
        ], columns=["Description", "Quantity", "Unit"])

        download_reports(
            df, "brickwork_report", "Brickwork Quantity Report"
        )

    show_warning()


# ============================================================
# MODULE 3 - AI ENGINEERING ASSISTANT
# ============================================================

with tabs[2]:

    st.header("AI Civil Engineering Assistant")

    st.write(
        "Ask questions about civil engineering, construction, "
        "estimation, materials and project management."
    )

    api_key = None

    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
    except Exception:
        api_key = None

    if OpenAI is None:
        st.error(
            "OpenAI package is missing. Check requirements.txt."
        )

    elif not api_key:
        st.warning(
            "OpenAI API key not found. Add OPENAI_API_KEY "
            "to Streamlit Cloud Secrets."
        )

    else:
        st.success("API key configuration detected.")

        for message in st.session_state.ai_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.text_area(
            "Enter your engineering question",
            placeholder=(
                "Example: Calculate materials for 10 m³ "
                "of 1:2:4 concrete."
            ),
            key="ai_question",
        )

        c1, c2 = st.columns(2)

        with c1:
            ask_ai = st.button(
                "🤖 Ask CivilAI",
                type="primary",
                use_container_width=True,
                key="ask_ai",
            )

        with c2:
            clear_ai = st.button(
                "Clear Conversation",
                use_container_width=True,
                key="clear_ai",
            )

        if clear_ai:
            st.session_state.ai_messages = []
            st.rerun()

        if ask_ai:

            if not question.strip():
                st.warning("Please enter a question.")

            else:
                try:
                    client = OpenAI(api_key=api_key)

                    conversation = [
                        {
                            "role": "system",
                            "content": (
                                "You are CivilAI Nepal, a civil engineering "
                                "assistant. Use SI units and NPR where "
                                "relevant. Consider Nepal construction "
                                "practices. Do not invent standards, "
                                "code clauses or market rates. State "
                                "assumptions and explain calculations. "
                                "Never claim to provide certified "
                                "structural designs. Recommend review "
                                "by qualified engineers for safety-critical "
                                "decisions."
                            ),
                        }
                    ]

                    conversation.extend(
                        st.session_state.ai_messages[-12:]
                    )

                    conversation.append({
                        "role": "user",
                        "content": question,
                    })

                    with st.spinner("CivilAI is preparing your answer..."):

                        response = client.responses.create(
                            model="gpt-4.1-mini",
                            input=conversation,
                        )

                        answer = response.output_text

                    st.session_state.ai_messages.append({
                        "role": "user",
                        "content": question,
                    })

                    st.session_state.ai_messages.append({
                        "role": "assistant",
                        "content": answer,
                    })

                    st.rerun()

                except Exception as error:
                    st.error(
                        "AI request failed. Check API credits, "
                        "billing, API permissions and connection."
                    )
                    st.caption(str(error))

    st.info(
        "The AI assistant requires an active API key and available "
        "API credits. The other five modules work independently."
    )

    show_warning()


# ============================================================
# MODULE 4 - BOQ GENERATOR
# ============================================================

with tabs[3]:

    st.header("Professional Bill of Quantities Generator")

    project_name_boq = st.text_input(
        "Project Name",
        value="Construction Project",
        key="boq_project_name",
    )

    project_location_boq = st.text_input(
        "Project Location",
        value="Nepal",
        key="boq_project_location",
    )

    st.write("Edit, add or remove BOQ items below.")

    edited_boq = st.data_editor(
        st.session_state.boq_data,
        num_rows="dynamic",
        use_container_width=True,
        key="boq_editor",
    )

    if st.button(
        "Generate BOQ",
        type="primary",
        key="generate_boq",
    ):

        try:
            result = normalize_boq(edited_boq)

            st.session_state.boq_data = edited_boq.copy()
            st.session_state.generated_boq = result

        except Exception as error:
            st.error(f"BOQ calculation failed: {error}")

    if "generated_boq" in st.session_state:

        df = st.session_state.generated_boq.copy()

        st.divider()
        st.subheader("Generated BOQ")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        total = df["Amount (NPR)"].sum()

        st.metric("BOQ Subtotal", money(total))

        download_reports(
            df,
            "civilai_nepal_boq",
            "Bill of Quantities",
            project_name_boq,
            project_location_boq,
        )

    show_warning()


# ============================================================
# MODULE 5 - PROFESSIONAL PROJECT COST ESTIMATOR
# ============================================================

with tabs[4]:

    st.header("Professional Project Cost Estimator")

    st.write(
        "Estimate material, labour, equipment and additional "
        "construction costs using editable rates."
    )

    project_name = st.text_input(
        "Project Name",
        value="New Construction Project",
        key="cost_project_name",
    )

    project_location = st.text_input(
        "Project Location",
        value="Kathmandu, Nepal",
        key="cost_project_location",
    )

    # --------------------------------------------------------
    # A. MATERIAL RATE DATABASE
    # --------------------------------------------------------

    st.divider()
    st.subheader("A. Nepal Material Rate Database")

    st.caption(
        "These are editable sample rates, not verified current "
        "market rates or official government rates."
    )

    edited_rates = st.data_editor(
        st.session_state.material_rates,
        num_rows="dynamic",
        use_container_width=True,
        key="cost_rate_editor",
    )

    edited_rates = edited_rates.copy()

    if "Material" not in edited_rates.columns:
        edited_rates["Material"] = ""

    if "Unit" not in edited_rates.columns:
        edited_rates["Unit"] = ""

    if "Rate (NPR)" not in edited_rates.columns:
        edited_rates["Rate (NPR)"] = 0.0

    edited_rates["Material"] = (
        edited_rates["Material"].fillna("").astype(str)
    )

    edited_rates["Unit"] = (
        edited_rates["Unit"].fillna("").astype(str)
    )

    edited_rates["Rate (NPR)"] = pd.to_numeric(
        edited_rates["Rate (NPR)"],
        errors="coerce",
    ).fillna(0)

    rate_map = {}

    for _, row in edited_rates.iterrows():
        rate_map[row["Material"]] = row["Rate (NPR)"]

    # --------------------------------------------------------
    # B. MATERIAL QUANTITIES
    # --------------------------------------------------------

    st.divider()
    st.subheader("B. Material Quantities")

    material_quantities = {}

    for i, (_, row) in enumerate(edited_rates.iterrows()):

        material = row["Material"]
        unit = row["Unit"]

        if not material:
            continue

        with st.container(border=True):

            c1, c2, c3 = st.columns(3)

            with c1:
                st.write(f"**{material}**")
                st.caption(f"Unit: {unit}")

            with c2:
                quantity = st.number_input(
                    f"Quantity ({unit})",
                    min_value=0.0,
                    value=0.0,
                    step=1.0,
                    key=f"material_quantity_{i}",
                )

            with c3:
                st.metric(
                    "Unit Rate",
                    money(row["Rate (NPR)"]),
                )

            material_quantities[material] = (
                quantity, unit, row["Rate (NPR)"]
            )

    # --------------------------------------------------------
    # C. LABOUR COST
    # --------------------------------------------------------

    st.divider()
    st.subheader("C. Labour Cost Estimator")

    labour_items = []

    for i, (trade, default_rate) in enumerate(LABOUR_DEFAULTS):

        with st.expander(trade):

            c1, c2 = st.columns(2)

            with c1:
                workers = st.number_input(
                    "Number of workers",
                    min_value=0,
                    value=0,
                    key=f"labour_workers_{i}",
                )

            with c2:
                days = st.number_input(
                    "Working days",
                    min_value=0,
                    value=0,
                    key=f"labour_days_{i}",
                )

            daily_rate = st.number_input(
                "Daily rate (NPR/person/day)",
                min_value=0.0,
                value=default_rate,
                step=100.0,
                key=f"labour_rate_{i}",
            )

            labour_items.append({
                "Item": trade,
                "Category": "Labour",
                "Quantity": workers * days,
                "Unit": "Person-days",
                "Rate (NPR)": daily_rate,
                "Amount (NPR)": workers * days * daily_rate,
            })

    # --------------------------------------------------------
    # D. EQUIPMENT RENTAL
    # --------------------------------------------------------

    st.divider()
    st.subheader("D. Equipment Rental Estimator")

    equipment_items = []

    for i, (equipment, default_rate) in enumerate(EQUIPMENT_DEFAULTS):

        with st.expander(equipment):

            c1, c2 = st.columns(2)

            with c1:
                units = st.number_input(
                    "Equipment units",
                    min_value=0,
                    value=0,
                    key=f"equipment_units_{i}",
                )

            with c2:
                rental_days = st.number_input(
                    "Rental days",
                    min_value=0,
                    value=0,
                    key=f"equipment_days_{i}",
                )

            daily_rate = st.number_input(
                "Daily rental rate (NPR)",
                min_value=0.0,
                value=default_rate,
                step=500.0,
                key=f"equipment_rate_{i}",
            )

            equipment_items.append({
                "Item": equipment,
                "Category": "Equipment",
                "Quantity": units * rental_days,
                "Unit": "Equipment-days",
                "Rate (NPR)": daily_rate,
                "Amount (NPR)": units * rental_days * daily_rate,
            })

    # --------------------------------------------------------
    # E. PROJECT CHARGES
    # --------------------------------------------------------

    st.divider()
    st.subheader("E. Additional Project Charges")

    c1, c2, c3 = st.columns(3)

    with c1:
        overhead = st.number_input(
            "Overhead (%)",
            min_value=0.0,
            value=5.0,
            key="cost_overhead",
        )

    with c2:
        contingency = st.number_input(
            "Contingency (%)",
            min_value=0.0,
            value=5.0,
            key="cost_contingency",
        )

    with c3:
        vat = st.number_input(
            "VAT (%)",
            min_value=0.0,
            value=13.0,
            key="cost_vat",
        )

    st.caption(
        "Confirm applicable tax treatment and contract conditions. "
        "The tool applies the entered percentages to the direct "
        "cost subtotal."
    )

    # --------------------------------------------------------
    # F. CALCULATE PROJECT COST
    # --------------------------------------------------------

    if st.button(
        "Calculate Professional Project Cost",
        type="primary",
        use_container_width=True,
        key="calculate_professional_cost",
    ):

        all_items = []

        for material, values in material_quantities.items():

            quantity, unit, rate = values

            all_items.append({
                "Item": material,
                "Category": "Material",
                "Quantity": quantity,
                "Unit": unit,
                "Rate (NPR)": rate,
                "Amount (NPR)": quantity * rate,
            })

        all_items.extend(labour_items)
        all_items.extend(equipment_items)

        detailed_df = pd.DataFrame(all_items)

        material_total = detailed_df.loc[
            detailed_df["Category"] == "Material",
            "Amount (NPR)",
        ].sum()

        labour_total = detailed_df.loc[
            detailed_df["Category"] == "Labour",
            "Amount (NPR)",
        ].sum()

        equipment_total = detailed_df.loc[
            detailed_df["Category"] == "Equipment",
            "Amount (NPR)",
        ].sum()

        direct_cost = (
            material_total + labour_total + equipment_total
        )

        overhead_amount = direct_cost * overhead / 100
        contingency_amount = direct_cost * contingency / 100

        taxable_amount = (
            direct_cost + overhead_amount + contingency_amount
        )

        vat_amount = taxable_amount * vat / 100
        grand_total = taxable_amount + vat_amount

        summary_df = pd.DataFrame([
            ["Material Cost", material_total],
            ["Labour Cost", labour_total],
            ["Equipment Cost", equipment_total],
            ["Direct Construction Cost", direct_cost],
            ["Overhead", overhead_amount],
            ["Contingency", contingency_amount],
            ["Taxable Amount", taxable_amount],
            ["VAT", vat_amount],
            ["Estimated Project Total", grand_total],
        ], columns=["Description", "Amount (NPR)"])

        st.session_state.cost_result = {
            "details": detailed_df,
            "summary": summary_df,
            "total": grand_total,
            "project": project_name,
            "location": project_location,
        }

    # --------------------------------------------------------
    # G. DISPLAY RESULTS
    # --------------------------------------------------------

    if "cost_result" in st.session_state:

        result = st.session_state.cost_result

        st.divider()
        st.subheader("F. Professional Cost Summary")

        st.write(f"**Project:** {result['project']}")
        st.write(f"**Location:** {result['location']}")

        st.metric(
            "Estimated Project Cost",
            money(result["total"]),
        )

        st.markdown("#### Cost Breakdown")

        st.dataframe(
            result["summary"],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("#### Detailed Cost Schedule")

        st.dataframe(
            result["details"],
            use_container_width=True,
            hide_index=True,
        )

        download_reports(
            result["details"],
            "civilai_professional_project_estimate",
            "Professional Project Cost Estimate",
            result["project"],
            result["location"],
        )

        summary_csv = result["summary"].to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "📥 Download Cost Summary CSV",
            summary_csv,
            file_name="civilai_cost_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )

    show_warning()


# ============================================================
# MODULE 6 - DETAILED BOQ & MATERIALS
# ============================================================

with tabs[5]:

    st.header("Detailed BOQ & Material Estimation")

    st.write(
        "Combine concrete and brickwork material estimates "
        "into one detailed material schedule."
    )

    st.subheader("A. Concrete Materials")

    c1, c2 = st.columns(2)

    with c1:
        concrete_volume = st.number_input(
            "Concrete quantity (m³)",
            min_value=0.0,
            value=10.0,
            key="detail_concrete_volume",
        )

    with c2:
        mix_name = st.selectbox(
            "Concrete mix ratio",
            ["1:1.5:3", "1:2:4", "1:3:6"],
            key="detail_mix",
        )

    mix_map = {
        "1:1.5:3": (1, 1.5, 3),
        "1:2:4": (1, 2, 4),
        "1:3:6": (1, 3, 6),
    }

    cr, sr, ar = mix_map[mix_name]

    concrete_materials = calculate_concrete(
        concrete_volume, cr, sr, ar
    )

    st.subheader("B. Brickwork Materials")

    brick_volume = st.number_input(
        "Brickwork quantity (m³)",
        min_value=0.0,
        value=5.0,
        key="detail_brick_volume",
    )

    detail_brick_wastage = st.slider(
        "Brick wastage (%)",
        0, 20, 5,
        key="detail_brick_wastage",
    )

    brick_materials = calculate_brickwork(
        brick_volume,
        230,
        110,
        75,
        10,
        detail_brick_wastage,
    )

    st.subheader("C. Material Rate Inputs")

    c1, c2, c3 = st.columns(3)

    with c1:
        cement_rate = st.number_input(
            "Cement rate (NPR/bag)",
            min_value=0.0,
            value=900.0,
            key="detail_cement_rate",
        )

    with c2:
        sand_rate = st.number_input(
            "Sand rate (NPR/m³)",
            min_value=0.0,
            value=2500.0,
            key="detail_sand_rate",
        )

    with c3:
        aggregate_rate = st.number_input(
            "Aggregate rate (NPR/m³)",
            min_value=0.0,
            value=3000.0,
            key="detail_aggregate_rate",
        )

    brick_rate = st.number_input(
        "Brick rate (NPR/piece)",
        min_value=0.0,
        value=20.0,
        key="detail_brick_rate",
    )

    if st.button(
        "Generate Detailed Material Report",
        type="primary",
        key="generate_detailed_report",
    ):

        rows = [
            {
                "Material": "Concrete Cement",
                "Quantity": concrete_materials["Cement"],
                "Unit": "Bags",
                "Rate (NPR)": cement_rate,
            },
            {
                "Material": "Concrete Sand",
                "Quantity": concrete_materials["Sand"],
                "Unit": "m³",
                "Rate (NPR)": sand_rate,
            },
            {
                "Material": "Concrete Aggregate",
                "Quantity": concrete_materials["Aggregate"],
                "Unit": "m³",
                "Rate (NPR)": aggregate_rate,
            },
            {
                "Material": "Brickwork Cement",
                "Quantity": brick_materials["Cement"],
                "Unit": "Bags",
                "Rate (NPR)": cement_rate,
            },
            {
                "Material": "Brickwork Sand",
                "Quantity": brick_materials["Sand"],
                "Unit": "m³",
                "Rate (NPR)": sand_rate,
            },
            {
                "Material": "Bricks",
                "Quantity": brick_materials["Bricks"],
                "Unit": "Pieces",
                "Rate (NPR)": brick_rate,
            },
        ]

        material_df = pd.DataFrame(rows)

        material_df["Amount (NPR)"] = (
            material_df["Quantity"] * material_df["Rate (NPR)"]
        )

        st.session_state.detailed_material_result = material_df

    if "detailed_material_result" in st.session_state:

        df = st.session_state.detailed_material_result.copy()

        st.divider()
        st.subheader("Detailed Material Schedule")

        st.dataframe(
            df.style.format({
                "Quantity": "{:,.3f}",
                "Rate (NPR)": "{:,.2f}",
                "Amount (NPR)": "{:,.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

        total_material_cost = df["Amount (NPR)"].sum()

        st.metric(
            "Total Estimated Material Cost",
            money(total_material_cost),
        )

        download_reports(
            df,
            "civilai_detailed_material_report",
            "Detailed BOQ and Material Schedule",
        )

    show_warning()


# ============================================================
# 7. APPLICATION FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px; color:#64748b;">
    <h3 style="color:#12345a;">🏗️ CivilAI Nepal</h3>
    Professional Civil Engineering and Construction Estimation<br>
    Designed for Nepal 🇳🇵<br>
    <small>© 2026 CivilAI Nepal | All rights reserved</small>
</div>
""", unsafe_allow_html=True)
