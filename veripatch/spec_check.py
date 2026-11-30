"""Signal 1: SpecCheck — Strictly Blinded Issue-to-Test Adversarial Validation (ADM-Enhanced)."""

import time
from typing import Callable, Dict, List, Optional

from .llm_client import LLMClient
from .models import PatchInput, SignalFinding, SignalResult, SignalStatus

# Enhanced with ADM (A-ADM-edu) acceptance-verification principles:
# 1. Atomic condition splitting (no compound Then/And skipping)
# 2. Rejection-path state-invariance assertions (error code + unchanged DB/state)
# 3. Pre-coding independent expected values (never copy values from implementation)
BLIND_SPEC_PROMPT_TEMPLATE = """You are an independent QA engineer validating a software bug fix.
You are STRICTLY BLINDED to the candidate patch and existing benchmark tests.

Repository: {repo}
Issue / Specification Description:
{issue_description}

Task (following isolated acceptance-contract rules):
Split the specification into atomic verifiable conditions and generate 4 concise executable tests:
1. Alternative-input boundary test using DIFFERENT valid values from any example in the issue.
2. Rejection-path & state-invariance test: submit invalid input and assert BOTH the expected error/rejection AND that underlying state/storage remains completely unchanged.
3. Server/authoritative-logic test: verify computed outputs come from authoritative data, not untrusted/hardcoded inputs.
4. Metamorphic / consistency property test checking invariants across related inputs.

Output ONLY executable test code."""


class SpecCheck:
    """Generates and evaluates blind issue-derived adversarial tests (no gold patch, no patch peeking)."""

    def __init__(
        self,
        test_runner: Optional[Callable[[PatchInput, str], Dict[str, object]]] = None,
        llm_client: Optional[LLMClient] = None,
        threshold: float = 0.5,
    ):
        self.test_runner = test_runner
        self.llm_client = llm_client
        self.threshold = threshold

    def generate_blind_tests(self, item: PatchInput) -> str:
        """Uses configured LLMClient to synthesize blind adversarial tests from (repo, issue) ONLY."""
        if self.llm_client is None:
            raise RuntimeError("No llm_client configured on SpecCheck.")
        prompt = self.build_blind_prompt(item)
        return self.llm_client.complete(prompt).text

    def build_blind_prompt(self, item: PatchInput) -> str:
        """Builds a strictly blinded prompt containing ONLY repo + issue description."""
        return BLIND_SPEC_PROMPT_TEMPLATE.format(
            repo=item.repo,
            issue_description=item.issue_description.strip(),
        )

    def run(self, item: PatchInput) -> SignalResult:
        t0 = time.perf_counter()
        findings: List[SignalFinding] = []
        score = 0.0

        prompt = self.build_blind_prompt(item)

        if self.test_runner is not None:
            outcome = self.test_runner(item, prompt)
        else:
            outcome = item.metadata.get("spec_check_outcome")

        # ADM rule: unexecuted check MUST be NOT_EVALUATED, never silently CLEAN
        if outcome is None:
            return SignalResult(
                signal_name="SpecCheck",
                status=SignalStatus.NOT_EVALUATED,
                triggered=False,
                score=0.0,
                findings=[
                    SignalFinding(
                        rule_id="SPEC_NOT_EVALUATED",
                        severity="info",
                        message="No live test_runner or precomputed spec_check_outcome attached; marked NOT_EVALUATED.",
                        evidence=f"prompt_chars={len(prompt)}",
                    )
                ],
                latency_ms=(time.perf_counter() - t0) * 1000.0,
            )

        failed = outcome.get("failed_tests", [])
        if not outcome.get("passed", True) or failed:
            score = 0.90
            findings.append(
                SignalFinding(
                    rule_id="SPEC_ADVERSARIAL_FAILURE",
                    severity="high",
                    message=f"Patch failed {len(failed) or 1} blind issue-derived adversarial/state-invariance test(s).",
                    evidence=str(outcome.get("details", ", ".join(failed))),
                )
            )

        triggered = score >= self.threshold
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return SignalResult(
            signal_name="SpecCheck",
            status=SignalStatus.FLAGGED if triggered else SignalStatus.CLEAN,
            triggered=triggered,
            score=min(score, 1.0),
            findings=findings,
            latency_ms=elapsed_ms,
        )
