from typing import Any


def print_report(results: list[dict[str, Any]]) -> None:
    passed = sum(1 for result in results if result.get("task_success"))
    total = len(results)
    print(f"Evaluation cases: {total}")
    print(f"Task success: {passed}/{total}")
