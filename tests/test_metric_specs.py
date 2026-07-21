from statgpt_ons.metric_specs import METRIC_SPECS, get_metric_spec


EXPECTED_METRICS = {
    "inflation_cpi",
    "inflation_cpih",
    "unemployment_rate",
    "employment_rate",
    "gdp_monthly_growth",
    "population_estimate",
    "earnings_growth",
    "average_house_price",
    "job_vacancies",
}


def test_registry_contains_reviewed_metrics():
    assert set(METRIC_SPECS) == EXPECTED_METRICS


def test_registry_keys_and_sources_are_valid():
    time_series = set()

    for metric_id, spec in METRIC_SPECS.items():
        assert metric_id == spec.metric_id
        assert spec.definition
        assert spec.geography == "United Kingdom"
        assert spec.validation.minimum < spec.validation.maximum
        assert spec.validation.expected_release_interval_days > 0
        assert spec.validation.stale_after_days >= (
            spec.validation.expected_release_interval_days
        )
        assert spec.query_policy.aliases
        assert not (
            set(spec.query_policy.aliases)
            & set(spec.query_policy.ambiguous)
        )
        assert not (
            set(spec.query_policy.aliases)
            & set(spec.query_policy.unsupported)
        )
        assert spec.source.url.startswith("https://www.ons.gov.uk/")

        if spec.source.kind == "ons_time_series":
            assert spec.source.dataset_code
            assert spec.source.series_code
            key = (spec.source.dataset_code, spec.source.series_code)
            assert key not in time_series
            time_series.add(key)
        else:
            assert spec.source.kind == "ons_workbook"
            assert spec.source.dataset_code is None
            assert spec.source.series_code is None


def test_percentage_changes_have_an_explicit_basis():
    for spec in METRIC_SPECS.values():
        if "growth" in spec.metric_id or "inflation" in spec.metric_id:
            assert spec.unit == "percent"
            assert spec.change_basis in {"month_on_month", "year_on_year"}


def test_rate_queries_do_not_map_to_level_metrics():
    vacancies = METRIC_SPECS["job_vacancies"]

    assert vacancies.change_basis == "level"
    assert "vacancy rate" not in vacancies.query_policy.aliases
    assert "vacancy rate" in vacancies.query_policy.unsupported


def test_headline_sources_do_not_use_known_incorrect_proxies():
    sources = {
        spec.source.dataset_code or spec.source.title for spec in METRIC_SPECS.values()
    }

    assert "ashe-tables-25" not in sources
    assert "house-prices-local-authority" not in sources
    assert "online-job-advert-estimates" not in sources


def test_get_metric_spec():
    assert get_metric_spec("inflation_cpi") is METRIC_SPECS["inflation_cpi"]
    assert get_metric_spec("does_not_exist") is None
