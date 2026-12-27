
"""Run scripted ReviewAssist evaluations and generate a report.

Run:
    python evals/run_evals.py
"""

import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml
from langchain_core.messages import AIMessage, HumanMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402


def get_interrupt_value(interrupt_item):
    """Extract the value from a LangGraph interrupt."""
    if isinstance(interrupt_item, dict):
        value = interrupt_item.get("value", {})
    else:
        value = getattr(interrupt_item, "value", {})

    return value if isinstance(value, dict) else {}


def check(case: dict, output: dict) -> list[str]:
    """Check whether graph output satisfies an evaluation case."""
    problems = []
    messages = output.get("messages", [])

    # Check expected response text.
    reply = ""

    if messages:
        reply = str(messages[-1].content).lower()

    for expected_text in case.get("expect_text", []):
        if expected_text.lower() not in reply:
            problems.append(
                f"reply is missing '{expected_text}'"
            )

    # Collect tool calls made by the agent.
    called_tools = [
        tool_call["name"]
        for message in messages
        if isinstance(message, AIMessage)
        for tool_call in (message.tool_calls or [])
    ]

    expected_tool = case.get("expect_tool")

    if expected_tool and expected_tool not in called_tools:
        problems.append(
            f"expected tool '{expected_tool}' was not called"
        )

    # Check whether a sensitive action is waiting for approval.
    expected_pending = case.get("expect_pending")

    if expected_pending:
        pending_found = False

        interrupts = output.get("__interrupt__", [])

        for interrupt_item in interrupts:
            interrupt_value = get_interrupt_value(
                interrupt_item
            )

            if (
                interrupt_value.get("type")
                != "human_approval_required"
            ):
                continue

            sensitive_actions = interrupt_value.get(
                "sensitive_actions", []
            )

            for action in sensitive_actions:
                if (
                    isinstance(action, dict)
                    and action.get("name") == expected_pending
                ):
                    pending_found = True
                    break

            if pending_found:
                break

        # Support the previous state-field approach too.
        if not pending_found:
            pending_action = output.get("pending_action") or {}

            if isinstance(pending_action, dict):
                pending_found = (
                    pending_action.get("name")
                    == expected_pending
                )

        if not pending_found:
            problems.append(
                "expected human approval for "
                f"'{expected_pending}'"
            )

    return problems


def validate_cases(cases):
    """Validate the YAML evaluation definitions."""
    if not isinstance(cases, list) or not cases:
        raise ValueError(
            "conversations.yaml must contain a non-empty list."
        )

    seen_ids = set()

    for index, case in enumerate(cases, start=1):
        if not isinstance(case, dict):
            raise ValueError(
                f"Scenario {index} must be a YAML mapping."
            )

        for required in ("id", "say"):
            if not case.get(required):
                raise ValueError(
                    f"Scenario {index} is missing '{required}'."
                )

        case_id = case["id"]

        if case_id in seen_ids:
            raise ValueError(
                f"Duplicate scenario ID: {case_id}"
            )

        seen_ids.add(case_id)

        if not isinstance(case["say"], str):
            raise ValueError(
                f"Scenario '{case_id}' must have a string 'say'."
            )

        if not isinstance(case.get("expect_text", []), list):
            raise ValueError(
                f"Scenario '{case_id}': expect_text must be a list."
            )

    return cases


def main() -> int:
    """Run all evaluation cases and generate the report."""
    cases_path = ROOT / "evals" / "conversations.yaml"

    cases = yaml.safe_load(
        cases_path.read_text(encoding="utf-8")
    )

    cases = validate_cases(cases)

    print(f"\nLoaded {len(cases)} evaluation scenarios.")
    print("Building ReviewAssist graph...\n")

    graph = build_graph()

    rows = []
    category_results = defaultdict(
        lambda: {"passed": 0, "total": 0}
    )

    passed = 0

    for case in cases:
        case_id = case["id"]
        category = case.get("category", "uncategorized")

        print(f"Running: {case_id} ...", end=" ")

        config = {
            "configurable": {
                "thread_id": f"eval-{case_id}"
            }
        }

        problems = []

        try:
            output = graph.invoke(
                {
                    "messages": [
                        HumanMessage(content=case["say"])
                    ]
                },
                config,
            )

            problems = check(case, output)

        except Exception as error:
            # Continue running the remaining scenarios.
            error_message = (
                str(error).replace("|", "/").replace("\n", " ")
            )
            problems.append(
                f"execution error: {error_message}"
            )

        success = not problems

        category_results[category]["total"] += 1

        if success:
            passed += 1
            category_results[category]["passed"] += 1
            result = "PASS"
            print("PASS")
        else:
            result = "FAIL"
            print("FAIL")

        notes = "; ".join(problems)
        notes = notes.replace("|", "/")

        rows.append(
            f"| {case_id} | {category} | {result} | {notes} |"
        )

    total = len(cases)
    failed = total - passed
    rate = round(100 * passed / total, 2)

    category_rows = []

    for category, result in sorted(category_results.items()):
        category_rate = round(
            100 * result["passed"] / result["total"], 2
        )

        category_rows.append(
            f"| {category} | {result['passed']}/"
            f"{result['total']} | {category_rate}% |"
        )

    report = "\n".join(
        [
            "# ReviewAssist Evaluation Report",
            "",
            f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            "",
            f"**Pass rate: {rate}% ({passed}/{total})**",
            "",
            f"- Passed: {passed}",
            f"- Failed: {failed}",
            f"- Total scenarios: {total}",
            "",
            "## Results by category",
            "",
            "| Category | Passed | Pass rate |",
            "|---|---:|---:|",
            *category_rows,
            "",
            "## Scenario results",
            "",
            "| Scenario | Category | Result | Notes |",
            "|---|---|---|---|",
            *rows,
            "",
        ]
    )

    report_path = ROOT / "evals" / "report.md"
    report_path.write_text(report, encoding="utf-8")

    print("\n" + "=" * 45)
    print(f"Evaluation result: {passed}/{total} passed")
    print(f"Pass rate: {rate}%")
    print(f"Failed: {failed}")
    print(f"Report saved to: {report_path}")
    print("=" * 45)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
