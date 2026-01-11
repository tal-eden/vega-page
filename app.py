"""Vega Ecosystem - Main Application Entry Point."""

import streamlit as st
from vega_page import render_page

# Page config
st.set_page_config(
    page_title="Vega Ecosystem",
    page_icon="V",
    layout="wide",
)

# Render the Vega page
render_page()
