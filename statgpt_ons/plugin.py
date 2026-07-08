from dataclasses import dataclass, field
from typing import Any

from .data_fetcher import ONSDataFetcher
from .formatter import format_response
from .query_handler import parse_query


@dataclass
class ToolArtifact:
    state: dict[str, Any] = field(default_factory=dict)


class ONSDataTool:
    name = "ons_data_query"
    description = (
        "Query UK Office for National Statistics (ONS) data using natural language. "
        "Supports queries about inflation (CPI/CPIH), unemployment, employment, GDP, "
        "population, earnings, house prices, and job vacancies."
    )

    def __init__(self, fetcher: ONSDataFetcher | None = None):
        self._fetcher = fetcher or ONSDataFetcher()

    def query(self, nl_query: str) -> str:
        intent = parse_query(nl_query)
        if intent is None:
            return (
                "I couldn't understand that query. Try asking about:\n"
                "- **Inflation/CPI**: \"What's the current inflation rate?\"\n"
                "- **Unemployment**: \"Show me UK unemployment trends\"\n"
                "- **GDP**: \"What's the latest GDP growth?\"\n"
                "- **Population**: \"UK population figures\"\n"
                "- **Earnings**: \"Average weekly earnings\"\n"
                "- **House prices**: \"UK house price index\"\n"
                "- **Employment**: \"Employment rate\"\n"
                "- **Job vacancies**: \"Online job adverts\""
            )

        response = self._fetcher.fetch(intent)
        return format_response(response)

    async def _arun(self, inputs: dict, query: str) -> tuple[str, ToolArtifact]:
        result = self.query(query)
        return result, ToolArtifact(state={"type": "ONS_DATA", "query": query})
