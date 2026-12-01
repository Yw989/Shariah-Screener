"""Smoke tests for app.py using Streamlit's AppTest (no internet needed)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import data

APP = str(Path(__file__).parent.parent / "app.py")


def test_app_loads_without_errors():
    at = AppTest.from_file(APP).run()
    assert not at.exception
    assert at.title[0].value == "Shariah Stock Screener"


def test_screen_tab_shows_results(monkeypatch):
    fake = {
        "ticker": "TEST", "name": "Test Corp", "industry": "Software",
        "market_cap": 1000, "debt": 100, "cash_and_investments": 100,
        "receivables": 100, "interest_income": 10, "revenue": 1000,
    }
    monkeypatch.setattr(data, "fetch_company", lambda ticker: fake)

    at = AppTest.from_file(APP).run()
    at.text_input[0].input("test").run()
    at.button[0].click().run()

    assert not at.exception
    passed = [m for m in at.metric if m.label == "Passed"][0]
    assert passed.value == "1"
