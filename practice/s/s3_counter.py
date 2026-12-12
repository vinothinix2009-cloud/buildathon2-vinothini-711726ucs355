import streamlit as st

st.title("🔢 Counter")

if "count" not in st.session_state:      # only on the very first run
    st.session_state.count = 0

col1, col2 = st.columns(2)
if col1.button("+1"):
    st.session_state.count += 1
if col2.button("Reset"):
    st.session_state.count = 0

st.metric("Count", st.session_state.count)
