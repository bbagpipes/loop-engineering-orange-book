import json
import sys
from pathlib import Path
from typing import Any


REQUIRED_TOP_LEVEL = {
    "version",
    "name",
    "objective",
    "budgets",
    "roles",
    "acceptance_criteria",
    "stop_conditions",
    "approval_gates",
    "state",
}
REQUIRED_BUDGETS = {"max_iterations", "max_minutes", "max_cost_usd"}
REQUIRED_ROLES = {"producer", "verifier"}
SENSITIVE_ACTIONS = {
    "delete",
    "deploy",
    "message",
    "permission_change",
    "publish",
    "purchase",
}


def validate_spec(spec: dict[str, Any]) -> list[str]:
    errors = _missing_fields(spec, REQUIRED_TOP_LEVEL, "spec")
    errors.extend(_validate_budgets(spec.get("budgets")))
    errors.extend(_validate_roles(spec.get("roles")))
    errors.extend(_validate_string_list(spec, "acceptance_criteria"))
    errors.extend(_validate_string_list(spec, "stop_conditions"))
    errors.extend(_validate_approval_gates(spec.get("approval_gates")))
    errors.extend(_validate_state(spec.get("state")))
    return errors


def load_and_validate(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"Unable to read valid JSON: {error}"]
    if not isinstance(data, dict):
        return ["Specification must be a JSON object."]
    return validate_spec(data)


def _validate_budgets(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["budgets must be an object."]
    errors = _missing_fields(value, REQUIRED_BUDGETS, "budgets")
    for field in REQUIRED_BUDGETS:
        amount = value.get(field)
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount <= 0:
            errors.append(f"budgets.{field} must be a positive number.")
    return errors


def _validate_roles(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["roles must be an object."]
    errors = _missing_fields(value, REQUIRED_ROLES, "roles")
    for role_name in REQUIRED_ROLES:
        role = value.get(role_name)
        if not isinstance(role, dict):
            errors.append(f"roles.{role_name} must be an object.")
            continue
        instructions = role.get("instructions")
        tools = role.get("allowed_tools")
        if not isinstance(instructions, str) or not instructions.strip():
            errors.append(f"roles.{role_name}.instructions must be non-empty.")
        if not isinstance(tools, list) or not all(isinstance(tool, str) for tool in tools):
            errors.append(f"roles.{role_name}.allowed_tools must be a string list.")
    if value.get("producer") == value.get("verifier"):
        errors.append("producer and verifier must have independent role definitions.")
    return errors


def _validate_string_list(spec: dict[str, Any], field: str) -> list[str]:
    value = spec.get(field)
    if not isinstance(value, list) or not value:
        return [f"{field} must be a non-empty list."]
    if not all(isinstance(item, str) and item.strip() for item in value):
        return [f"{field} entries must be non-empty strings."]
    return []


def _validate_approval_gates(value: Any) -> list[str]:
    if not isinstance(value, list) or not value:
        return ["approval_gates must be a non-empty list."]
    errors = []
    gated_actions = set()
    for index, gate in enumerate(value):
        if not isinstance(gate, dict):
            errors.append(f"approval_gates[{index}] must be an object.")
            continue
        action = gate.get("before")
        if not isinstance(action, str) or not action.strip():
            errors.append(f"approval_gates[{index}].before must be non-empty.")
        elif gate.get("required") is True:
            gated_actions.add(action.split("_")[0])
        if gate.get("required") is not True:
            errors.append(f"approval_gates[{index}].required must be true.")
    if not gated_actions & SENSITIVE_ACTIONS:
        errors.append("At least one sensitive external action must require approval.")
    return errors


def _validate_state(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["state must be an object."]
    errors = _missing_fields(value, {"store", "redact_secrets"}, "state")
    if value.get("redact_secrets") is not True:
        errors.append("state.redact_secrets must be true.")
    return errors


def _missing_fields(value: dict[str, Any], required: set[str], label: str) -> list[str]:
    return [f"{label}.{field} is required." for field in sorted(required - value.keys())]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python implementation/validate.py <loop-spec.json>")
        return 2
    errors = load_and_validate(Path(argv[1]))
    if errors:
        print("Invalid loop specification:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Loop specification is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

