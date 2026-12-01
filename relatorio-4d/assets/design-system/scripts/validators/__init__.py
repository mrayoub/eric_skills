"""Validadores semânticos por deliverable_type: validate(content) -> list[str]."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def validate_structured(content: dict[str, Any]) -> list[str]:
    """Contratos opcionais também valem em entregas parciais."""
    errors: list[str] = []
    for filename, function in [("apurar_votos.py", "validate_content"),
                               ("check_experiment_bundle.py", "validate_plan_refs")]:
        path = HERE.parent / filename
        if path.is_file():
            spec = importlib.util.spec_from_file_location(f"structured_{path.stem}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            errors.extend(getattr(module, function)(content))
    return errors


def run(content: dict[str, Any]) -> list[str]:
    errors: list[str] = validate_structured(content)
    common_path = HERE / "_common.py"
    if common_path.is_file():
        spec = importlib.util.spec_from_file_location("validators__common", common_path)
        common = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(common)
        errors.extend(common.validate(content))
    kind = content.get("deliverable_type", "")
    path = HERE / ("_official.py" if "_official_" in kind else f"{kind}.py")
    if path.is_file():
        spec = importlib.util.spec_from_file_location(f"validators_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        errors.extend(module.validate(content))
    return errors
