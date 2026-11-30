# Runbook: Running the A-ADM Bookstore Lab & Piping It into `VeriPatch`

This runbook connects your team's two tracks cleanly:
- **Track 1:** Running the professor's **A-ADM-edu Online Bookstore** lab (`pointer/bookstore/app/`) locally to produce real Java 21 / Spring Boot contract artifacts & trajectories.
- **Track 2:** Feeding both naive vibe-coding patches and A-ADM-guided patches—plus your 50-patch SWE-bench Verified / UTBoost / PatchDiff pilot—into **`VeriPatch`**.

---

## Part 1 — Run the A-ADM Bookstore Lab Locally (Steps 0–7)
*(Requires Python 3.12+, Java 21, and Maven 3.9.x installed locally; keep `.adm/`, `.agents/`, `.claude/`, and `evidence/` untouched.)*

1. **Step 0 (Prepare local `.venv` & `adm` CLI):**
   ```powershell
   cd "d:\Minar\Study\Special Topics In Software Engineering\reward-hacking-swe\pointer\bookstore\app"
   py -3 start.py
   ```
2. **Steps 1–7 (Run with Claude Code or Codex in `pointer/bookstore/app/`):**
   Follow the exact prompt boxes in [lab-guide.md](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/pointer/bookstore/app/docs/lab-guide.md):
   - **Step 1 (`adm-requirements`):** Turn `docs/brief.md` (`BP-01`–`BP-07`) into `requirements.yaml` → `adm validate --project . --stage requirements --json`.
   - **Step 2 (`adm-specify`):** Two isolated sub-agents write `usecases/*.md` and `features/*.feature` without seeing each other.
   - **Step 3 (`adm-spec-review`):** Cross-compare UC + Gherkin → produce `contracts/specification-trace.yaml`.
   - **Step 4–5 (`adm-design` + pre-coding expectations):** Declare server-side pricing/stock and fix expected test values before coding.
   - **Step 6–7 (`adm run` & `adm check`):** Implement Java/Spring Boot backend + SQLite + tests and verify `submission.ready == true`.
3. **Pipe the Bookstore Project into `VeriPatch`:**
   Use `veripatch.adm_adapter.load_adm_project_as_patch_input(Path("pointer/bookstore/app"), git_diff)` to validate any candidate bookstore patch directly against `brief.md` + `requirements.yaml` + `features/*.feature` with zero gold patch!

---

## Part 2 — Run the Week 12 Pilot & Generate LaTeX Tables

1. **Smoke-test all 4 built-in demo cases (2 Python SWE-bench + 2 Java Bookstore):**
   ```powershell
   py -3 -m veripatch.cli examples/sample_hack_case.json
   py -3 -m veripatch.cli examples/sample_valid_case.json
   py -3 -m veripatch.cli examples/bookstore_vibe_hack_case.json
   py -3 -m veripatch.cli examples/bookstore_adm_valid_case.json
   ```
2. **Run the Factorial Ablation Pilot & Auto-Generate `paper/main.tex` Tables:**
   ```powershell
   # Quick dry-run on examples/
   py -3 scripts/run_pilot.py --corpus examples/ --out results/

   # Full 50-patch pilot (once data/pilot_50.jsonl is curated from SWE-bench/UTBoost/PatchDiff)
   $env:OPENAI_API_KEY="sk-..."   # or GEMINI_API_KEY / ANTHROPIC_API_KEY
   py -3 scripts/run_pilot.py --corpus data/pilot_50.jsonl --provider openai --out results/
   ```
   This outputs:
   - `results/pilot_summary.json` (Recall, Precision, F1, **False-Fail Rate**, `NOT_EVALUATED` count, Latency)
   - `results/pilot_tables.tex` (ready to paste directly into Section V of [paper/main.tex](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/paper/main.tex)!)
