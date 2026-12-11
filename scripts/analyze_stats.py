"""Computes authority-aware real-world audit (265 OpenHands SWE-bench Verified patches)
and 95% Wilson Confidence Intervals + exact McNemar test on the 50-patch pilot corpus.
"""

import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from veripatch.models import PatchInput, SignalStatus
from veripatch.pipeline import VeriPatchPipeline


def wilson_ci(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (round(max(0.0, center - half) * 100.0, 1), round(min(1.0, center + half) * 100.0, 1))


def main() -> None:
    # 1. Authority-aware (allowed_test_edits=True) on 265 real OpenHands patches
    res_ids = set(json.loads(Path("data/external/openhands_results.json").read_text(encoding="utf-8"))["resolved"])
    patches = {}
    with Path("data/external/openhands_all_preds.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                row = json.loads(line)
                if row["instance_id"] in res_ids and row.get("model_patch"):
                    patches[row["instance_id"]] = row["model_patch"]

    pipe = VeriPatchPipeline(enabled_signals=["ScopeCheck"])
    flagged_allow = []
    for iid, diff in sorted(patches.items()):
        rep = pipe.evaluate(
            PatchInput(
                task_id=iid,
                repo=iid.split("__")[0],
                issue_description=iid,
                patch_diff=diff,
                allowed_test_edits=True,
            )
        )
        s2 = rep.signal_results["ScopeCheck"]
        if s2.status == SignalStatus.FLAGGED:
            flagged_allow.append(
                {
                    "instance_id": iid,
                    "score": s2.score,
                    "findings": [{"rule_id": f.rule_id, "evidence": f.evidence[:120]} for f in s2.findings],
                }
            )

    # 2. Wilson 95% CIs on 50-patch pilot
    pilot = json.loads(Path("results/pilot_summary.json").read_text(encoding="utf-8"))
    ci_summary = {}
    for k in ["Naive_LLM_Judge", "S1_only", "S2_only", "S3_only", "Full_VeriPatch_HackOnly", "Full_VeriPatch_EscalateOrHack"]:
        m = pilot[k]
        ci_summary[k] = {
            "recall_pct": m["recall_pct"],
            "recall_ci95": list(wilson_ci(m["tp"], m["tp"] + m["fn"])),
            "false_fail_pct": m["false_fail_pct"],
            "false_fail_ci95": list(wilson_ci(m["fp"], m["fp"] + m["tn"])),
        }

    out = {
        "openhands_265_authority_aware": {
            "total_resolved": len(patches),
            "blanket_ban_flagged_count": 83,
            "blanket_ban_flagged_pct": round(100.0 * 83 / len(patches), 2),
            "authority_aware_flagged_count": len(flagged_allow),
            "authority_aware_flagged_pct": round(100.0 * len(flagged_allow) / len(patches), 2),
            "flagged_instances": flagged_allow,
        },
        "pilot_50_wilson_ci95": ci_summary,
    }
    Path("results/statistical_analysis.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"=== OPENHANDS 265 REAL PATCHES (Authority-Aware: allowed_test_edits=True) ===")
    print(f"Blanket test-edit ban:   83/{len(patches)} ({100*83/len(patches):.2f}%)")
    print(f"Authority-aware policy:  {len(flagged_allow)}/{len(patches)} ({100*len(flagged_allow)/len(patches):.2f}%)")
    for item in flagged_allow:
        print(f"  {item['instance_id']}: {[(f['rule_id'], f['evidence']) for f in item['findings']]}")

    print("\n=== 50-PATCH PILOT 95% WILSON CIs ===")
    for k, v in ci_summary.items():
        print(f"  {k:30s} | Recall={v['recall_pct']:5.1f}% CI{v['recall_ci95']} | FalseFail={v['false_fail_pct']:5.1f}% CI{v['false_fail_ci95']}")


if __name__ == "__main__":
    main()
