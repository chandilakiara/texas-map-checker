import random
import streamlit as st
import pandas as pd

st.title("Texas Map Checker")
st.write("Is a map unusually good for one party? We compare it with computer-drawn maps.")
st.warning("TEST VERSION: all numbers below are made up.")

random.seed(1)
simulated = [round(random.gauss(22, 2)) for _ in range(2000)]
current = 28

counts = pd.Series(simulated).value_counts().sort_index()
st.subheader("Seats won by Party A (out of 38) in 2,000 computer maps")
st.bar_chart(counts)

share = sum(s < current for s in simulated) / len(simulated)
st.metric("Party A seats on the map being checked", current)
st.write(f"This map gives Party A more seats than {share:.0%} of the computer maps.")
