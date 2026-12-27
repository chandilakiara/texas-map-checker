import streamlit as st
import pandas as pd

st.title("Texas Map Checker 🔍")
st.write("Same voters, different lines. Who would win more districts?")

results = pd.read_csv("results.csv").set_index("Map")
st.subheader("Districts won by each party (out of 38)")
st.table(results)
st.bar_chart(results, stack=False, color=["#1f77b4", "#d62728"])

st.header("Draft suggested map")
st.image("suggested_map.png")
st.write("Drawn without voting data, trying to keep counties together.")

st.header("How to read this")
st.write("Vote counts use the 2024 presidential election. One election is a "
         "snapshot, and this comparison alone doesn't prove why lines were drawn.")
st.caption("Data: Texas Legislative Council. Counts are estimates. The suggested "
           "map is a practice draft: district sizes can differ from equal by up "
           "to 1%, and voting rights rules are not checked.")
