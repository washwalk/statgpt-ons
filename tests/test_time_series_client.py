from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
import requests

from statgpt_ons.metric_specs import METRIC_SPECS
from statgpt_ons.time_series_client import (
    ONSTimeSeriesClient,
    ONSTimeSeriesError,
)


FIXTURES = Path(__file__).parent / "fixtures" / "ons_time_series"


class FakeResponse:
    def __init__(self, text: str):
        self.text = text

    def raise_for_status(self):
        return None


class FakeSession:
    def __init__(self, text: str = "", error: Exception | None = None):
        self.text = text
        self.error = error
        self.calls = []

    def get(self, url: str, timeout: float):
        self.calls.append((url, timeout))
        if self.error:
            raise self.error
        return FakeResponse(self.text)


def fixture_text(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_fetches_and_parses_monthly_series():
    session = FakeSession(fixture_text("d7g7_mm23.csv"))
    client = ONSTimeSeriesClient(session=session, timeout=3.5)

    series = client.fetch(METRIC_SPECS["inflation_cpi"])

    assert series.title == "CPI ANNUAL RATE 00: ALL ITEMS 2015=100"
    assert series.series_code == "D7G7"
    assert series.dataset_code == "MM23"
    assert series.unit == "%"
    assert series.release_date == date(2026, 6, 17)
    assert [observation.period for observation in series.observations] == [
        "2015 APR",
        "2026 MAR",
        "2026 MAY",
    ]
    assert series.observations[0].value == -0.1
    assert series.latest.period == "2026 MAY"
    assert series.latest.value == 2.8

    url, timeout = session.calls[0]
    parsed_url = urlsplit(url)
    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "www.ons.gov.uk"
    assert parsed_url.path == "/generator"
    assert parse_qs(parsed_url.query) == {
        "format": ["csv"],
        "uri": [
            "/economy/inflationandpriceindices/timeseries/d7g7/mm23"
        ],
    }
    assert timeout == 3.5


def test_parses_annual_series_and_multiline_notes():
    client = ONSTimeSeriesClient()

    series = client.parse(
        fixture_text("ukpop_pop.csv"), METRIC_SPECS["population_estimate"]
    )

    assert series.next_release == "To be announced"
    assert "usually resident population" in series.important_notes
    assert [observation.period for observation in series.observations] == [
        "2023",
        "2024",
        "2025",
    ]
    assert series.latest.value == 69_487_000


def test_rejects_source_identity_mismatch():
    content = fixture_text("d7g7_mm23.csv").replace(
        '"CDID","D7G7"', '"CDID","WRONG"'
    )

    with pytest.raises(ONSTimeSeriesError, match="Expected ONS series"):
        ONSTimeSeriesClient().parse(content, METRIC_SPECS["inflation_cpi"])


def test_rejects_missing_metadata():
    content = '"Title","Example"\n"2026 MAY","2.8"\n'

    with pytest.raises(ONSTimeSeriesError, match="missing metadata"):
        ONSTimeSeriesClient().parse(content, METRIC_SPECS["inflation_cpi"])


def test_wraps_http_errors():
    session = FakeSession(error=requests.Timeout("timed out"))
    client = ONSTimeSeriesClient(session=session)

    with pytest.raises(ONSTimeSeriesError, match="Could not download"):
        client.fetch(METRIC_SPECS["inflation_cpi"])


def test_rejects_workbook_metric_without_http_request():
    session = FakeSession()
    client = ONSTimeSeriesClient(session=session)

    with pytest.raises(ONSTimeSeriesError, match="not an ONS time series"):
        client.fetch(METRIC_SPECS["average_house_price"])

    assert session.calls == []
