from typing import Any


def evaluate_case_output(test_case: dict[str, Any], output: dict[str, Any]) -> dict[str, Any]:
    final_output = output.get("final_output", {})
    if not isinstance(final_output, dict):
        return {"task_success": False, "json_valid": False}

    expected = test_case.get("expected_properties", [])
    has_expected = all(property_name in final_output for property_name in expected)
    result = {
        "task_success": has_expected,
        "json_valid": True,
        "source_dependent_claims": _claim_count(final_output),
        "citations": _citation_count(final_output),
        "grounded_claims": _grounded_count(final_output),
    }
    if test_case.get("task") == "check_dor":
        result["dor_prediction"] = final_output.get("status")
        result["dor_expected"] = test_case.get("labels", {}).get("dor_status")
        result["dor_correct"] = result["dor_prediction"] == result["dor_expected"]
    return result


def invest_compliance(stories: list[dict[str, Any]]) -> float | None:
    if not stories:
        return None
    checks = []
    for story in stories:
        invest = story.get("invest_check", {})
        checks.extend(bool(invest.get(key)) for key in ["independent", "negotiable", "valuable", "estimable", "small", "testable"])
    return round(sum(1 for check in checks if check) / len(checks), 4) if checks else None


def _claim_count(final_output: dict[str, Any]) -> int:
    return len(final_output.get("grounding", {}).get("claims", []))


def _citation_count(final_output: dict[str, Any]) -> int:
    return sum(1 for claim in final_output.get("grounding", {}).get("claims", []) if claim.get("source"))


def _grounded_count(final_output: dict[str, Any]) -> int:
    return sum(1 for claim in final_output.get("grounding", {}).get("claims", []) if not claim.get("unsupported_by_context"))
