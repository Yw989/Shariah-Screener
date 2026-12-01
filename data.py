"""Fetch a company's numbers from Yahoo Finance (via yfinance).

`fetch_company(ticker)` returns a dictionary in the format that
screener.screen_company() expects. Any value Yahoo doesn't have is None,
so the screener marks that rule as REVIEW instead of crashing.
"""

import yfinance as yf

# Yahoo uses different row names for the same thing on different
# companies, so we try each name in order and use the first one found.
CASH_ROWS = [
    "Cash Cash Equivalents And Short Term Investments",
    "Cash And Cash Equivalents",
]
RECEIVABLES_ROWS = ["Receivables", "Accounts Receivable"]
INTEREST_INCOME_ROWS = ["Interest Income", "Interest Income Non Operating"]


def _latest_value(table, row_names):
    """Return the most recent number from a yfinance financial table.

    Tables have one row per item and one column per year (newest first).
    Returns None if the table or row is missing, or the value is blank.
    """
    try:
        for name in row_names:
            if name in table.index:
                value = table.loc[name].dropna()
                if len(value) > 0:
                    return float(value.iloc[0])
    except Exception:
        pass
    return None


def _safe(get):
    """Run `get()` and return None if it fails (e.g. no internet, bad ticker)."""
    try:
        return get()
    except Exception:
        return None


def fetch_company(ticker):
    """Fetch one company's data and return it in the screener's format."""
    ticker = ticker.strip().upper()
    stock = yf.Ticker(ticker)

    info = _safe(lambda: stock.info) or {}
    balance_sheet = _safe(lambda: stock.balance_sheet)
    income_statement = _safe(lambda: stock.income_stmt)

    return {
        "ticker": ticker,
        "name": info.get("longName") or info.get("shortName"),
        "industry": info.get("industry"),
        "market_cap": info.get("marketCap"),
        "debt": info.get("totalDebt"),
        "cash_and_investments": _latest_value(balance_sheet, CASH_ROWS),
        "receivables": _latest_value(balance_sheet, RECEIVABLES_ROWS),
        "interest_income": _latest_value(income_statement, INTEREST_INCOME_ROWS),
        "revenue": info.get("totalRevenue"),
    }
