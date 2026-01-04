import streamlit as st
import plotly.express as px

fig = px.bar(x=[1, 2, 3], y=[3, 1, 6], title="Minimal Bar Chart")

st.title("Plotly Chart No Warnings Test")

# Use width='stretch' and all config inside config dict
st.plotly_chart(fig, width='stretch', config={"responsive": True, "displayModeBar": True})
