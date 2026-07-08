import sys
sys.path.insert(0, "/home/hadow/opencode_project")

from statgpt_ons.query_handler import parse_query


def test_inflation_queries():
    queries = [
        "What's the current CPI?",
        "inflation rate",
        "Show me CPIH data",
        "what is the current inflation",
        "latest cpi figures",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "inflation", f"Expected inflation, got {result.intent} for: {q}"
        assert result.dataset_id == "cpih01", f"Expected cpih01, got {result.dataset_id}"
    print("✓ inflation queries pass")


def test_unemployment_queries():
    queries = [
        "Show me UK unemployment trends",
        "unemployment rate",
        "unemployed figures",
        "jobless rate",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "unemployment", f"Expected unemployment, got {result.intent}"
    print("✓ unemployment queries pass")


def test_gdp_queries():
    queries = [
        "What's the latest GDP growth?",
        "gdp figures",
        "gross domestic product",
        "economic growth",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "gdp", f"Expected gdp, got {result.intent}"
    print("✓ gdp queries pass")


def test_population_queries():
    queries = [
        "UK population estimate",
        "population figures",
        "how many people live in the UK",
        "uk population",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "population", f"Expected population, got {result.intent}"
    print("✓ population queries pass")


def test_earnings_queries():
    queries = [
        "Average weekly earnings",
        "earnings in UK",
        "what is the median wage",
        "salary data",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "earnings", f"Expected earnings, got {result.intent}"
    print("✓ earnings queries pass")


def test_house_price_queries():
    queries = [
        "UK house price index",
        "house prices",
        "housing market trends",
        "hpi",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "house_prices", f"Expected house_prices, got {result.intent}"
    print("✓ house price queries pass")


def test_employment_queries():
    queries = [
        "employment rate",
        "employment figures",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "employment", f"Expected employment, got {result.intent}"
    print("✓ employment queries pass")


def test_job_vacancy_queries():
    queries = [
        "job vacancies",
        "online job adverts",
        "hiring trends",
    ]
    for q in queries:
        result = parse_query(q)
        assert result is not None, f"Failed to parse: {q}"
        assert result.intent == "job_vacancies", f"Expected job_vacancies, got {result.intent}"
    print("✓ job vacancy queries pass")


def test_unknown_query():
    result = parse_query("What is the weather in London?")
    assert result is None
    print("✓ unknown query returns None")


if __name__ == "__main__":
    test_inflation_queries()
    test_unemployment_queries()
    test_gdp_queries()
    test_population_queries()
    test_earnings_queries()
    test_house_price_queries()
    test_employment_queries()
    test_job_vacancy_queries()
    test_unknown_query()
    print("\n✓ All query handler tests passed!")
