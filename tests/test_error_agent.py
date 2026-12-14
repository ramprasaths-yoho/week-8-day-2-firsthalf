from src.error_agent import SalesAgent, get_sales, safe_parse_arguments

def test_invalid_month_is_observation_then_corrected():
    result = SalesAgent().run(['{"month":"Marchh"}', '{"month":"March"}'])
    assert result.status == "success"
    assert result.result == 482000
    assert any("Marchh" in item for item in result.observations)

def test_invalid_json_is_safe_and_recoverable():
    result = SalesAgent().run(['{"month": March}', '{"month":"March"}'])
    assert result.status == "success"
    assert any("Invalid JSON" in item for item in result.observations)

def test_retry_limit_is_two():
    result = SalesAgent(max_retries_per_tool=2).run([
        '{"month":"Marchh"}', '{"month":"Januarry"}',
        '{"month":"Febuary"}', '{"month":"March"}'
    ])
    assert result.status == "retry_limit"
    assert result.retries == 2
    assert result.result is None

def test_valid_month_without_retry():
    result = SalesAgent().run(['{"month":"April"}'])
    assert result.status == "success"
    assert result.result == 461000
    assert result.retries == 0

def test_non_object_json_rejected():
    try:
        safe_parse_arguments('["March"]')
    except ValueError as exc:
        assert "JSON object" in str(exc)
    else:
        assert False, "Expected ValueError"

def test_sales_rejects_invalid_month():
    try:
        get_sales("Marchh")
    except ValueError as exc:
        assert "not a valid month" in str(exc)
    else:
        assert False, "Expected ValueError"
