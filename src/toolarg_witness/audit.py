"""Compare pure argument transformations against Python signature binding."""

import copy
import inspect
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import get_args


def _types(value):
    if isinstance(value, dict):
        return {k: _types(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [type(value).__name__, [_types(v) for v in value]]
    return type(value).__name__


@dataclass
class Binding:
    accepted: bool
    values: dict
    provided: list[str]
    reason: str | None = None

    def key(self, distinguish_provided=True):
        return json.dumps(
            {
                "accepted": self.accepted,
                "values": self.values,
                "types": _types(self.values),
                "provided": self.provided if distinguish_provided else None,
            },
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )


def _bind(signature, arguments):
    if not isinstance(arguments, dict):
        return Binding(False, {}, [], "The conversion must return an argument mapping")
    try:
        bound = signature.bind(**arguments)
    except TypeError as exc:
        return Binding(False, {}, sorted(arguments), str(exc))
    provided = sorted(bound.arguments)
    bound.apply_defaults()
    values = dict(bound.arguments)
    json.dumps(values, allow_nan=False)
    return Binding(True, values, provided)


def _reference(function):
    module = getattr(function, "__module__", None)
    name = getattr(function, "__qualname__", None)
    return (
        f"{module}:{name}" if module and name and "<" not in name and module != "__main__" else None
    )


@dataclass
class AuditReport:
    cases: list[dict]
    findings: list[dict]
    collisions: list[dict]
    distinguish_provided: bool
    function_reference: str | None = field(repr=False)
    adapter_references: list[tuple[str, str | None]] = field(repr=False)
    custom_equivalence: bool = False
    equivalence_reference: str | None = field(default=None, repr=False)

    @property
    def passed(self) -> bool:
        return not self.findings and not self.collisions

    def to_dict(self) -> dict:
        return {
            "passed": self.passed,
            "cases": self.cases,
            "findings": self.findings,
            "collisions": self.collisions,
            "distinguish_provided": self.distinguish_provided,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False, allow_nan=False)

    def export(self, directory, *, function_ref=None, adapter_ref=None, equivalent_ref=None):
        function_ref = function_ref or self.function_reference
        adapters = self.adapter_references
        if adapter_ref:
            if len(adapters) != 1:
                raise ValueError("A single adapter_ref requires a single composed adapter")
            adapters = [(adapters[0][0], adapter_ref)]
        if not function_ref or any(reference is None for _, reference in adapters):
            raise ValueError("Export needs importable module:callable references")
        equivalent_ref = equivalent_ref or self.equivalence_reference
        if self.custom_equivalence and not equivalent_ref:
            raise ValueError("Custom equivalence needs an importable equivalent_ref for replay")
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        data = {
            "function": function_ref,
            "adapters": adapters,
            "cases": self.cases,
            "distinguish_provided": self.distinguish_provided,
            "equivalent": equivalent_ref,
        }
        (directory / "reproduction.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        )
        (directory / "report.json").write_text(self.to_json() + "\n")
        (directory / "test_regression.py").write_text("""import importlib
import json
from pathlib import Path
from toolarg_witness import audit_tool

def resolve(reference):
    module, name = reference.split(":", 1)
    value = importlib.import_module(module)
    for part in name.split("."):
        value = getattr(value, part)
    return value

def test_argument_contract():
    data = json.loads(Path(__file__).with_name("reproduction.json").read_text())
    adapters = [(name, resolve(reference)) for name, reference in data["adapters"]]
    report = audit_tool(function=resolve(data["function"]), adapter=adapters,
                        cases=data["cases"], distinguish_provided=data["distinguish_provided"],
                        equivalent=resolve(data["equivalent"]) if data.get("equivalent") else None)
    assert report.passed, report.to_dict()
""")


def _default_cases(signature):
    base = {}
    optional = []
    primitive = {
        str: "Python",
        "str": "Python",
        int: 1,
        "int": 1,
        float: 1.0,
        "float": 1.0,
        bool: True,
        "bool": True,
    }
    for name, parameter in signature.parameters.items():
        if parameter.kind in {
            parameter.VAR_POSITIONAL,
            parameter.VAR_KEYWORD,
            parameter.POSITIONAL_ONLY,
        }:
            raise ValueError("Supply explicit cases for variadic or positional-only signatures")
        if parameter.default is parameter.empty:
            if parameter.annotation not in primitive:
                raise ValueError("Supply explicit cases for unsupported required parameter types")
            base[name] = primitive[parameter.annotation]
        else:
            optional.append((name, parameter.default))
    cases = [base]
    for name, default in optional:
        annotation = signature.parameters[name].annotation
        allowed = set(get_args(annotation)) or {annotation}
        if isinstance(annotation, str):
            tokens = annotation.replace("typing.", "").replace(" ", "")
            if tokens.startswith("Optional[") and tokens.endswith("]"):
                tokens = tokens[9:-1] + "|None"
            allowed = {part for part in tokens.split("|")}
        values = []
        if type(None) in allowed or "None" in allowed or default is None:
            values.append(None)
        if int in allowed or "int" in allowed or type(default) is int:
            values.append(0)
        values.append(default)
        cases.extend([{**base, name: value} for value in values])
    return cases


def audit_tool(
    *, function, adapter, cases=None, distinguish_provided=True, equivalent=None
) -> AuditReport:
    """Inspect the function signature; invoke only the supplied pure adapters."""
    signature = inspect.signature(function)
    cases = copy.deepcopy(_default_cases(signature) if cases is None else list(cases))
    if not cases:
        raise ValueError("At least one case is required")
    stages = [("adapter", adapter)] if callable(adapter) else list(adapter)
    if not stages or any(not isinstance(name, str) or not callable(step) for name, step in stages):
        raise ValueError("Adapters must be a callable or named pure conversion stages")
    equal = equivalent or (
        lambda left, right: left.key(distinguish_provided) == right.key(distinguish_provided)
    )
    findings, expected_bindings, actual_bindings = [], [], []
    for index, case in enumerate(cases):
        expected = _bind(signature, case)
        if not expected.accepted:
            raise ValueError("An input case cannot bind to the reference signature")
        expected_bindings.append(expected)
        arguments = copy.deepcopy(case)
        observations = []
        for name, step in stages:
            try:
                arguments = step(arguments)
                actual = _bind(signature, arguments)
            except Exception as exc:  # noqa: BLE001 - report a trusted adapter's failure without dispatching the tool
                actual = Binding(False, {}, [], f"{type(exc).__name__}: {exc}")
            observations.append((name, actual))
            if not actual.accepted:
                break
        actual = observations[-1][1]
        actual_bindings.append(actual)
        if not equal(expected, actual):
            first = next(name for name, state in observations if not equal(expected, state))
            changed = [
                key
                for key in expected.values
                if expected.values.get(key) != actual.values.get(key)
                or _types(expected.values.get(key)) != _types(actual.values.get(key))
            ]
            if not actual.accepted:
                category = "requiredness_changed"
            elif any(key not in case for key in changed):
                category = "default_loss"
            elif any(case.get(key) is None for key in changed):
                category = "null_confusion"
            elif _types(expected.values) != _types(actual.values):
                category = "type_conversion"
            elif changed:
                category = "value_changed"
            elif expected.provided != actual.provided:
                category = "providedness_changed"
            else:
                category = "value_changed"
            findings.append(
                {
                    "case": index,
                    "input": case,
                    "stage": first,
                    "category": category,
                    "expected": {"values": expected.values, "provided": expected.provided},
                    "actual": {
                        "accepted": actual.accepted,
                        "values": actual.values,
                        "provided": actual.provided,
                        "reason": actual.reason,
                    },
                }
            )
    collisions = []
    seen = {}
    for index, actual in enumerate(actual_bindings):
        key = actual.key(distinguish_provided)
        if key in seen:
            other = seen[key]
            if not equal(expected_bindings[other], expected_bindings[index]):
                collisions.append(
                    {"left": cases[other], "right": cases[index], "common_output": actual.values}
                )
        else:
            seen[key] = index
    return AuditReport(
        cases,
        findings,
        collisions,
        distinguish_provided,
        _reference(function),
        [(name, _reference(step)) for name, step in stages],
        equivalent is not None,
        _reference(equivalent) if equivalent is not None else None,
    )
