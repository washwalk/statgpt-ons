import re

from .datasets import ONS_DATASET_REGISTRY, lookup_by_keyword, lookup_by_intent
from .models import QueryIntent


def parse_query(nl_query: str) -> QueryIntent | None:
    query_lower = nl_query.lower().strip()

    intent_patterns = _build_intent_patterns()
    matched_intent = _match_intent(query_lower, intent_patterns)

    if matched_intent:
        return _intent_to_query(matched_intent)

    candidates = lookup_by_keyword(nl_query)
    if candidates:
        return _intent_to_query(candidates[0])

    return None


def _build_intent_patterns() -> dict[str, str]:
    intent_map: dict[str, str] = {}
    for ds in ONS_DATASET_REGISTRY:
        for kw in ds["keywords"]:
            intent_map[kw.lower()] = ds["intent"]
    return intent_map


def _match_intent(
    query_lower: str, intent_patterns: dict[str, str]
) -> dict | None:
    patterns = [
        (r"\bcurrent\s+(cpi|inflation|cpih)\b", "inflation"),
        (r"\b(latest|what('s| is)\s+the)\s+(cpi|inflation|cpih)\b", "inflation"),
        (r"\binflation\b", "inflation"),
        (r"\bcpi\b", "inflation"),
        (r"\b(unemployment|jobless)\s+(rate|trend|figures?)?\b", "unemployment"),
        (r"\bunemployed\b", "unemployment"),
        (r"\bgdp\b", "gdp"),
        (r"\bgross domestic product\b", "gdp"),
        (r"\beconomic growth\b", "gdp"),
        (r"\bpopulation\b", "population"),
        (r"\b(how many people|uk population)\b", "population"),
        (r"\bearnings\b", "earnings"),
        (r"\b(wage|salary|pay|weekly earnings)\b", "earnings"),
        (r"\bhouse prices?\b", "house_prices"),
        (r"\bhousing\b", "house_prices"),
        (r"\bhpi\b", "house_prices"),
        (r"\b(job|vacanc)(ies|y|s)?\b", "job_vacancies"),
        (r"\bhiring\b", "job_vacancies"),
        (r"\bemployment\s+rate\b", "employment"),
        (r"\b(employment|employed)\b", "employment"),
    ]
    for pattern, intent_name in patterns:
        if re.search(pattern, query_lower):
            return lookup_by_intent(intent_name)[0] if lookup_by_intent(intent_name) else None
    return None


def _intent_to_query(ds_config: dict) -> QueryIntent:
    return QueryIntent(
        intent=ds_config["intent"],
        dataset_id=ds_config["id"],
        dataset_title=ds_config["title"],
        display_name=ds_config["display_name"],
        filters=dict(ds_config["default_filters"]),
        unit=ds_config["unit"],
        time_column=ds_config.get("time_column", "Time"),
    )
