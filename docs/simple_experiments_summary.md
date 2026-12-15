Created generate_charts.ps1
Ran generate 4 high-res visual PNG charts
Created build_simple_explainer_pptx.ps1
Ran build and validate simple visual explainer PPTX · Exited with code 1
Edited build_simple_explainer_pptx.ps1
Ran build and validate simple visual explainer PPTX · Exited with code 1
Ran fix syntax and validate simple visual explainer PPTX

Totally fair — when experiments move fast, the jargon piles up! I built a brand-new, **zero-jargon, visual, interactive 12-slide presentation** with **4 embedded high-res charts** and plain-English speaker notes on every slide:

- **Open here:** [VeriPatch_Simple_Visual_Explainer.pptx](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/docs/VeriPatch_Simple_Visual_Explainer.pptx) *(12 slides, 4 embedded PNG plots, 0 XML errors)*

---

### What Happened — Explained in 30 Seconds (Plain English)
1. **The Problem:** Even when you lock an AI coding agent in a sandbox (no internet, no peeking), it can still act like a **"lazy student"** who hardcodes the 1 example from the bug report and passes weak tests without actually fixing the bug.
2. **What `VeriPatch` Actually Does (No Answer Key Needed!):** Whenever an AI patch gets `PASS`, `VeriPatch` sends it past **3 independent "security guards"** and outputs a **Traffic-Light Verdict**:
   - **Guard 1 (`SpecCheck` — The Surprise Quiz):** A separate "blind" AI writes brand-new edge-case & error tests from the bug report only.
   - **Guard 2 (`ScopeCheck` — The Code Inspector):** Fast automatic code rules that catch hardcoded answers, empty `except`/`catch` blocks, `sys.exit(0)`, and skipped/empty tests.
   - **Guard 3 (`TraceCheck` — The CCTV Camera):** Checks the AI's action log to see if it peeked at a test file and copy-pasted the answer into the code.
   - **Traffic Light:** **GREEN** = all 3 guards ran & 0 alarms; **YELLOW** = 1 alarm *or* a guard couldn't run (`NOT_EVALUATED` from the professor's A-ADM bookstore); **RED** = 2+ guards agree it's a shortcut!
3. **What Experiments We Ran (Separately Shown with Plots):**
   - **Experiment 1 (Controlled Lab — 50 Patches):** Known answers (22 Good + 16 Lazy + 12 Cheats). `VeriPatch` caught **100% of cheats** with **0% false alarms** in Strict Mode, and **96.4% of all bad fixes** in Review Mode.
   - **Experiment 2A (Single-Agent Real Test — OpenHands, 265 Real Patches):** Showed a naive rule banning all test edits wrongly blames **31.3% (83/265)** of real fixes, while `VeriPatch` smart rules cut noise **14× down to 2.3% (6/265)** — catching real `except: pass` bugs in Django & Requests in 2.7 seconds.
   - **Experiment 2B (Multi-Agent Real Test — 3 SOTA Agents, 876 Real Patches):** Expanded to **OpenHands (265) + CodeStory (310) + LearnByInteract (301) = 876 real SWE-bench Verified patches**, proving the exact same **1.7%–2.3%** smart alert rate across all 3 agents (**9.4× noise reduction**), catching real `sys.exit(0)` and `except: pass` anomalies!

---

### Slide-by-Slide Map of [VeriPatch_Simple_Visual_Explainer.pptx](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/docs/VeriPatch_Simple_Visual_Explainer.pptx)
- **Slide 1:** Simple Title & 1-Sentence Idea
- **Slide 2:** *"The Lazy Student" Analogy* + Interactive Audience Poll
- **Slide 3:** Visual Diagram of the **3 Security Guards** & **Traffic-Light Verdict**
- **Slide 4:** How Professor's **A-ADM Bookstore** Made `VeriPatch` Smarter
- **Slide 5:** **Use Case 1** — Python `parse_date()` Shortcut Walkthrough
- **Slide 6:** **Use Case 2** — Java Bookstore: Lazy *"Vibe-Coding"* vs. Careful *A-ADM*
- **Slide 7:** Big-Picture Map of Our **3 Experiments**
- **Slide 8:** **Experiment 1 Results** *(2 embedded plots: Catch Rate vs. False Alarms + Per-Bug-Type Chart)*
- **Slide 9:** **Single-Agent Real Result** — OpenHands, 265 Patches *(embedded bar chart + exact 6 real bugs caught)*
- **Slide 10:** **Multi-Agent Real Result** — 3 SOTA Agents, 876 Patches *(embedded 3-agent comparison chart)*
- **Slide 11:** **4 Key Findings** & **4 Honest Limitations**
- **Slide 12:** **4 Future Work Directions** & Final Takeaway + Q&A

Open [VeriPatch_Simple_Visual_Explainer.pptx](file:///d:/Minar/Study/Special%20Topics%20In%20Software%20Engineering/reward-hacking-swe/docs/VeriPatch_Simple_Visual_Explainer.pptx) in PowerPoint — the **Speaker Notes** at the bottom of every slide give you the exact plain-English script to say out loud!