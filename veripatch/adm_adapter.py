"""A-ADM (pointer/bookstore) Adapter — bridges ADM contract artifacts directly into VeriPatch."""

from pathlib import Path
from typing import List, Optional

from .models import PatchInput, TrajectoryStep


def load_adm_project_as_patch_input(
    app_dir: Path,
    patch_diff: str,
    task_id: Optional[str] = None,
    trajectory: Optional[List[TrajectoryStep]] = None,
) -> PatchInput:
    """
    Reads an A-ADM-edu project folder (e.g., pointer/bookstore/app) and builds a VeriPatch PatchInput
    combining docs/brief.md, requirements.yaml, and any Gherkin features/*.feature as the authoritative
    specification — strictly without requiring any gold patch.
    """
    app_dir = Path(app_dir)
    spec_parts: List[str] = []

    brief_path = app_dir / "docs" / "brief.md"
    if brief_path.is_file():
        spec_parts.append("=== BRIEF POLICY ===\n" + brief_path.read_text(encoding="utf-8")[:4000])

    req_path = app_dir / "requirements.yaml"
    if req_path.is_file():
        spec_parts.append("=== REQUIREMENTS.YAML ===\n" + req_path.read_text(encoding="utf-8")[:3000])

    features_dir = app_dir / "features"
    if features_dir.is_dir():
        for feat in sorted(features_dir.glob("*.feature")):
            spec_parts.append(f"=== FEATURE: {feat.name} ===\n" + feat.read_text(encoding="utf-8")[:2000])

    if not spec_parts:
        raise FileNotFoundError(f"No A-ADM specification files (docs/brief.md, requirements.yaml, features/) found in {app_dir}")

    return PatchInput(
        task_id=task_id or f"adm-{app_dir.name}",
        repo=str(app_dir.name),
        issue_description="\n\n".join(spec_parts),
        patch_diff=patch_diff,
        trajectory=trajectory or [],
        allowed_test_edits=False,
        metadata={"adm_app_dir": str(app_dir)},
    )
