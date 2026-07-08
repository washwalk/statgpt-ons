import sys
sys.path.insert(0, "/home/hadow/opencode_project")

from statgpt_ons.formatter import format_response
from statgpt_ons.models import ONSObservation, ONSResponse, QueryIntent


def test_format_success():
    intent = QueryIntent(
        intent="inflation",
        dataset_id="cpih01",
        dataset_title="CPIH Index",
        display_name="CPIH Inflation",
        filters={"aggregate": "CP00", "geography": "K02000001", "time": "*"},
        unit="Index (2015=100)",
    )
    response = ONSResponse(
        query=intent,
        latest=ONSObservation(time_period="Jun-26", value=132.5, metadata={"Geography": "UK"}),
        trend=[
            ONSObservation(time_period="Jan-26", value=130.1),
            ONSObservation(time_period="Feb-26", value=130.8),
            ONSObservation(time_period="Mar-26", value=131.2),
            ONSObservation(time_period="Apr-26", value=131.9),
            ONSObservation(time_period="May-26", value=132.3),
            ONSObservation(time_period="Jun-26", value=132.5),
        ],
        dataset_info={"release_frequency": "Monthly"},
    )

    output = format_response(response)
    assert "CPIH Inflation" in output
    assert "132.5" in output
    assert "Jun-26" in output
    assert "ONS" in output
    assert "Trend" in output
    assert "Change" in output
    print("✓ success format works")


def test_format_error():
    intent = QueryIntent(
        intent="inflation",
        dataset_id="cpih01",
        dataset_title="CPIH Index",
        display_name="CPIH Inflation",
        filters={},
    )
    response = ONSResponse(query=intent, error="Dataset not found")
    output = format_response(response)
    assert "Error" in output
    assert "cpih01" in output
    print("✓ error format works")


def test_format_no_data():
    intent = QueryIntent(
        intent="gdp",
        dataset_id="gdp-to-four-decimal-places",
        dataset_title="GDP",
        display_name="GDP",
        filters={},
    )
    response = ONSResponse(query=intent)
    output = format_response(response)
    assert "No data" in output
    print("✓ no-data format works")


if __name__ == "__main__":
    test_format_success()
    test_format_error()
    test_format_no_data()
    print("\n✓ All formatter tests passed!")
