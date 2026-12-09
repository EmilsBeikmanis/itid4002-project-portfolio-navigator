"""Fetches the key policy rate from Norges Bank's open API."""
import csv
import io

import requests

POLICY_RATE_URL = "https://data.norges-bank.no/api/data/IR/B.KPRA.SD."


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


if __name__ == "__main__":
    print(get_current_policy_rate())
    print(get_policy_rate_history("2026-11-01")[:3])