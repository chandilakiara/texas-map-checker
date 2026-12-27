import streamlit as st
import pandas as pd

st.title("Texas Map Checker 🔍")
st.write("Did the way the lines were drawn help one side? "
         "We compare the real map with 5,000 computer-drawn maps.")

data = pd.DataFrame(
    {"Democratic seats (out of 38)": [17.0, 13.7]},
    index=["Typical computer map", "Texas 2021 map"],
)
st.bar_chart(data)

st.error("The 2021 map was expected to give Democrats fewer seats "
         "than any of the computer maps did. That's a red flag.")
st.caption("Source: ALARM Project 50-State Simulations. "
           "This is the 2021 map, which Texas replaced in 2025.")

st.header("Draft suggested map")
st.image("suggested_map.png")
st.write("Drawn without any voting data, trying to keep counties together. "
         "This draft splits 15 counties.")
st.caption("A practice draft, not a legal map. Districts can differ from "
           "equal size by up to 1%, and voting rights rules are not checked.")
