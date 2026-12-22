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

st.markdown(f'''<style>
:root {{
  --civilai-page-bg:#f4f8fc; --civilai-panel-bg:#ffffff;
  --civilai-panel-alt:#edf3f8; --civilai-text:#18324a;
  --civilai-muted:#60758a; --civilai-border:#dce7f0;
