
import streamlit as st

st.set_page_config(page_title="Test")
st.title("Student Career Roadmap")
st.success("Streamlit is running!")

st.write("Testing Prolog connection...")

try:
    from prolog_bridge import PrologBridge

    st.write("Import successful!")

    bridge = PrologBridge()
    st.write("Prolog connected!")

    catalog = bridge.catalog()
    st.write("Catalog loaded!")

    st.write("Careers:", catalog["careers"])

except Exception as e:
    st.error(f"Error: {e}")
