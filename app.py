import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
import time

st.set_page_config(page_title="Email Company Identifier", layout="wide")

st.title("Email → Company & Sector Identifier")

# -----------------------------
# Sector Detection
# -----------------------------
def detect_sector(company):

    text = company.lower()

    tech = ["microsoft","google","amazon","apple","intel","ibm","infosys","tcs","wipro","tech","software"]
    auto = ["tesla","motor","auto","car"]
    finance = ["bank","finance","capital","investment"]
    healthcare = ["pharma","health","hospital"]
    ecommerce = ["retail","store","ecommerce"]

    if any(x in text for x in tech):
        return "Technology"

    if any(x in text for x in auto):
        return "Automotive"

    if any(x in text for x in finance):
        return "Finance"

    if any(x in text for x in healthcare):
        return "Healthcare"

    if any(x in text for x in ecommerce):
        return "E-commerce"

    return "Unknown"


# -----------------------------
# Search Company via DuckDuckGo
# -----------------------------
def search_company(domain):

    try:

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        url = f"https://duckduckgo.com/html/?q={domain}+company"

        response = requests.get(url, headers=headers, timeout=10)

        soup = BeautifulSoup(response.text, "html.parser")

        result = soup.find("a", {"class": "result__a"})

        if result:
            return result.text

    except:
        pass

    return domain.split(".")[0].capitalize()


# -----------------------------
# Process Domains (Optimized)
# -----------------------------
def process_domains(domains):

    company_cache = {}

    progress = st.progress(0)

    for i, domain in enumerate(domains):

        company = search_company(domain)

        company_cache[domain] = company

        progress.progress((i+1)/len(domains))

        time.sleep(0.5)

    return company_cache


# -----------------------------
# File Upload
# -----------------------------
uploaded = st.file_uploader("Upload CSV containing emails")

if uploaded:

    df = pd.read_csv(uploaded)

    email_column = df.columns[0]

    st.write("Uploaded Data Preview")
    st.dataframe(df.head())

    # Extract domains
    df["Domain"] = df[email_column].apply(lambda x: str(x).split("@")[-1])

    unique_domains = df["Domain"].unique()

    st.write(f"Unique domains found: {len(unique_domains)}")

    if st.button("Start Processing"):

        st.write("Processing domains...")

        company_cache = process_domains(unique_domains)

        # Map companies back to dataframe
        df["Company"] = df["Domain"].map(company_cache)

        df["Sector"] = df["Company"].apply(detect_sector)

        st.success("Processing Complete")

        st.dataframe(df)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Excel/CSV",
            csv,
            "email_company_results.csv",
            "text/csv"
        )
