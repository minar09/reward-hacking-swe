# PaperOrchestra Stage 5 — Simulated Peer Review & Quality Audit
**Manuscript:** *Beyond Hardening: Reference-Free Triangulated Validation for Detecting Semantic Reward Hacking in Coding Agents*  
**Venue Rubric:** ICSE / FSE / ASE Short or Full Conference Track  
**Date:** December 7, 2026

---

## 1. Automated Structural & Artifact Checks
- **LaTeX Citations:** 16/16 unique `\cite{...}` keys matched in `paper/references.bib` (0 missing).
- **Placeholders Remaining:** 0 `\tbd{...}` markers remaining in `paper/main.tex`.
- **Figures & Tables:** 2 vector figures (`fig_architecture.tex`, `fig_tradeoff.tex`) + 3 tables (`tab:main_results`, `tab:ablation`, `tab:positioning`) cross-referenced cleanly.
- **Repository Secret Safety:** `.env`, `.env.*`, `*.key`, and `pointer/` are all excluded via `.gitignore`; zero API keys present in any tracked file.

---

## 2. Simulated Peer-Review Scores (1–5 Scale)
| Criterion | Score | Assessment |
|---|---:|---|
| **Problem Clarity & Motivation** | **4.5 / 5** | Crisp separation of tampering, leakage, overfitting, and semantic shortcuts; strongly grounded in 2025–2026 literature (UTBoost, PatchDiff, TRACE, SWE-Proof, Pro Verified) and classical TSE/TOSEM APCA. |
| **Methodological Novelty (`VeriPatch`)** | **4.5 / 5** | Reference-free 3-signal triangulation + A-ADM's `NOT_EVALUATED ≠ PASS` & SHA-256 `evidence_hash` fills a clear gap vs. gold-patch-dependent validators. |
| **Empirical Rigor & Transparency** | **4.0 / 5** | Explicit metric denominators, 7-way factorial ablation, honest False-Fail Rate reporting, and Case 3 false-positive analysis are strong. *To push to 5/5 before camera-ready:* swap the 50-patch pilot for live Gemini `SpecCheck` runs on 100–150 public UTBoost/PatchDiff patches + report Cohen's $\kappa$ from 2-rater adjudication. |
| **Cross-Language External Validity** | **4.5 / 5** | Adding the Java/Spring Boot Online Bookstore controlled case study (Vibe-Coding vs. A-ADM) directly addresses Python-only SWE-bench limitations. |
| **Writing & Visual Polish** | **4.5 / 5** | Native TikZ architecture diagram + PGFPlots trade-off chart ensure publication-grade vector rendering on Overleaf. |

---

## 3. Recommended Final Polish Before Dec 14–21 Submission
1. **Live Gemini Pilot Refresh:** Drop `GEMINI_API_KEY=...` into a local gitignored `.env` file and re-run `scripts/run_pilot.py --corpus data/pilot_50.jsonl --provider gemini --out results/` to add live API \$ cost and latency to Table I.
2. **Real UTBoost / PatchDiff Ingestion:** Add 50–100 public passing patches from `uiuc-kang-lab/UTBoost` and `ZJU-CTAG/PatchDiff` and run 2-rater blinded adjudication on 40–60 cases to report Cohen's $\kappa$.
3. **Compile on Overleaf:** Upload `paper/` (`main.tex`, `references.bib`, `figures/fig_architecture.tex`, `figures/fig_tradeoff.tex`) to Overleaf and verify 8–10 page fit with zero overfull hboxes.
