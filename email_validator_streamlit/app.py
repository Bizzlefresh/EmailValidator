# email_validator_app.py
import re
import dns.resolver
import pandas as pd
import streamlit as st
from datetime import datetime

# -------------------
# Email Syntax Check
# -------------------
def is_valid_email(email):
    """Check if the email matches valid syntax."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# -------------------
# Domain MX Record Check
# -------------------
def domain_has_mx(domain):
    """Check if a domain has MX records."""
    try:
        dns.resolver.resolve(domain, 'MX')
        return True
    except:
        return False

# -------------------
# Streamlit Page Config & Styling
# -------------------
st.set_page_config(
    page_title="Advanced Email Validator",
    page_icon="📧",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS styling
st.markdown("""
    <style>
    .main { background-color: #f9f9f9; }
    .stTextInput>div>div>input {
        border: 2px solid #4CAF50;
        border-radius: 10px;
        padding: 10px;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 8px 16px;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    table {
        border-radius: 10px;
        overflow: hidden;
    }
    </style>
""", unsafe_allow_html=True)

# -------------------
# App Header
# -------------------
st.title("📧 Advanced Email Validator")
st.markdown("Validate emails instantly with **syntax check** ✅ and optional **domain MX verification** 🌐.")
st.markdown("---")

# Session State for history
if "history" not in st.session_state:
    st.session_state.history = []

# -------------------
# Single Email Validation
# -------------------
st.subheader("🔹 Single Email Validation")
email_input = st.text_input(
    "✏️ Enter an email address:",
    placeholder="e.g. johndoe@example.com"
)

if st.button("🚀 Validate Email"):
    if email_input:
        syntax_ok = is_valid_email(email_input)
        domain_ok = False
        result_status = "❌ Invalid"

        if syntax_ok:
            domain = email_input.split("@")[1]
            domain_ok = domain_has_mx(domain)

        if syntax_ok and domain_ok:
            result_status = "✅ Valid"
            color = "green"
        elif syntax_ok and not domain_ok:
            result_status = "⚠️ Valid Syntax, but Domain Not Found"
            color = "orange"
        else:
            color = "red"

        st.markdown(f"<h3 style='color:{color};'>{result_status}</h3>", unsafe_allow_html=True)

        st.session_state.history.append({
            "Email": email_input,
            "Syntax Valid": syntax_ok,
            "Domain Exists": domain_ok,
            "Status": result_status,
            "Checked At": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    else:
        st.warning("⚠️ Please enter an email address!")

# -------------------
# Bulk Email Validation
# -------------------
st.markdown("---")
st.subheader("🔹 Bulk Email Validation from CSV")

uploaded_file = st.file_uploader("📂 Upload a CSV file with an 'Email' column", type=["csv"])

if uploaded_file is not None:
    try:
        df_upload = pd.read_csv(uploaded_file)

        if "Email" not in df_upload.columns:
            st.error("❌ The CSV must contain a column named 'Email'")
        else:
            if st.button("🚀 Validate Bulk Emails"):
                for email in df_upload["Email"].dropna():
                    syntax_ok = is_valid_email(email)
                    domain_ok = False
                    result_status = "❌ Invalid"

                    if syntax_ok:
                        domain = email.split("@")[1]
                        domain_ok = domain_has_mx(domain)

                    if syntax_ok and domain_ok:
                        result_status = "✅ Valid"
                    elif syntax_ok and not domain_ok:
                        result_status = "⚠️ Valid Syntax, but Domain Not Found"

                    st.session_state.history.append({
                        "Email": email,
                        "Syntax Valid": syntax_ok,
                        "Domain Exists": domain_ok,
                        "Status": result_status,
                        "Checked At": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })

                st.success("✅ Bulk validation completed!")

    except Exception as e:
        st.error(f"Error reading file: {e}")

# -------------------
# History Table
# -------------------
st.markdown("---")
st.subheader("📜 Validation History")

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "💾 Download CSV",
        csv,
        "email_validation_history.csv",
        "text/csv",
        key="download-csv"
    )
else:
    st.info("No emails validated yet. Start checking to see results here.")

# -------------------
# Footer
# -------------------
st.markdown("---")
st.caption("Built with ❤️ using Streamlit & dnspython | Supports single & bulk validation")
