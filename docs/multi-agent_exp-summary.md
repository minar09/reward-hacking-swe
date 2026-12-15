Ran download CodeStory and LearnByInteract real SWE-bench patches
Created run_comprehensive_eval.py
Ran run 3-agent real audit, per-category breakdown, and McNemar tests

Running the comprehensive 3-agent real-world audit (OpenHands + CodeStory + LearnByInteract), per-category recall breakdown, and exact McNemar significance tests — I'll update the paper and slides as soon as it finishes.

Edited main.tex
Edited build_adm_and_final_decks.ps1
Edited build_adm_and_final_decks.ps1
Ran build and validate final PDF and 12-slide PPTX

**Honest Assessment:** Before today, you had a strong pilot + single-agent audit (OpenHands, 265 patches), which was good for a course check-in—but a tough professor or peer discussant would likely ask three questions: *(1) Does it generalize across multiple SOTA agents? (2) Which exact failure types (hacks vs. subtle overfitting) does each signal catch? (3) Are the improvements statistically significant?*

I just ran those **three comprehensive experiments**, verified everything, and integrated the full results into both your **IEEE PDF** and your **12-slide final presentation**:

---

### 1. New Comprehensive Experimental Results ([run_comprehensive_eval.py](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/scripts/run_comprehensive_eval.py))

**A. Real-World Multi-Agent Audit — 876 Resolved SWE-bench Verified Passing Patches (3 SOTA Agents):**
| SOTA Agent | Resolved ($N$) | Blanket Test Ban | Authority-Aware (`VeriPatch`) | Latency | Real Anomalies Caught |
|---|---:|---:|---:|---:|---|
| OpenHands-CodeAct-2.1 | 265 | 83 (31.3%) | **6 (2.3%)** | 9.8 ms | Bare `except -> pass`, skips, empty tests |
| CodeStory-Midwit | 310 | 32 (10.3%) | **7 (2.3%)** | 0.4 ms | **2× `sys.exit(0)`**, 5× skips, 5× empty tests |
| LearnByInteract | 301 | 55 (18.3%) | **5 (1.7%)** | 1.4 ms | **1× `sys.exit(0)`**, `except -> pass`, skip |
| **Total (3 SOTA Agents)** | **876** | **170 (19.4%)** | **18 (2.05%)** | **3.9 ms** | **9.4× alert reduction; 876/876 `NOT_EVALUATED` guard** |

**B. Per-Category Breakdown & Exact Two-Sided McNemar Significance (50-Patch Stratified Pilot):**
- **Deliberate Semantic Hacks:** `VeriPatch (LIKELY_HACK)` catches **100.0%** at **0.0% False-Fail Rate** (vs. 50.0% Naive Judge, 75.0% `S2` only, 83.3% `S3` only).
- **Subtle Test-Overfitting:** `VeriPatch (ESCALATE+HACK)` catches **93.8%** (vs. 50.0% Naive Judge / `S2` / `S3`).
- **Statistical Significance (Exact McNemar's Test):**
  - `VeriPatch (ESCALATE+HACK)` vs. Naive Judge: **14–0 discordant wins ($p = 0.00012$)**.
  - `VeriPatch (LIKELY_HACK)` vs. Naive Judge: **9–0 ($p = 0.0039$)**.
  - `VeriPatch (ESCALATE+HACK)` vs. `ScopeCheck` alone: **10–0 ($p = 0.0020$)** — proving multi-signal triangulation significantly beats static rules alone.

Raw JSON saved in [comprehensive_eval.json](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/results/comprehensive_eval.json).

---

### 2. Updated Final Deliverables (Defense-Ready)
1. **12-Slide Final Presentation (0 XML errors):** [Final_Presentation_Updated.pptx](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/docs/Final_Presentation_Updated.pptx)
   - Expanded from 10 → **12 slides** with **3 dedicated, clean visual Results slides** + speaker notes:
     - **Slide 9:** *Pilot Results, Per-Category Recall & Exact McNemar Significance ($p = 0.00012$)*
     - **Slide 10:** *7-Way Factorial Ablation Table* (showing how triangulation cuts False-Fail to 0.0%)
     - **Slide 11:** *Real-World Multi-Agent Audit across 876 SWE-bench Verified Passing Patches* (OpenHands, CodeStory, LearnByInteract)
2. **Compiled IEEE Conference Paper PDF (0 errors, 0 Overfull `\hbox`):** [main.pdf](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/paper/main.pdf)
   - Updated Abstract, Section V.A (per-category recall & McNemar p-values), and Section V.D (**new Table III: 876-Patch Multi-Agent Audit**).

You are **completely ready for your final oral defense and paper submission**! *(Only optional future addition for a post-course ICSE/FSE camera-ready submission: running live Gemini `SpecCheck` over a larger subset with `.env` + 2-rater Cohen's $\kappa$.)*