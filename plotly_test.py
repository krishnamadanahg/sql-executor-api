import warnings
import logging

# Suppress Python warnings globally
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Suppress plotly and streamlit logging warnings
logging.getLogger("plotly").setLevel(logging.ERROR)
logging.getLogger("streamlit").setLevel(logging.ERROR)

import streamlit as st
import plotly.express as px

fig = px.bar(x=[1, 2, 3], y=[3, 1, 6])

st.title("Minimal Plotly Test")

# Pass minimal config without deprecated kwargs
st.plotly_chart(fig, width='stretch', config={"responsive": True})
