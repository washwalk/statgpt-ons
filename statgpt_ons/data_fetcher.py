import logging
import re
from typing import Any

import onspy
import pandas as pd

from .models import ONSObservation, ONSResponse, QueryIntent

logger = logging.getLogger(__name__)


class ONSDataFetcher:
    def list_datasets(self, limit: int | None = None) -> pd.DataFrame:
        return onspy.list_datasets(limit=limit)

    def get_dataset_info(self, dataset_id: str) -> dict[str, Any]:
        return onspy.get_dataset_info(dataset_id)

    def get_dimensions(self, dataset_id: str) -> list[str]:
        return onspy.get_dimensions(dataset_id)

    def get_dimension_options(
        self, dataset_id: str, dimension: str, limit: int | None = 20
    ) -> list[str]:
        return onspy.get_dimension_options(dataset_id, dimension, limit=limit)

    def get_observations(
        self, dataset_id: str, filters: dict[str, str]
    ) -> pd.DataFrame:
        return onspy.get_observations(dataset_id, filters=filters)

    def fetch(self, intent: QueryIntent, trend_periods: int = 12) -> ONSResponse:
        try:
            df = self.get_observations(intent.dataset_id, intent.filters)
        except Exception as e:
            return ONSResponse(query=intent, error=str(e))

        if df.empty:
            return ONSResponse(
                query=intent,
                error=f"No data returned for dataset '{intent.dataset_id}'",
            )

        val_col = self._resolve_value_column(df, intent)
        time_col = self._resolve_time_column(df, intent)

        dataset_info = {}
        try:
            dataset_info = self.get_dataset_info(intent.dataset_id)
        except Exception:
            pass

        observations: list[ONSObservation] = []
        seen: set[str] = set()
        for _, row in df.iterrows():
            raw_val = row.get(val_col)
            try:
                value = float(raw_val) if raw_val is not None else float("nan")
            except (ValueError, TypeError):
                continue
            time_str = str(row.get(time_col, "")).strip()
            if not time_str or time_str in seen:
                continue
            seen.add(time_str)

            meta = {
                k: str(row[k])
                for k in row.index
                if k not in (val_col, time_col) and pd.notna(row[k])
            }
            observations.append(
                ONSObservation(time_period=time_str, value=value, metadata=meta)
            )

        observations.sort(key=self._sort_key, reverse=True)

        latest = next((o for o in observations if not self._is_suppressed(o)), None)
        trend = (
            [o for o in observations if not self._is_suppressed(o)][:trend_periods]
            if len(observations) > 1
            else observations
        )

        return ONSResponse(
            query=intent,
            latest=latest,
            trend=trend,
            dataset_info=dataset_info,
        )

    def _resolve_value_column(
        self, df: pd.DataFrame, intent: QueryIntent
    ) -> str:
        numeric_cols = [
            c for c in df.columns if df[c].dtype in ("float64", "int64", "Float64", "Int64")
        ]
        if numeric_cols:
            return numeric_cols[0]
        return df.columns[0]

    def _resolve_time_column(
        self, df: pd.DataFrame, intent: QueryIntent
    ) -> str:
        for candidate in ("Time", "mmm-yy", "time", "date", "period"):
            if candidate in df.columns:
                return candidate
        return df.columns[0]

    def _sort_key(self, obs: ONSObservation) -> tuple:
        t = obs.time_period
        m = re.match(r"(\w{3})-(\d{2,4})$", t)
        if m:
            month_abbr = m.group(1).lower()
            year = m.group(2)
            months = {
                "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
                "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
            }
            y = int(year)
            if len(year) == 2:
                y = 1900 + y if y >= 50 else 2000 + y
            return (y, months.get(month_abbr, 0))
        m = re.match(r"(\d{4})$", t)
        if m:
            return (int(m.group(1)), 0)
        m = re.match(r"(\w+)-(\w+)-(\d{4})", t)
        if m:
            return (int(m.group(3)), 0)
        m = re.match(r"(\w+)-(\w+) (\d{4})", t)
        if m:
            return (int(m.group(3)), 0)
        return (0, 0)

    def _is_suppressed(self, obs: ONSObservation) -> bool:
        import math
        if math.isnan(obs.value):
            return True
        marking = obs.metadata.get("Data Marking", "")
        return marking in (".", "..", "x", "*")
