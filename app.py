"""Shariah Stock Screener web app. Run with: streamlit run app.py"""

import streamlit as st

import data
from screener import screen_company

st.set_page_config(page_title="Shariah Stock Screener", page_icon=":material/balance:")

# Every badge shows an icon AND a word, so the result never relies on colour alone.
# The colours themselves are set in .streamlit/config.toml.
BADGES = {
    "PASS": ":green-badge[:material/check_circle: PASS]",
    "FAIL": ":red-badge[:material/cancel: FAIL]",
    "REVIEW": ":orange-badge[:material/help: REVIEW]",
    "NO DATA": ":gray-badge[:material/do_not_disturb_on: NO DATA]",
}

# The values screener.py uses. If all are missing, we show NO DATA.
DATA_FIELDS = [
    "industry", "market_cap", "debt", "cash_and_investments",
    "receivables", "interest_income", "revenue",
]

DISCLAIMER = (
    "This is an educational project, not a religious ruling or investment advice. "
    "Please consult a qualified scholar or adviser before investing."
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_tickers(text):
    """Turn 'aapl, msft,  jpm' into ['AAPL', 'MSFT', 'JPM'] (no blanks or repeats)."""
    tickers = []
    for part in text.split(","):
        ticker = part.strip().upper()
        if ticker and ticker not in tickers:
            tickers.append(ticker)
    return tickers


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_company(ticker):
    """Fetch from Yahoo Finance, remembering results for an hour to stay fast."""
    return data.fetch_company(ticker)


def screen(company):
    """Screen a company, and label it NO DATA if we found nothing at all."""
    report = screen_company(company)
    report["name"] = company.get("name") or company.get("ticker") or "Unnamed company"
    if all(company.get(field) is None for field in DATA_FIELDS):
        report["result"] = "NO DATA"
    return report


def percent(value):
    return "—" if value is None else f"{value * 100:.1f}%"


def show_summary(reports):
    """Counts at the top: how many passed, failed, need review, or had no data."""
    results = [r["result"] for r in reports]
    columns = st.columns(4)
    for column, (label, key) in zip(
        columns,
        [("Passed", "PASS"), ("Failed", "FAIL"), ("Need review", "REVIEW"), ("No data", "NO DATA")],
    ):
        column.metric(label, results.count(key))


def show_results_table(reports):
    rows = ["| Company | Ticker | Result |", "| --- | --- | --- |"]
    for r in reports:
        rows.append(f"| {r['name']} | {r['ticker'] or '—'} | {BADGES[r['result']]} |")
    st.markdown("\n".join(rows))


def show_details(report):
    """One rule per row: its value, the limit, and whether it passed."""
    rows = ["| Rule | Value | Limit | Result |", "| --- | --- | --- | --- |"]
    for rule in report["rules"]:
        if rule["rule"] == "Business activity":
            value = rule["value"] or "Unknown"
            limit = "Permissible industry"
        else:
            value = percent(rule["value"])
            limit = f"Below {percent(rule['limit'])}"
        rows.append(f"| {rule['rule']} | {value} | {limit} | {BADGES[rule['status']]} |")
    st.markdown("\n".join(rows))

    # The reasons explain each result in plain words (e.g. purification).
    for rule in report["rules"]:
        st.caption(f"**{rule['rule']}:** {rule['reason']}")


def show_report_list(reports):
    """Summary, then the table, then a clickable section per company."""
    st.write("")
    show_summary(reports)
    st.write("")
    show_results_table(reports)
    st.write("")
    st.markdown("##### Details")
    for r in reports:
        label = f"{r['name']} ({r['ticker']})" if r["ticker"] else r["name"]
        with st.expander(label):
            show_details(r)


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

st.title("Shariah Stock Screener")
st.markdown("Check whether a company's shares meet common Shariah screening rules, and see why.")
st.write("")

screen_tab, manual_tab, rules_tab = st.tabs([
    ":material/search: Screen stocks",
    ":material/edit_note: Manual entry",
    ":material/menu_book: The rules",
])

# --- Tab 1: screen by ticker -----------------------------------------------
with screen_tab:
    text = st.text_input(
        "Stock tickers, separated by commas",
        placeholder="AAPL, MSFT, JPM",
    )
    if st.button("Run screen", type="primary", icon=":material/play_arrow:"):
        tickers = parse_tickers(text)
        if not tickers:
            st.warning("Type at least one ticker, for example AAPL.", icon=":material/info:")
        else:
            with st.spinner("Fetching company data from Yahoo Finance..."):
                st.session_state["reports"] = [screen(fetch_company(t)) for t in tickers]

    # Kept in session_state so results stay on screen when other widgets change.
    if st.session_state.get("reports"):
        show_report_list(st.session_state["reports"])

# --- Tab 2: manual entry -----------------------------------------------------
with manual_tab:
    st.markdown(
        "Type in numbers from a company's annual report. Use the same currency and "
        "units for every amount (for example, millions of AED). Leave a box empty if "
        "you don't know the number, and that rule will be marked for review."
    )
    with st.form("manual_form"):
        name = st.text_input("Company name")
        industry = st.text_input("Industry", placeholder="e.g. Real Estate, Telecom, Banks")
        left, right = st.columns(2)
        market_cap = left.number_input("Market cap", min_value=0.0, value=None)
        debt = right.number_input("Total debt", min_value=0.0, value=None)
        cash = left.number_input("Cash & short-term investments", min_value=0.0, value=None)
        receivables = right.number_input("Receivables", min_value=0.0, value=None)
        interest = left.number_input("Interest income", min_value=0.0, value=None)
        revenue = right.number_input("Total revenue", min_value=0.0, value=None)
        submitted = st.form_submit_button("Run screen", type="primary", icon=":material/play_arrow:")

    if submitted:
        company = {
            "ticker": None,
            "name": name.strip() or None,
            "industry": industry.strip() or None,
            "market_cap": market_cap,
            "debt": debt,
            "cash_and_investments": cash,
            "receivables": receivables,
            "interest_income": interest,
            "revenue": revenue,
        }
        report = screen(company)
        st.write("")
        st.markdown(f"#### {report['name']} &nbsp; {BADGES[report['result']]}")
        show_details(report)

# --- Tab 3: the rules, explained simply --------------------------------------
with rules_tab:
    st.markdown("""
A company **passes** only if it meets all five rules. It **fails** if it breaks any one.
It needs **review** if it's in a borderline industry or some data is missing.

#### 1. Business activity
The company's main business must be permissible. Conventional banks, insurance,
alcohol, tobacco and gambling fail. Defence and hotels are flagged for review,
because they may involve prohibited activities.

#### 2. Debt: below 33% of market cap
Islam prohibits riba (interest). Most debt involves paying interest, so companies
that rely heavily on borrowing are excluded.

#### 3. Cash & investments: below 33% of market cap
Large amounts of cash are usually held in interest-earning accounts, so this is limited too.

#### 4. Receivables: below 49% of market cap
Receivables are money owed to the company. A share should mainly represent real
business assets, not debts, because trading debt like a product isn't allowed.

#### 5. Interest income: below 5% of revenue
A small amount of interest income is tolerated, but investors should give that
share of their dividends to charity. This is called purification.

#### Limitations
- We use today's market cap. Professional indices use a 3-year average, so results can change with the share price.
- Scholars don't fully agree on the exact limits. Some use total assets instead of market cap.
- Industry labels and data come from Yahoo Finance and may be too broad, missing or out of date.
""")
    st.write("")
    st.info(DISCLAIMER, icon=":material/info:")

st.write("")
st.divider()
st.caption(DISCLAIMER)
