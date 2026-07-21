from dataclasses import dataclass
from typing import Literal, Mapping


SourceKind = Literal["ons_time_series", "ons_workbook"]
SeasonalAdjustment = Literal[
    "seasonally_adjusted", "not_seasonally_adjusted", "not_applicable"
]
ChangeBasis = Literal["level", "month_on_month", "year_on_year"]


@dataclass(frozen=True)
class MetricSource:
    kind: SourceKind
    title: str
    url: str
    dataset_code: str | None = None
    series_code: str | None = None
    publisher: str = "Office for National Statistics"


@dataclass(frozen=True)
class MetricValidation:
    minimum: float
    maximum: float
    expected_release_interval_days: int
    stale_after_days: int


@dataclass(frozen=True)
class QueryPolicy:
    aliases: tuple[str, ...]
    ambiguous: tuple[str, ...] = ()
    unsupported: tuple[str, ...] = ()


@dataclass(frozen=True)
class MetricSpec:
    metric_id: str
    display_name: str
    definition: str
    source: MetricSource
    unit: str
    geography: str
    frequency: str
    period_type: str
    seasonal_adjustment: SeasonalAdjustment
    change_basis: ChangeBasis
    validation: MetricValidation
    query_policy: QueryPolicy
    age_group: str | None = None
    notes: tuple[str, ...] = ()


METRIC_SPECS: Mapping[str, MetricSpec] = {
    "inflation_cpi": MetricSpec(
        metric_id="inflation_cpi",
        display_name="UK CPI inflation rate",
        definition=(
            "Percentage change in the Consumer Prices Index over the 12 months "
            "ending in the stated month."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="CPI ANNUAL RATE 00: ALL ITEMS 2015=100",
            dataset_code="MM23",
            series_code="D7G7",
            url=(
                "https://www.ons.gov.uk/economy/inflationandpriceindices/"
                "timeseries/d7g7/mm23"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly",
        period_type="month",
        seasonal_adjustment="not_seasonally_adjusted",
        change_basis="year_on_year",
        validation=MetricValidation(-20, 50, 31, 62),
        query_policy=QueryPolicy(
            aliases=("inflation", "inflation rate", "cpi", "consumer price inflation"),
            unsupported=(
                "cpi index",
                "retail price inflation",
                "producer price inflation",
            ),
        ),
        notes=("This is the default measure for an unqualified inflation query.",),
    ),
    "inflation_cpih": MetricSpec(
        metric_id="inflation_cpih",
        display_name="UK CPIH inflation rate",
        definition=(
            "Percentage change in the Consumer Prices Index including owner "
            "occupiers' housing costs over the 12 months ending in the stated month."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="CPIH ANNUAL RATE 00: ALL ITEMS 2015=100",
            dataset_code="MM23",
            series_code="L55O",
            url=(
                "https://www.ons.gov.uk/economy/inflationandpriceindices/"
                "timeseries/l55o/mm23"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly",
        period_type="month",
        seasonal_adjustment="not_seasonally_adjusted",
        change_basis="year_on_year",
        validation=MetricValidation(-20, 50, 31, 62),
        query_policy=QueryPolicy(aliases=("cpih", "cpih inflation", "cpih rate")),
    ),
    "unemployment_rate": MetricSpec(
        metric_id="unemployment_rate",
        display_name="UK unemployment rate",
        definition=(
            "Percentage of economically active people aged 16 and over who are "
            "unemployed, measured over a rolling three-month period."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="Unemployment rate (aged 16 and over, seasonally adjusted): %",
            dataset_code="LMS",
            series_code="MGSX",
            url=(
                "https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/"
                "unemployment/timeseries/mgsx/lms"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly_release",
        period_type="rolling_three_month",
        seasonal_adjustment="seasonally_adjusted",
        change_basis="level",
        validation=MetricValidation(0, 100, 31, 62),
        query_policy=QueryPolicy(
            aliases=("unemployment", "unemployment rate", "jobless rate")
        ),
        age_group="16 and over",
    ),
    "employment_rate": MetricSpec(
        metric_id="employment_rate",
        display_name="UK employment rate",
        definition=(
            "Percentage of people aged 16 to 64 who are in employment, measured "
            "over a rolling three-month period."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="Employment rate (aged 16 to 64, seasonally adjusted): %",
            dataset_code="LMS",
            series_code="LF24",
            url=(
                "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/"
                "employmentandemployeetypes/timeseries/lf24/lms"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly_release",
        period_type="rolling_three_month",
        seasonal_adjustment="seasonally_adjusted",
        change_basis="level",
        validation=MetricValidation(0, 100, 31, 62),
        query_policy=QueryPolicy(aliases=("employment", "employment rate")),
        age_group="16 to 64",
    ),
    "gdp_monthly_growth": MetricSpec(
        metric_id="gdp_monthly_growth",
        display_name="UK monthly real GDP growth",
        definition=(
            "Percentage change in seasonally adjusted real UK output from the "
            "previous month."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="Gross Value Added - Monthly (period on period growth): CVM SA",
            dataset_code="MGDP",
            series_code="ECYX",
            url=(
                "https://www.ons.gov.uk/economy/grossdomesticproductgdp/"
                "timeseries/ecyx/mgdp"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly",
        period_type="month",
        seasonal_adjustment="seasonally_adjusted",
        change_basis="month_on_month",
        validation=MetricValidation(-30, 30, 31, 70),
        query_policy=QueryPolicy(
            aliases=("monthly gdp growth", "gdp growth", "monthly economic growth"),
            ambiguous=("gdp", "latest gdp", "uk gdp"),
            unsupported=("gdp per capita", "nominal gdp", "annual gdp"),
        ),
        notes=("An unqualified request for GDP should be treated as ambiguous.",),
    ),
    "population_estimate": MetricSpec(
        metric_id="population_estimate",
        display_name="UK mid-year population estimate",
        definition=(
            "Estimated number of people resident in the United Kingdom at the "
            "middle of the stated year, covering all ages and sexes."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="United Kingdom population mid-year estimate",
            dataset_code="POP",
            series_code="UKPOP",
            url=(
                "https://www.ons.gov.uk/peoplepopulationandcommunity/"
                "populationandmigration/populationestimates/timeseries/ukpop/pop"
            ),
        ),
        unit="persons",
        geography="United Kingdom",
        frequency="annual",
        period_type="year",
        seasonal_adjustment="not_applicable",
        change_basis="level",
        validation=MetricValidation(1_000_000, 100_000_000, 366, 730),
        query_policy=QueryPolicy(
            aliases=("uk population", "population estimate", "population")
        ),
        age_group="all ages",
        notes=("The latest observation may be provisional.",),
    ),
    "earnings_growth": MetricSpec(
        metric_id="earnings_growth",
        display_name="UK average weekly earnings growth",
        definition=(
            "Year-on-year percentage growth in whole-economy total pay excluding "
            "arrears, measured as a seasonally adjusted three-month average."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title=(
                "AWE: Whole Economy Year on Year Three Month Average Growth (%): "
                "Seasonally Adjusted Total Pay Excluding Arrears"
            ),
            dataset_code="LMS",
            series_code="KAC3",
            url=(
                "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/"
                "earningsandworkinghours/timeseries/kac3/lms"
            ),
        ),
        unit="percent",
        geography="United Kingdom",
        frequency="monthly_release",
        period_type="rolling_three_month",
        seasonal_adjustment="seasonally_adjusted",
        change_basis="year_on_year",
        validation=MetricValidation(-30, 30, 31, 62),
        query_policy=QueryPolicy(
            aliases=("wage growth", "earnings growth", "average weekly earnings growth"),
            ambiguous=("earnings", "wages", "average weekly earnings"),
            unsupported=("average salary", "median salary", "median weekly pay"),
        ),
    ),
    "average_house_price": MetricSpec(
        metric_id="average_house_price",
        display_name="Average UK house price",
        definition=(
            "Average price of residential property transactions in the United "
            "Kingdom for the stated month."
        ),
        source=MetricSource(
            kind="ons_workbook",
            title="UK House Price Index: monthly price statistics",
            url=(
                "https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/"
                "ukhousepriceindexmonthlypricestatistics"
            ),
        ),
        unit="GBP",
        geography="United Kingdom",
        frequency="monthly",
        period_type="month",
        seasonal_adjustment="not_seasonally_adjusted",
        change_basis="level",
        validation=MetricValidation(0, 10_000_000, 31, 93),
        query_policy=QueryPolicy(
            aliases=("average uk house price", "uk house price", "house prices"),
            unsupported=("local house prices", "city house prices", "house price index"),
        ),
        notes=(
            "The source is a versioned workbook rather than an ONS time-series API series.",
            "Recent observations are provisional and can be revised.",
        ),
    ),
    "job_vacancies": MetricSpec(
        metric_id="job_vacancies",
        display_name="UK job vacancies",
        definition=(
            "Estimated number of job vacancies in the United Kingdom, expressed "
            "in thousands as a seasonally adjusted rolling three-month average."
        ),
        source=MetricSource(
            kind="ons_time_series",
            title="UK Vacancies (thousands) - Total",
            dataset_code="LMS",
            series_code="AP2Y",
            url=(
                "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/"
                "employmentandemployeetypes/timeseries/ap2y/lms"
            ),
        ),
        unit="thousands",
        geography="United Kingdom",
        frequency="monthly_release",
        period_type="rolling_three_month",
        seasonal_adjustment="seasonally_adjusted",
        change_basis="level",
        validation=MetricValidation(0, 10_000, 31, 62),
        query_policy=QueryPolicy(
            aliases=("job vacancies", "vacancies", "vacancy figures"),
            unsupported=("online job adverts", "vacancy rate"),
        ),
        notes=("This is the official Vacancy Survey measure, not an online-advert proxy.",),
    ),
}


def get_metric_spec(metric_id: str) -> MetricSpec | None:
    return METRIC_SPECS.get(metric_id)
