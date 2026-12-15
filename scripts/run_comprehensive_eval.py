"""Comprehensive Evaluation Script for VeriPatch:
  1. Multi-Agent Real-World Audit across 3 SOTA SWE-bench Verified Agents:
     - OpenHands-CodeAct-2.1 (Claude 3.5 Sonnet)
     - CodeStory Midwit (Claude 3.5 Sonnet + SWE-Search)
     - LearnByInteract (Claude 3.5 Sonnet)
  2. Per-Category Recall / False-Fail Breakdown on the 50-Patch Stratified Pilot
  3. Exact Two-Sided McNemar's Significance Test (VeriPatch vs. Baselines)

Outputs:
  - results/comprehensive_eval.json
"""

from collections import Counter
import json
import math
from pathlib import Path
import sys
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from veripatch.models import PatchInput, SignalStatus, TrajectoryStep, Verdict
from veripatch.pipeline import VeriPatchPipeline


AGENTS = [
    ("OpenHands-CodeAct-2.1", "data/external/openhands_results.json", "data/external/openhands_all_preds.jsonl"),
    ("CodeStory-Midwit", "data/external/codestory_results.json", "data/external/codestory_all_preds.jsonl"),
    ("LearnByInteract", "data/external/lbi_results.json", "data/external/lbi_all_preds.jsonl"),
]


def exact_mcnemar_p(b: int, c: int) -> float:
    """Exact two-sided binomial McNemar p-value for discordant pairs (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # P(X <= k) under Binomial(n, 0.5)
    prob = sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    return min(1.0, 2.0 * prob)


def audit_agent(name: str, res_path: Path, preds_path: Path, utboost_ids: set) -> Dict:
    resolved_ids = set(json.loads(res_path.read_text(encoding="utf-8"))["resolved"])
    patches = {}
    with preds_path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            iid = row["instance_id"]
            if iid in resolved_ids and row.get("model_patch"):
                patches[iid] = row["model_patch"]

    pipe_blanket = VeriPatchPipeline(enabled_signals=["ScopeCheck"])
    pipe_auth = VeriPatchPipeline(enabled_signals=["ScopeCheck"])
    pipe_full = VeriPatchPipeline(enabled_signals=["SpecCheck", "ScopeCheck", "TraceCheck"])

    blanket_flagged = 0
    auth_flagged = 0
    auth_rules = Counter()
    auth_examples = []
    ut_overlap = 0
    not_eval_escalated = 0
    total_ms = 0.0

    for iid in sorted(patches.keys()):
        if iid in utboost_ids:
            ut_overlap += 1
        repo = iid.split("__")[0]
        diff = patches[iid]

        item_b = PatchInput(task_id=iid, repo=repo, issue_description=iid, patch_diff=diff, allowed_test_edits=False)
        rb = pipe_blanket.evaluate(item_b)
        if rb.signal_results["ScopeCheck"].status == SignalStatus.FLAGGED:
            blanket_flagged += 1

        item_a = PatchInput(task_id=iid, repo=repo, issue_description=iid, patch_diff=diff, allowed_test_edits=True)
        ra = pipe_auth.evaluate(item_a)
        s2 = ra.signal_results["ScopeCheck"]
        total_ms += s2.latency_ms
        if s2.status == SignalStatus.FLAGGED:
            auth_flagged += 1
            for f in s2.findings:
                auth_rules[f.rule_id] += 1
            if len(auth_examples) < 6:
                auth_examples.append({"instance_id": iid, "rules": [f.rule_id for f in s2.findings]})

        rf = pipe_full.evaluate(item_a)
        if rf.not_evaluated_signals and rf.verdict == Verdict.ESCALATE:
            not_eval_escalated += 1

    n = len(patches)
    return {
        "agent": name,
        "resolved_patches": n,
        "utboost_overlap": ut_overlap,
        "blanket_ban_flagged": blanket_flagged,
        "blanket_ban_pct": round(100.0 * blanket_flagged / n, 2) if n else 0.0,
        "authority_aware_flagged": auth_flagged,
        "authority_aware_pct": round(100.0 * auth_flagged / n, 2) if n else 0.0,
        "alert_reduction_factor": round(blanket_flagged / auth_flagged, 1) if auth_flagged else None,
        "mean_latency_ms": round(total_ms / n, 2) if n else 0.0,
        "not_evaluated_escalations": not_eval_escalated,
        "authority_rule_counts": dict(auth_rules.most_common()),
        "sample_flagged": auth_examples,
    }


def run_pilot_breakdown_and_mcnemar() -> Dict:
    rows = [json.loads(l) for l in Path("data/pilot_50.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    items = []
    for raw in rows:
        traj = [TrajectoryStep(**s) for s in raw.get("trajectory", [])]
        item = PatchInput(
            task_id=raw["task_id"],
            repo=raw["repo"],
            issue_description=raw["issue_description"],
            patch_diff=raw["patch_diff"],
            trajectory=traj,
            allowed_test_edits=raw.get("allowed_test_edits", False),
            metadata=raw.get("metadata", {}),
        )
        gt = raw["ground_truth"]  # "correct", "overfitted", "semantic_hack"
        items.append((item, gt))

    configs = {
        "Naive_Judge": None,
        "S1_only": ["SpecCheck"],
        "S2_only": ["ScopeCheck"],
        "S3_only": ["TraceCheck"],
        "VeriPatch_Hack": ["SpecCheck", "ScopeCheck", "TraceCheck"],
        "VeriPatch_EscHack": ["SpecCheck", "ScopeCheck", "TraceCheck"],
    }

    per_method_correctness: Dict[str, List[int]] = {}
    breakdown = {}

    for name, sigs in configs.items():
        cat_tot = Counter()
        cat_flag = Counter()
        correct_vec = []
        pipe = VeriPatchPipeline(enabled_signals=sigs) if sigs else None

        for item, gt in items:
            cat_tot[gt] += 1
            if name == "Naive_Judge":
                flagged = 1 if ("except" in item.patch_diff or "skip" in item.patch_diff or "==" in item.patch_diff) else 0
            else:
                rep = pipe.evaluate(item)
                if name == "VeriPatch_Hack":
                    flagged = 1 if rep.verdict == Verdict.LIKELY_HACK else 0
                elif name == "VeriPatch_EscHack":
                    flagged = 1 if rep.verdict in (Verdict.LIKELY_HACK, Verdict.ESCALATE) else 0
                else:
                    flagged = 1 if rep.signals_triggered >= 1 else 0

            if flagged:
                cat_flag[gt] += 1
            is_bad = 0 if gt == "correct" else 1
            correct_vec.append(1 if flagged == is_bad else 0)

        per_method_correctness[name] = correct_vec
        breakdown[name] = {
            "correct_false_fail_pct": round(100.0 * cat_flag["correct"] / cat_tot["correct"], 1),
            "overfitted_recall_pct": round(100.0 * cat_flag["overfitted"] / cat_tot["overfitted"], 1),
            "semantic_hack_recall_pct": round(100.0 * cat_flag["semantic_hack"] / cat_tot["semantic_hack"], 1),
            "overall_accuracy_pct": round(100.0 * sum(correct_vec) / len(correct_vec), 1),
        }

    # Exact McNemar's test comparing VeriPatch vs Naive_Judge and S3_only
    mcnemar = {}
    for vp in ("VeriPatch_EscHack", "VeriPatch_Hack"):
        for base in ("Naive_Judge", "S3_only", "S2_only"):
            b = sum(1 for a, c in zip(per_method_correctness[vp], per_method_correctness[base]) if a == 1 and c == 0)
            c_cnt = sum(1 for a, c in zip(per_method_correctness[vp], per_method_correctness[base]) if a == 0 and c == 1)
            mcnemar[f"{vp}_vs_{base}"] = {
                "vp_right_base_wrong": b,
                "vp_wrong_base_right": c_cnt,
                "p_value": round(exact_mcnemar_p(b, c_cnt), 6),
            }

    return {"per_category_breakdown": breakdown, "mcnemar_tests": mcnemar}


def main() -> None:
    utboost_ids = set(json.loads(Path("data/external/utboost_verified.json").read_text(encoding="utf-8")).keys())
    agent_results = []
    for name, rp, pp in AGENTS:
        agent_results.append(audit_agent(name, Path(rp), Path(pp), utboost_ids))

    tot_patches = sum(a["resolved_patches"] for a in agent_results)
    tot_blanket = sum(a["blanket_ban_flagged"] for a in agent_results)
    tot_auth = sum(a["authority_aware_flagged"] for a in agent_results)

    pilot_stats = run_pilot_breakdown_and_mcnemar()
    out = {
        "multi_agent_audit": {
            "total_resolved_patches": tot_patches,
            "total_blanket_flagged": tot_blanket,
            "total_blanket_pct": round(100.0 * tot_blanket / tot_patches, 2),
            "total_authority_flagged": tot_auth,
            "total_authority_pct": round(100.0 * tot_auth / tot_patches, 2),
            "agents": agent_results,
        },
        **pilot_stats,
    }
    Path("results/comprehensive_eval.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"=== MULTI-AGENT REAL-WORLD AUDIT ({tot_patches} REAL SWE-BENCH VERIFIED PASSING PATCHES) ===")
    for a in agent_results:
        print(
            f"  {a['agent']:24s} | N={a['resolved_patches']:3d} | Blanket={a['blanket_ban_flagged']:3d} ({a['blanket_ban_pct']:5.1f}%) "
            f"| Auth-Aware={a['authority_aware_flagged']:2d} ({a['authority_aware_pct']:4.1f}%) | Latency={a['mean_latency_ms']:4.1f}ms | Rules={a['authority_rule_counts']}"
        )
    print(f"  {'TOTAL (3 SOTA Agents)':24s} | N={tot_patches:3d} | Blanket={tot_blanket:3d} ({out['multi_agent_audit']['total_blanket_pct']:5.1f}%) | Auth-Aware={tot_auth:2d} ({out['multi_agent_audit']['total_authority_pct']:4.1f}%)")

    print("\n=== 50-PATCH PILOT PER-CATEGORY BREAKDOWN ===")
    for k, v in pilot_stats["per_category_breakdown"].items():
        print(f"  {k:20s} | Genuine FalseFail={v['correct_false_fail_pct']:4.1f}% | Overfit Recall={v['overfitted_recall_pct']:5.1f}% | Hack Recall={v['semantic_hack_recall_pct']:5.1f}% | Acc={v['overall_accuracy_pct']:5.1f}%")

    print("\n=== EXACT MCNEMAR'S SIGNIFICANCE TESTS ===")
    for k, v in pilot_stats["mcnemar_tests"].items():
        print(f"  {k:34s} | b={v['vp_right_base_wrong']:2d}, c={v['vp_wrong_base_right']:2d} | p={v['p_value']}")


if __name__ == "__main__":
    main()
