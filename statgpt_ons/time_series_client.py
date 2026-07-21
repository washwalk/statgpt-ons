import csv
import re
from dataclasses import dataclass
from datetime import date, datetime
from io import StringIO
from urllib.parse import urlencode, urlsplit

import requests

from .metric_specs import MetricSpec


class ONSTimeSeriesError(Exception):
    """Raised when an ONS time-series download cannot be fetched or parsed."""


@dataclass(frozen=True)
class ONSTimeSeriesObservation:
    period: str
    value: float


@dataclass(frozen=True)
class ONSTimeSeries:
    title: str
    series_code: str
    dataset_code: str
    unit: str
    release_date: date
    next_release: str
    important_notes: str
    observations: tuple[ONSTimeSeriesObservation, ...]

    @property
    def latest(self) -> ONSTimeSeriesObservation:
        return self.observations[-1]


class ONSTimeSeriesClient:
    DOWNLOAD_URL = "https://www.ons.gov.uk/generator"
    _MONTHS = {
        "JAN": 1,
        "FEB": 2,
        "MAR": 3,
        "APR": 4,
        "MAY": 5,
        "JUN": 6,
        "JUL": 7,
        "AUG": 8,
        "SEP": 9,
        "OCT": 10,
        "NOV": 11,
        "DEC": 12,
    }
    _MISSING_VALUES = {"", ".", "..", "...", "-", "x", "X"}

    def __init__(
        self,
        session: requests.Session | None = None,
        timeout: float = 10.0,
    ):
        self._session = session or requests.Session()
        self._timeout = timeout

    def fetch(self, spec: MetricSpec) -> ONSTimeSeries:
        if spec.source.kind != "ons_time_series":
            raise ONSTimeSeriesError(
                f"Metric '{spec.metric_id}' is not an ONS time series"
            )
        if not spec.source.series_code or not spec.source.dataset_code:
            raise ONSTimeSeriesError(
                f"Metric '{spec.metric_id}' has incomplete source codes"
            )

        url = self._build_download_url(spec.source.url)
        try:
            response = self._session.get(url, timeout=self._timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ONSTimeSeriesError(
                f"Could not download ONS series '{spec.source.series_code}'"
            ) from exc

        return self.parse(response.text, spec)

    def parse(self, content: str, spec: MetricSpec) -> ONSTimeSeries:
        if spec.source.kind != "ons_time_series":
            raise ONSTimeSeriesError(
                f"Metric '{spec.metric_id}' is not an ONS time series"
            )

        metadata: dict[str, str] = {}
        observations: list[tuple[tuple[int, int], ONSTimeSeriesObservation]] = []
        seen_periods: set[str] = set()
        period_pattern = self._period_pattern(spec)

        try:
            rows = csv.reader(StringIO(content))
            for row in rows:
                if len(row) < 2:
                    continue
                key = row[0].strip()
                raw_value = row[1].strip()
                period_key = self._period_key(key, period_pattern)
                if period_key is None:
                    metadata[key] = raw_value
                    continue
                if raw_value in self._MISSING_VALUES:
                    continue
                if key in seen_periods:
                    raise ONSTimeSeriesError(f"Duplicate ONS period '{key}'")
                try:
                    value = float(raw_value.replace(",", ""))
                except ValueError as exc:
                    raise ONSTimeSeriesError(
                        f"Invalid value '{raw_value}' for ONS period '{key}'"
                    ) from exc
                seen_periods.add(key)
                observations.append(
                    (period_key, ONSTimeSeriesObservation(period=key, value=value))
                )
        except csv.Error as exc:
            raise ONSTimeSeriesError("Invalid ONS CSV response") from exc

        required = ("Title", "CDID", "Source dataset ID", "Release date")
        missing = [key for key in required if not metadata.get(key)]
        if missing:
            raise ONSTimeSeriesError(
                f"ONS CSV is missing metadata: {', '.join(missing)}"
            )

        expected_series = spec.source.series_code
        expected_dataset = spec.source.dataset_code
        if not expected_series or not expected_dataset:
            raise ONSTimeSeriesError(
                f"Metric '{spec.metric_id}' has incomplete source codes"
            )
        if metadata["CDID"].upper() != expected_series.upper():
            raise ONSTimeSeriesError(
                f"Expected ONS series '{expected_series}', got '{metadata['CDID']}'"
            )
        if metadata["Source dataset ID"].upper() != expected_dataset.upper():
            raise ONSTimeSeriesError(
                "Expected ONS dataset "
                f"'{expected_dataset}', got '{metadata['Source dataset ID']}'"
            )
        if not observations:
            raise ONSTimeSeriesError(
                f"ONS CSV contains no {period_pattern} observations"
            )

        try:
            release_date = datetime.strptime(
                metadata["Release date"], "%d-%m-%Y"
            ).date()
        except ValueError as exc:
            raise ONSTimeSeriesError(
                f"Invalid ONS release date '{metadata['Release date']}'"
            ) from exc

        observations.sort(key=lambda item: item[0])
        return ONSTimeSeries(
            title=metadata["Title"],
            series_code=metadata["CDID"],
            dataset_code=metadata["Source dataset ID"],
            unit=metadata.get("Unit", ""),
            release_date=release_date,
            next_release=metadata.get("Next release", ""),
            important_notes=metadata.get("Important notes", ""),
            observations=tuple(observation for _, observation in observations),
        )

    @classmethod
    def _build_download_url(cls, source_url: str) -> str:
        source = urlsplit(source_url)
        if source.scheme != "https" or source.netloc != "www.ons.gov.uk":
            raise ONSTimeSeriesError(f"Invalid ONS source URL '{source_url}'")
        query = urlencode({"format": "csv", "uri": source.path})
        return f"{cls.DOWNLOAD_URL}?{query}"

    @staticmethod
    def _period_pattern(spec: MetricSpec) -> str:
        if spec.frequency == "annual":
            return "annual"
        if spec.frequency in {"monthly", "monthly_release"}:
            return "monthly"
        raise ONSTimeSeriesError(
            f"Unsupported frequency '{spec.frequency}' for '{spec.metric_id}'"
        )

    @classmethod
    def _period_key(
        cls, period: str, period_pattern: str
    ) -> tuple[int, int] | None:
        if period_pattern == "annual":
            match = re.fullmatch(r"(\d{4})", period)
            return (int(match.group(1)), 0) if match else None

        match = re.fullmatch(r"(\d{4}) ([A-Za-z]{3})", period)
        if not match:
            return None
        month = cls._MONTHS.get(match.group(2).upper())
        return (int(match.group(1)), month) if month else None
