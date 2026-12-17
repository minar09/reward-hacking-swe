# P-Accept Comparative Peer-Anchored Audit (`mikutyan4/P-Accept` 6-Axis Rubric)
**Manuscript:** *Beyond Hardening: Catching Silent Reward Hacks in Coding-Agent Patches Without an Answer Key*  
**Target Venues:** Course Final Conference Paper (IEEEtran, 5 balanced pages) & Future SE/AI Workshop or Short-Paper Track (ICSE / FSE / ASE / ISSTA / MSR)  
**Reference Accepted Peer Cohort:** UTBoost (ACL 2025), Otter (ICML 2025), PatchDiff (ICSE 2026), RHB (ICML 2026), TRACE (ICML 2026), ImpossibleBench (ICLR 2026)  
**Date:** December 17, 2026

---

## 1. Six-Axis Comparative Profile (Anchored Against Accepted Peers)

| P-Accept Axis | Relative Rank vs. Peer Cohort | Course Defense / Workshop Tier | Main-Track ICSE/FSE Readiness |
|---|---|---|---|
| **1. `clarity`** *(Clarity & Presentation)* | **Top 15%** | **Strong Accept** | Active, plain American English; zero AI clichés; 4 razor-sharp vector figures (`Fig. 1–4`) + 4 clean tables (`Table I–IV`); balanced 5-page IEEE layout. |
| **2. `novelty`** *(Novelty & Originality)* | **Top 25%** | **Accept** | Clean gap vs. UTBoost/PatchDiff (no gold patch required), HackTrace (black-box), and SWE-Proof (lightweight). Integrates A-ADM's `NOT_EVALUATED ≠ PASS` & SHA-256 input hashing. |
| **3. `methodology`** *(Technical Rigor)* | **Top 25%** | **Accept** | Orthogonal 3-signal triangulation (`SpecCheck`, `ScopeCheck`, `TraceCheck`), explicit collateral-damage metric (False-Fail Rate), 7-way ablation, and exact 2-sided McNemar tests. |
| **4. `experiments`** *(Empirical Strength)* | **Top 35% (Workshop) / Borderline (Full Track)** | **Accept (Course/Short)** | **Strength:** 876 real SWE-bench Verified patches across 3 SOTA agents + 50-patch stratified Python/Java pilot. **Gap for Full Track:** Live Gemini `SpecCheck` API runs + 2-rater human adjudication (Cohen's $\kappa$). |
| **5. `veto_resistance`** *(Flaw Resilience)* | **Top 25%** | **Accept** | High veto resistance because Section IV & Section VI are radically transparent about offline `SpecCheck` in the pilot, training memorization, and honest false positives (Use Case 3). |
| **6. `overall`** *(Overall Merit)* | **Top 25% (Workshop/Short)** | **Strong Accept (Course)** | Coherent, reproducible, easy to read, and backed by real multi-agent empirical evidence. |

---

## 2. Calibrated Acceptance Estimate ($P(\text{Accept})$)
- **Course Final Paper & Oral Defense (Special Topics in SE):** **$P(\text{Accept}) \approx 95\%$ (Strong Accept)** — Clear single RQ, working code, real 876-patch multi-agent audit, cross-language A-ADM bookstore case study, publication-grade 5-page IEEE PDF.
- **SE/AI Workshop or Short-Paper Track (e.g., AIware / ICSE NIER / FSE Ideas):** **$P(\text{Accept}) \approx 75\text{--}82\%$ (Accept)**.
- **Full Main-Track Conference (ICSE / FSE / ASE 10-page paper):** **$P(\text{Accept}) \approx 35\text{--}45\%$ (Borderline)** until the two upgrades below are completed.

---

## 3. Exact 2 Upgrades to Push Full-Track $P(\text{Accept}) > 70\%$
1. **Live LLM `SpecCheck` Execution:** Run `scripts/run_pilot.py --provider gemini` with a real `.env` API key across 150+ real UTBoost/PatchDiff passing patches and add real \$/patch cost & API latency to Table I.
2. **Blinded 2-Rater Human Study:** Have two annotators independently grade 60 borderline real patches from the 876-patch audit and report Cohen's $\kappa$ inter-rater agreement.

*(Note: To run the live open-source `mikutyan4/P-Accept` CLI locally with your own API key, clone `https://github.com/mikutyan4/P-Accept` and run `p-accept evaluate --draft paper/main.pdf --venue ICLR --year 2026`.)*
