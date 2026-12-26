from fastapi.testclient import TestClient

from app.main import app

from unittest.mock import patch

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["pipeline_summary_available"] is True


def test_dashboard_endpoint():
    response = client.get("/api/v1/dashboard")

    assert response.status_code == 200

    data = response.json()

    assert "Reporting_Date" in data
    assert "Audit_Quality" in data
    assert "Supplier_KPIs" in data
    assert "CAP_KPIs" in data
    assert "Environmental_and_Safety_KPIs" in data
    assert "Emission_Factors" in data


def test_monthly_emissions_endpoint():
    response = client.get("/api/v1/analytics/emissions/monthly")

    assert response.status_code == 200

    data = response.json()

    assert data["unit"] == "tCO2e"
    assert data["period"] == "January-November"
    assert len(data["data"]) == 22

    years = {row["Year"] for row in data["data"]}
    assert years == {2025, 2026}

    monthly_2026 = [
        row["Total_Emissions_tCO2e"]
        for row in data["data"]
        if row["Year"] == 2026
    ]

    assert len(monthly_2026) == 11
    assert round(sum(monthly_2026), 2) == 9640.06


def test_site_emissions_endpoint():
    response = client.get("/api/v1/analytics/emissions/sites?year=2026")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["unit"] == "tCO2e"
    assert len(data["data"]) == 5

    total_emissions = sum(
        row["Total_Emissions_tCO2e"]
        for row in data["data"]
    )

    assert round(total_emissions, 2) == 9640.06


def test_site_emissions_rejects_unsupported_year():
    response = client.get("/api/v1/analytics/emissions/sites?year=2024")

    assert response.status_code == 422


def test_cap_summary_endpoint():
    response = client.get("/api/v1/analytics/caps/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_caps"] == 165
    assert data["closed_caps"] == 102
    assert data["open_caps"] == 63
    assert data["overdue_open_caps"] == 31
    assert data["open_not_overdue_caps"] == 32
    assert data["closed_on_time"] == 76
    assert data["closed_late"] == 26
    assert data["overall_closure_rate_pct"] == 61.82
    assert data["on_time_closure_rate_pct"] == 74.51


def test_cap_root_causes_endpoint():
    response = client.get("/api/v1/analytics/caps/root-causes")

    assert response.status_code == 200

    data = response.json()

    assert data["total_caps"] == 165
    assert sum(row["CAP_Count"] for row in data["data"]) == 165


def test_cap_severity_endpoint():
    response = client.get("/api/v1/analytics/caps/severity")

    assert response.status_code == 200

    data = response.json()

    assert data["total_caps"] == 165

    severity_totals = {
        row["Severity"]: row["CAP_Count"]
        for row in data["data"]
    }

    assert severity_totals["Major"] == 158
    assert severity_totals["ZT"] == 7


def test_monthly_safety_endpoint():
    response = client.get("/api/v1/analytics/safety/monthly?year=2026")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert len(data["data"]) == 11
    assert sum(row["LTI"] for row in data["data"]) == 18
    assert round(
        sum(row["Hours_Worked"] for row in data["data"])
    ) == 5741086


def test_site_safety_endpoint():
    response = client.get("/api/v1/analytics/safety/sites?year=2026")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert len(data["data"]) == 5
    assert sum(row["LTI"] for row in data["data"]) == 18

    total_lti = sum(row["LTI"] for row in data["data"])
    total_hours = sum(row["Hours_Worked"] for row in data["data"])
    overall_ltifr = total_lti * 1_000_000 / total_hours

    assert round(overall_ltifr, 3) == 3.135


# ---------------------------------------------------------
# SUPPLIER PERFORMANCE AND RISK API TESTS
# ---------------------------------------------------------

def test_supplier_summary_endpoint():
    response = client.get("/api/v1/analytics/suppliers/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 48
    assert data["audited_suppliers"] == 38
    assert data["unaudited_suppliers"] == 10
    assert data["coverage_pct"] == 79.17
    assert data["average_latest_audit_score"] == 75.69
    assert data["suppliers_with_latest_zt"] == 6
    assert data["high_risk_suppliers"] == 9
    assert data["high_risk_annual_spend_usd"] == 19946000


def test_supplier_risk_distribution_endpoint():
    response = client.get(
        "/api/v1/analytics/suppliers/risk-distribution"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 48

    distribution = {
        row["Risk_Status"]: row["Supplier_Count"]
        for row in data["data"]
    }

    assert distribution["High Risk"] == 9
    assert distribution["Not High Risk"] == 39


def test_high_risk_suppliers_endpoint():
    response = client.get(
        "/api/v1/analytics/suppliers/high-risk"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 9
    assert data["total_annual_spend_usd"] == 19946000

    suppliers = data["data"]

    assert len(suppliers) == 9
    assert all(
        supplier["Risk_Status"] == "High Risk"
        for supplier in suppliers
    )

    spends = [
        supplier["Annual_Spend_USD"]
        for supplier in suppliers
    ]

    assert spends == sorted(spends, reverse=True)


def test_suppliers_endpoint_returns_all_suppliers():
    response = client.get("/api/v1/analytics/suppliers")

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 48
    assert len(data["data"]) == 48


def test_suppliers_endpoint_filters_by_country():
    response = client.get(
        "/api/v1/analytics/suppliers?country=Kenya"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 5
    assert all(
        supplier["Country"] == "Kenya"
        for supplier in data["data"]
    )


def test_suppliers_endpoint_filters_by_risk_status():
    response = client.get(
        "/api/v1/analytics/suppliers?risk_status=High%20Risk"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_suppliers"] == 9
    assert all(
        supplier["Risk_Status"] == "High Risk"
        for supplier in data["data"]
    )


def test_suppliers_endpoint_combines_filters():
    response = client.get(
        "/api/v1/analytics/suppliers"
        "?country=Kenya&risk_status=High%20Risk"
    )

    assert response.status_code == 200

    data = response.json()

    assert all(
        supplier["Country"] == "Kenya"
        and supplier["Risk_Status"] == "High Risk"
        for supplier in data["data"]
    )


def test_suppliers_endpoint_rejects_invalid_risk_status():
    response = client.get(
        "/api/v1/analytics/suppliers?risk_status=Unknown"
    )

    assert response.status_code == 422


def test_data_quality_endpoint_returns_success():
    response = client.get("/api/v1/analytics/data-quality")
    assert response.status_code == 200
    assert response.json()["reporting_date"] == "2026-11-30"


def test_data_quality_endpoint_returns_audit_quality_metrics():
    response = client.get("/api/v1/analytics/data-quality")
    assert response.status_code == 200

    summary = response.json()["summary"]

    assert summary["Original_Audit_Rows"] == 112
    assert summary["Superseded_Rows_Removed"] == 8
    assert summary["After_Deduplication"] == 104
    assert summary["Unknown_Supplier_Rows"] == 4
    assert summary["Supplier_Valid_Audit_Rows"] == 100
    assert summary["Valid_Score_Rows"] == 98
    assert summary["Invalid_Score_Rows"] == 2


def test_data_quality_endpoint_returns_issue_counts():
    response = client.get("/api/v1/analytics/data-quality")
    assert response.status_code == 200

    issues = {
        item["Issue_Type"]: item["Rows_Affected"]
        for item in response.json()["issues"]
    }

    assert issues["Superseded audit revision"] == 8
    assert issues["Unknown supplier ID"] == 4
    assert issues["Invalid audit score"] == 2


def test_data_quality_endpoint_returns_affected_records():
    response = client.get("/api/v1/analytics/data-quality")
    assert response.status_code == 200

    affected = response.json()["affected_records"]

    assert len(affected["invalid_scores"]) == 2
    assert len(affected["unknown_suppliers"]) == 4


def test_data_quality_endpoint_returns_additional_checks():
    response = client.get("/api/v1/analytics/data-quality")
    assert response.status_code == 200

    checks = response.json()["additional_checks"]

    assert checks["total_suppliers"] == 48
    assert checks["audited_suppliers"] == 38
    assert checks["unaudited_suppliers"] == 10
    assert checks["supplier_coverage_pct"] == 79.17
    assert checks["total_caps"] == 165
    assert checks["caps_missing_root_cause"] == 9
def test_speech_endpoint_returns_wav_audio():
    fake_audio = b"RIFF" + b"\x00" * 40 + b"WAVE"

    with patch(
        "app.api.voices.synthesize_speech",
        return_value=fake_audio,
    ) as mock_speech:
        response = client.post(
            "/api/v1/voices/speech",
            json={
                "text": "Hello, welcome to Bata Sustainability Intelligence.",
                "voice_id": "female3",
            },
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("audio/wav")
    assert response.content == fake_audio

    mock_speech.assert_called_once_with(
        text="Hello, welcome to Bata Sustainability Intelligence.",
        voice_id="female3",
    )


def test_speech_endpoint_rejects_empty_text():
    response = client.post(
        "/api/v1/voices/speech",
        json={
            "text": "",
            "voice_id": "female3",
        },
    )

    assert response.status_code == 422


def test_speech_endpoint_rejects_text_over_2000_characters():
    response = client.post(
        "/api/v1/voices/speech",
        json={
            "text": "A" * 2001,
            "voice_id": "female3",
        },
    )

    assert response.status_code == 422


def test_speech_endpoint_handles_missing_api_configuration():
    from app.services.msingi_voices import MsingiConfigurationError

    with patch(
        "app.api.voices.synthesize_speech",
        side_effect=MsingiConfigurationError(
            "MsingiAI API key is not configured."
        ),
    ):
        response = client.post(
            "/api/v1/voices/speech",
            json={
                "text": "Test speech.",
                "voice_id": "female3",
            },
        )

    assert response.status_code == 503

# DYNAMIC AI ASSISTANT CHART API TESTS

def test_assistant_normal_question_returns_no_charts():
    with patch(
        "app.api.assistant.generate_assistant_response",
        return_value="There are 48 suppliers in the assessment.",
    ) as mock_answer, patch(
        "app.api.assistant.generate_chart_spec",
        return_value=None,
    ) as mock_chart:
        response = client.post(
            "/api/v1/assistant/chat",
            json={
                "message": "How many suppliers are in the assessment?",
                "history": [],
                "language": "English",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["response"] == (
        "There are 48 suppliers in the assessment."
    )
    assert data["charts"] == []
    assert data["language"] == "English"

    mock_answer.assert_called_once()
    mock_chart.assert_called_once()


def test_assistant_chart_request_returns_chart_specification():
    expected_chart = {
        "type": "doughnut",
        "title": "CAPs by status",
        "x_label": "CAP status",
        "y_label": "CAP count",
        "data": [
            {"label": "Closed", "value": 102},
            {"label": "Open", "value": 63},
        ],
    }

    with patch(
        "app.api.assistant.generate_assistant_response",
        return_value="Here is the distribution of CAPs by status.",
    ), patch(
        "app.api.assistant.generate_chart_spec",
        return_value=expected_chart,
    ) as mock_chart:
        response = client.post(
            "/api/v1/assistant/chat",
            json={
                "message": "Create a doughnut chart showing CAPs by status",
                "history": [],
                "language": "English",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert len(data["charts"]) == 1
    assert data["charts"][0] == expected_chart
    assert data["charts"][0]["data"][0]["value"] == 102
    assert data["charts"][0]["data"][1]["value"] == 63

    mock_chart.assert_called_once()


def test_assistant_chart_follow_up_receives_conversation_history():
    history = [
        {
            "role": "user",
            "content": "Plot monthly emissions",
        },
        {
            "role": "assistant",
            "content": "Monthly emissions show a trend.",
        },
    ]

    expected_chart = {
        "type": "line",
        "title": "Monthly emissions",
        "x_label": "Month",
        "y_label": "Emissions (tCO2e)",
        "data": [
            {"label": "2026-01", "value": 927.032},
        ],
    }

    with patch(
        "app.api.assistant.generate_assistant_response",
        return_value="Here is the monthly emissions trend.",
    ), patch(
        "app.api.assistant.generate_chart_spec",
        return_value=expected_chart,
    ) as mock_chart:
        response = client.post(
            "/api/v1/assistant/chat",
            json={
                "message": "Now show that as a line chart",
                "history": history,
                "language": "English",
            },
        )

    assert response.status_code == 200
    assert response.json()["charts"] == [expected_chart]

    mock_chart.assert_called_once_with(
        message="Now show that as a line chart",
        history=history,
    )
