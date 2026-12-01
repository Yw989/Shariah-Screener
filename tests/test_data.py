"""Tests for data.py. These use a fake yfinance Ticker, so no internet is needed."""

import pandas as pd

import data


class FakeTicker:
    """Pretends to be yf.Ticker, returning numbers we choose."""

    def __init__(self, info=None, balance_sheet=None, income_stmt=None):
        self.info = info if info is not None else {}
        self.balance_sheet = balance_sheet if balance_sheet is not None else pd.DataFrame()
        self.income_stmt = income_stmt if income_stmt is not None else pd.DataFrame()


def use_fake(monkeypatch, fake):
    monkeypatch.setattr(data.yf, "Ticker", lambda ticker: fake)


def test_fetch_company_returns_screener_format(monkeypatch):
    years = ["2025", "2024"]  # newest first, like yfinance
    fake = FakeTicker(
        info={"longName": "Test Corp", "industry": "Software", "marketCap": 1000,
              "totalDebt": 100, "totalRevenue": 500},
        balance_sheet=pd.DataFrame(
            {"2025": [150, 80], "2024": [999, 999]},
            index=["Cash Cash Equivalents And Short Term Investments", "Receivables"],
        )[years],
        income_stmt=pd.DataFrame({"2025": [5], "2024": [999]}, index=["Interest Income"]),
    )
    use_fake(monkeypatch, fake)

    assert data.fetch_company(" test ") == {
        "ticker": "TEST", "name": "Test Corp", "industry": "Software",
        "market_cap": 1000, "debt": 100, "cash_and_investments": 150.0,
        "receivables": 80.0, "interest_income": 5.0, "revenue": 500,
    }


def test_missing_values_become_none(monkeypatch):
    use_fake(monkeypatch, FakeTicker())  # Yahoo has nothing for this company
    company = data.fetch_company("NODATA")
    assert company["ticker"] == "NODATA"
    assert all(company[key] is None for key in company if key != "ticker")


def test_yfinance_errors_do_not_crash(monkeypatch):
    class BrokenTicker:
        @property
        def info(self):
            raise ConnectionError("no internet")
        balance_sheet = property(info.fget)
        income_stmt = property(info.fget)

    use_fake(monkeypatch, BrokenTicker())
    company = data.fetch_company("AAPL")
    assert company["market_cap"] is None and company["receivables"] is None
