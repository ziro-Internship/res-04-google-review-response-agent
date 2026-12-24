
"""Run scripted conversations and write evals/report.md.

Supports native LangGraph interrupts for human approval.

Run:
    python evals/run_evals.py
"""

import sys
from pathlib import Path

import yaml
from langchain_core.messages import AIMessage, HumanMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402


def get_interrupt_value(interrupt_item):
    """Extract the value from a LangGraph interrupt object."""
    if isinstance(interrupt_item, dict):
        return interrupt_item.get("value", {})

    return getattr(interrupt_item, "value", {})


def check(case: dict, out: dict) -> list[str]:
    """Check whether the graph output satisfies the evaluation case."""
    problems = []

    messages = out.get("messages", [])

    # Check expected response text safely.
    reply = ""
    if messages:
        reply = str(messages[-1].content).lower()

    for word in case.get("expect_text", []):
        if word.lower() not in reply:
            problems.append(f"reply is missing '{word}'")

    # Check whether the expected tool was called.
    tools = [
        tool_call["name"]
        for message in messages
        if isinstance(message, AIMessage)
        for tool_call in message.tool_calls
    ]

    expected_tool = case.get("expect_tool")
    if expected_tool and expected_tool not in tools:
        problems.append(f"tool {expected_tool} was not called")

    # Check whether the expected sensitive action is waiting for approval.
    expected_pending = case.get("expect_pending")

    if expected_pending:
        pending_found = False

        # New approach: inspect native LangGraph interrupts.
        interrupts = out.get("__interrupt__", [])

        for interrupt_item in interrupts:
            interrupt_value = get_interrupt_value(interrupt_item)

            if not isinstance(interrupt_value, dict):
                continue

            # Confirm this is our human approval interrupt.
            if interrupt_value.get("type") != "human_approval_required":
                continue

            sensitive_actions = interrupt_value.get(
                "sensitive_actions", []
            )

            for action in sensitive_actions:
                if action.get("name") == expected_pending:
                    pending_found = True
                    break

            if pending_found:
                break

        # Backward compatibility with the previous state-field approach.
        if not pending_found:
            pending_action = out.get("pending_action") or {}

            if isinstance(pending_action, dict):
                pending_found = (
                    pending_action.get("name") == expected_pending
                )

        if not pending_found:
            problems.append(
                f"expected to wait for approval of {expected_pending}"
            )

    return problems


def main() -> int:
    """Run all evaluation cases and generate the report."""
    cases_path = ROOT / "evals" / "conversations.yaml"

    cases = yaml.safe_load(
        cases_path.read_text(encoding="utf-8")
    )

    graph = build_graph()

    rows = []
    passed = 0

    for case in cases:
        config = {
            "configurable": {
                "thread_id": f"eval-{case['id']}"
            }
        }

        output = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=case["say"])
                ]
            },
            config,
        )

        problems = check(case, output)

        success = not problems
        if success:
            passed += 1

        result = "PASS" if success else "FAIL"
        notes = "; ".join(problems)

        rows.append(
            f"| {case['id']} | {result} | {notes} |"
        )

    total = len(cases)
    rate = round(100 * passed / max(total, 1))

    report = "\n".join(
        [
            "# Eval report",
            "",
            f"Pass rate: **{rate}%** ({passed}/{total})",
            "",
            "| Case | Result | Notes |",
            "|---|---|---|",
            *rows,
            "",
        ]
    )

    report_path = ROOT / "evals" / "report.md"
    report_path.write_text(report, encoding="utf-8")

    print(report)

    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
