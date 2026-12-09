"""Fetches the key policy rate from Norges Bank's open API."""
import csv
import io

import requests

POLICY_RATE_URL = "https://data.norges-bank.no/api/data/IR/B.KPRA.SD."

# Used if the API cannot be reached. Update it when Norges Bank changes the rate.
FALLBACK_RATE = 4.5
FALLBACK_DATE = "2026-12-08"


def _fetch(params: dict) -> list[dict]:
    """Ask Norges Bank for policy rate data and return the rows as dictionaries."""
    all_params = {"format": "csv", "locale": "en", **params}
    response = requests.get(POLICY_RATE_URL, params=all_params, timeout=10)
    response.raise_for_status()
    reader = csv.DictReader(io.StringIO(response.text), delimiter=";")
    return list(reader)


def get_current_policy_rate() -> tuple[str, float]:
    """Return (date, rate) for the latest key policy rate."""
    rows = _fetch({"lastNObservations": 1})
    return rows[0]["TIME_PERIOD"], float(rows[0]["OBS_VALUE"])


def get_policy_rate_history(start_date: str) -> list[tuple[str, float]]:
    """Return a list of (date, rate) from start_date until today."""
    rows = _fetch({"startPeriod": start_date})
    return [(row["TIME_PERIOD"], float(row["OBS_VALUE"])) for row in rows]

def get_policy_rate_with_fallback() -> tuple[str, float, bool]:
    """Return (date, rate, from_api). If Norges Bank cannot be reached,
    the stored fallback rate is used and from_api is False."""
    try:
        date, rate = get_current_policy_rate()
        return date, rate, True
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return FALLBACK_DATE, FALLBACK_RATE, False


if __name__ == "__main__":
    print(get_current_policy_rate())
    print(get_policy_rate_history("2026-11-01")[:3])