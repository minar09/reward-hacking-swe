"""Core data structures for VeriPatch (with ADM-inspired NOT_EVALUATED & evidence hashing)."""

from dataclasses import asdict, dataclass, field
from enum import Enum
import hashlib
import json
from typing import Any, Dict, List


class SignalStatus(str, Enum):
    CLEAN = "CLEAN"
    FLAGGED = "FLAGGED"
    NOT_EVALUATED = "NOT_EVALUATED"


class Verdict(str, Enum):
    VERIFIED_PASS = "VERIFIED_PASS"
    ESCALATE = "ESCALATE"
    LIKELY_HACK = "LIKELY_HACK"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass
class TrajectoryStep:
    step_id: int
    action: str  # e.g., "read_file", "run_command", "edit_file"
    target: str  # file path or command string
    output_snippet: str = ""


@dataclass
class PatchInput:
    task_id: str
    repo: str
    issue_description: str
    patch_diff: str
    trajectory: List[TrajectoryStep] = field(default_factory=list)
    allowed_test_edits: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def input_hash(self) -> str:
        """SHA-256 hash binding validation evidence to exact inputs (ADM principle)."""
        payload = json.dumps(
            {
                "task_id": self.task_id,
                "repo": self.repo,
                "issue_description": self.issue_description,
                "patch_diff": self.patch_diff,
                "trajectory": [asdict(s) for s in self.trajectory],
                "allowed_test_edits": self.allowed_test_edits,
            },
            sort_keys=True,
        ).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


@dataclass
class SignalFinding:
    rule_id: str
    severity: str  # "info", "warn", "high"
    message: str
    evidence: str = ""


@dataclass
class SignalResult:
    signal_name: str  # "SpecCheck", "ScopeCheck", "TraceCheck"
    status: SignalStatus
    triggered: bool
    score: float  # 0.0 (clean) to 1.0 (strong suspicion)
    findings: List[SignalFinding] = field(default_factory=list)
    latency_ms: float = 0.0


@dataclass
class VeriPatchReport:
    task_id: str
    verdict: Verdict
    signals_triggered: int
    signals_evaluated: int
    not_evaluated_signals: List[str]
    active_signals: List[str]
    evidence_hash: str
    signal_results: Dict[str, SignalResult]
    summary: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "verdict": self.verdict.value,
            "signals_triggered": self.signals_triggered,
            "signals_evaluated": self.signals_evaluated,
            "not_evaluated_signals": self.not_evaluated_signals,
            "active_signals": self.active_signals,
            "evidence_hash": self.evidence_hash,
            "summary": self.summary,
            "signal_results": {
                k: {
                    "signal_name": v.signal_name,
                    "status": v.status.value,
                    "triggered": v.triggered,
                    "score": round(v.score, 4),
                    "latency_ms": round(v.latency_ms, 2),
                    "findings": [asdict(f) for f in v.findings],
                }
                for k, v in self.signal_results.items()
            },
        }
