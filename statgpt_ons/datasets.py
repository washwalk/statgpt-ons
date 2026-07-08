ONS_DATASET_REGISTRY: list[dict] = [
    {
        "id": "cpih01",
        "title": "Consumer Prices Index including owner occupiers' housing costs (CPIH)",
        "description": "CPIH is the most comprehensive measure of inflation. It extends CPI to include owner occupiers' housing costs and Council Tax.",
        "intent": "inflation",
        "display_name": "CPIH Inflation",
        "unit": "Index (2015=100)",
        "default_filters": {
            "aggregate": "CP00",
            "geography": "K02000001",
            "time": "*",
        },
        "time_column": "Time",
        "keywords": ["cpi", "inflation", "consumer price", "price index", "cpih"],
    },
    {
        "id": "labour-market",
        "title": "UK Labour Market",
        "description": "Labour market statistics including employment, unemployment, and economic activity.",
        "intent": "unemployment",
        "display_name": "Unemployment Rate",
        "unit": "rate (%)",
        "default_filters": {
            "agegroups": "16+",
            "economicactivity": "unemployed",
            "geography": "K02000001",
            "seasonaladjustment": "seasonal-adjustment",
            "sex": "all-adults",
            "time": "*",
            "unitofmeasure": "rates",
        },
        "time_column": "Time",
        "keywords": ["unemployment", "jobless", "unemployed", "claimant"],
    },
    {
        "id": "labour-market",
        "title": "UK Labour Market",
        "description": "Labour market statistics showing the employment rate.",
        "intent": "employment",
        "display_name": "Employment Rate",
        "unit": "rate (%)",
        "default_filters": {
            "agegroups": "16-64",
            "economicactivity": "in-employment",
            "geography": "K02000001",
            "seasonaladjustment": "seasonal-adjustment",
            "sex": "all-adults",
            "time": "*",
            "unitofmeasure": "rates",
        },
        "time_column": "Time",
        "keywords": ["employment", "employed", "job", "work"],
    },
    {
        "id": "gdp-to-four-decimal-places",
        "title": "GDP monthly estimate",
        "description": "Monthly gross domestic product estimate incorporating the Index of Services and Index of Production.",
        "intent": "gdp",
        "display_name": "GDP",
        "unit": "Index (2019=100)",
        "default_filters": {
            "geography": "K02000001",
            "time": "*",
            "unofficialstandardindustrialclassification": "A--T",
        },
        "time_column": "Time",
        "keywords": ["gdp", "gross domestic", "economy", "economic growth"],
    },
    {
        "id": "mid-year-pop-est",
        "title": "Population Estimates for UK",
        "description": "Mid-year population estimates for the UK, England and Wales, Scotland and Northern Ireland.",
        "intent": "population",
        "display_name": "UK Population",
        "unit": "persons",
        "default_filters": {
            "age": "total",
            "geography": "K02000001",
            "sex": "all",
            "time": "*",
        },
        "time_column": "Time",
        "keywords": ["population", "people", "uk population", "demographics"],
    },
    {
        "id": "ashe-tables-25",
        "title": "Earnings and hours worked: ASHE Table 25",
        "description": "Annual earnings and hours worked by UK region and public/private sector.",
        "intent": "earnings",
        "display_name": "Median Weekly Earnings",
        "unit": "GBP (£)",
        "default_filters": {
            "averagesandpercentiles": "median",
            "geography": "K02000001",
            "hoursandearnings": "hourly-pay-excluding-overtime",
            "sector": "all",
            "sex": "all",
            "time": "*",
            "workingpattern": "all",
        },
        "time_column": "Time",
        "keywords": ["earnings", "salary", "wage", "pay", "income", "weekly earnings", "median pay"],
    },
    {
        "id": "house-prices-local-authority",
        "title": "House price statistics for small areas",
        "description": "House price statistics for small areas in England and Wales, by property type.",
        "intent": "house_prices",
        "display_name": "House Prices",
        "unit": "GBP (£)",
        "default_filters": {
            "buildstatus": "all",
            "geography": "E06000001",
            "housesalesandprices": "mean",
            "month": "dec",
            "propertytype": "all",
            "time": "*",
        },
        "time_column": "Time",
        "keywords": ["house price", "housing", "property", "home price", "hpi"],
    },
    {
        "id": "online-job-advert-estimates",
        "title": "Online Job Advert Estimates",
        "description": "Faster Indicators of UK economic activity: Online job advert estimates.",
        "intent": "job_vacancies",
        "display_name": "Online Job Adverts",
        "unit": "index (2021=100)",
        "default_filters": {
            "adzunajobscategory": "all-industries",
            "geography": "K02000001",
            "time": "*",
            "week": "week-1",
        },
        "time_column": "Time",
        "keywords": ["jobs", "vacancies", "hiring", "job adverts"],
    },
]


def lookup_by_intent(intent: str) -> list[dict]:
    return [d for d in ONS_DATASET_REGISTRY if d["intent"] == intent]


def lookup_by_keyword(query: str) -> list[dict]:
    query_lower = query.lower()
    matches = []
    for ds in ONS_DATASET_REGISTRY:
        for kw in ds["keywords"]:
            if kw in query_lower:
                matches.append(ds)
                break
    return matches


def get_dataset_info(dataset_id: str) -> dict | None:
    for ds in ONS_DATASET_REGISTRY:
        if ds["id"] == dataset_id:
            return ds
    return None
