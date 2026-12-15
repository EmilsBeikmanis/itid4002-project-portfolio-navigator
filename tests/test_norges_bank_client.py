"""Tests for data/norges_bank_client.py (US 4).
The tests do not contact Norges Bank. They replace the call to the API with a
fake answer, so they work without internet and do not change when the rate changes."""
import pytest
import requests

from data import norges_bank_client as norges_bank

# The same format as a real answer from Norges Bank, but with fewer columns
HEADER = "FREQ;INSTRUMENT_TYPE;TENOR;TIME_PERIOD;OBS_VALUE"


class FakeResponse:
    """Behaves like the response from requests.get, with the text we choose."""

    def __init__(self, text: str):
        self.text = text

    def raise_for_status(self):
        pass


def answer_with(monkeypatch, text: str):
    """Make every call to the API return the given text."""
    monkeypatch.setattr(norges_bank.requests, "get", lambda *args, **kwargs: FakeResponse(text))


def test_current_rate_is_read_from_the_api(monkeypatch):
    answer_with(monkeypatch, f"{HEADER}\nB;KPRA;SD;2026-12-14;4.5\n")
    assert norges_bank.get_policy_rate_with_fallback() == ("2026-12-14", 4.5, True)


def test_history_is_read_as_a_list_of_dates_and_rates(monkeypatch):
    answer_with(monkeypatch, f"{HEADER}\nB;KPRA;SD;2024-01-02;4.5\nB;KPRA;SD;2025-06-19;4.25\n")
    assert norges_bank.get_policy_rate_history("2024-01-01") == [("2024-01-02", 4.5), ("2025-06-19", 4.25)]


def test_fallback_rate_is_used_when_norges_bank_cannot_be_reached(monkeypatch):
    def no_connection(*args, **kwargs):
        raise requests.ConnectionError("No internet")

    monkeypatch.setattr(norges_bank.requests, "get", no_connection)
    date, rate, from_api = norges_bank.get_policy_rate_with_fallback()
    assert (date, rate) == (norges_bank.FALLBACK_DATE, norges_bank.FALLBACK_RATE)
    assert from_api is False


@pytest.mark.parametrize("text", [
    "",                                         # empty answer
    f"{HEADER}\n",                              # no rows
    "<html>Service unavailable</html>",         # an error page instead of data
    f"{HEADER}\nB;KPRA;SD;2026-12-14;abc\n",    # text where the rate should be
])
def test_fallback_rate_is_used_when_the_answer_cannot_be_read(monkeypatch, text):
    answer_with(monkeypatch, text)
    assert norges_bank.get_policy_rate_with_fallback()[2] is False
