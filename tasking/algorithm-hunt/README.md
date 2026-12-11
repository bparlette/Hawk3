# Algorithm Hunt — hobby-scale FunSearch discovery test

**You are a fresh reviewer with zero context. This README is the whole brief.**
Read it, skim the notebooks, then answer the review questions at the end.
Be adversarial: we want the strongest critique, not encouragement.

## The thesis

DeepMind's **FunSearch** (2023) paired an LLM proposer with an exact
automatic evaluator and discovered genuinely new mathematics (cap sets) and a
better online bin-packing heuristic — using roughly **a million program
samples** from a fast, weak model (PaLM 2 / Codey).

Our question: **does FunSearch-style discovery replicate at hobby scale?**
Specifically, can a much stronger modern coding model
(**Qwen2.5-Coder-32B-Instruct**, open weights, one Colab A100) compensate for
a search budget ~1000× smaller — **hundreds to low thousands of evaluated
candidates** — and still *discover* (not merely refine) a useful strategy?

We distinguish three claims, in increasing strength:

1. **Pipeline works** — the model writes valid programs, the evaluator scores
   them correctly, the search maintains behavioral diversity.
2. **Seeded improvement works** — given human-designed starting heuristics,
   the loop improves them.
3. **Unseeded (cold) discovery works** — starting from only a textbook
   baseline, with no hints about better strategies, the loop finds a strategy
   that beats strong baselines on unseen instances.

Claim 3 is the experiment. Claims 1–2 are controls.

## The problem

**Online bin packing.** Items arrive one at a time, must be placed
immediately into a bin of fixed capacity, never moved. A candidate is a
Python scoring function over open bins; the harness places each item in the
highest-scoring feasible bin, opening a new bin only when nothing fits.
Fitness = mean **relative excess bins** over the L1 lower bound,
mean((bins − L1)/L1), L1 = ceil(total size / capacity). Lower is better.
0.05 = 5% more bins than the lower bound. The verifier is exact and cheap —
no learned judge anywhere in the loop.

## Phase history (all numbers measured, Dec 9–10, 2026)

### Phase 1 — `algorithm_hunt.ipynb`
Qwen2.5-Coder-1.5B proposer. Never beat best-fit. Established the harness,
checkpointing discipline (Colab disconnects; everything resumable from Drive),
and that a 1.5B proposer is too weak. Design rationale: `DESIGN.md`.

### Phase 2 — `algorithm_hunt_phase2.ipynb`
32B proposer. Stopped at generation ~15 (checkpoint A15/B14/C14).
**Champion held-out excess 0.0415 = exactly the best-fit seed; never
dethroned in 15 generations.** Failure mode: Arm A clone-collapsed
(population converged to behavioral copies of one program); Arm B correctness
degraded 18/20 → 10/20. Diversity and correctness were the binding
constraints, not idea quality.

### Phase 3 — `algorithm_hunt_phase3.ipynb`
Diversity/correctness fixes. Stopped at generation 5 by choice (Colab compute
units are limited). Correctness 19–20/20 and 16–20 distinct behaviors per
generation — Phase 2's failure modes fixed. But quality flat: **champion
held-out excess exactly 0.0501 = best-fit seed, never dethroned.**

### Headroom check — `headroom/REPORT.md` (read this; it changed everything)
Local CPU analysis between Phase 3 and 4. Key findings:

- Phase 2/3 selection used **6 instances × 150 items, uniform sizes, cap 100**;
  held-out measurement used **4 × 250, Weibull, cap 120**. The distribution
  mismatch meant selection *actively rejected* the strategies that win on the
  held-out distribution.
- A hand-written **threshold-fit** heuristic (prefer tight fits only below a
  gap threshold) beats best-fit on the held-out distribution by −0.0035
  (paired CI excludes 0) but is *worse* on the uniform training distribution.
- A tabular T[gap%] coordinate-descent optimum also beats best-fit held-out.
- Dead-zone / target-gap heuristics (which Phase 2/3 seeded as examples) are
  strongly deleterious — they were poisoning the prompt and pool.
- Verdict: **search + benchmark-design problem, not a distribution ceiling
  and not an interface limit.** Online headroom at n=150–250 is real but
  small (~0.0015–0.0035 absolute, 3–8% relative).

Three outside AIs (Neon, ChatGPT, Sonnet) were consulted over three rounds;
their adjudicated consensus shaped Phase 4. The decisive catches: migration
between islands would contaminate a cold arm with seeded code (Neon);
best-of-N and parameter-optimizer controls are required before crediting
evolution (Sonnet); split discovery vs seeded optimization into separate
tracks with pre-registered criteria (ChatGPT).

### Phase 4 — `algorithm_hunt_phase4.ipynb` (the result under review)

Design, locked before launch:

- **Two zero-migration arms** (no migration within or between arms):
  - **Arm A — cold discovery:** 4 islands seeded *only* with best-fit. The
    cold prompt is built by a separate function with a self-test asserting no
    seeded-strategy vocabulary (threshold / dead-zone / target-gap / tabular /
    diagnostics all banned). No hints about what beats best-fit.
  - **Arm B — seeded ceiling:** best-fit + threshold-fit + tabular seeds,
    threshold-difference diagnostics allowed in prompt. Positive control.
  - **Arm N — best-of-N control:** independent sampling from the cold prompt,
    best-fit parent only, no evolution. **200 proposals** (see weaknesses).
- **Thought+code prompting** (EoH-style): each candidate carries a
  one-sentence algorithmic hypothesis, stored and shown to descendants.
- **Distribution:** Weibull k=3, scale=45, cap=100 (the FunSearch/EoH
  benchmark family), n=250 items/instance. Selection: 200 instances with
  perturbed parameters (shape 2.7–3.3, scale ±7%). **Sealed test:** 200
  instances, exact distribution, independent seeds, touched only by the
  verdict cell. Plus 200 cap-120 transfer instances.
- **Evaluation:** two-stage (screen 50 instances → top 8 on full 200),
  common random numbers, lexicographic promotion (excess primary,
  sum-of-squares fill tie-breaker), rank-based parent sampling, **no runtime
  term in fitness** (hard timeouts instead).
- **Budget:** 30 generations × 20 candidates per arm = **600 proposals/arm**.
  Proposer: Qwen2.5-Coder-32B bf16 via vLLM continuous batching on A100
  (~4,000–8,900 candidates/hour; early generations ran HF 4-bit fallback at
  ~235/hour before an 80GB VM was allocated).
- **Pre-registered success criterion:** cold Arm A beats best-fit on the
  sealed set with paired bootstrap CI excluding 0 = DISCOVERY; seeded-only
  win = OPTIMIZER ONLY.

**Results (sealed set, excess; lower better):**

| Method | Sealed excess |
|---|---|
| **Arm A cold champion (gen 28)** | **0.0492** |
| Arm B seeded champion (gen 26) | 0.0494 |
| Threshold-fit baseline | 0.0511 |
| Tabular baseline | 0.0516 |
| Arm N best-of-N (200) | 0.0520 |
| Best-fit baseline | 0.0554 |

- Arm A vs best-fit: improvement **+0.0062**, 95% CI **[+0.0051, +0.0073]**,
  win/tie/loss **116/71/13** over 200 sealed instances. ~11% relative
  reduction in excess.
- Arm A first beat best-fit on selection at **generation 1**; champion at
  generation 28. Champion hypothesis (model-written): prioritize bins whose
  remaining capacity is a good fit while considering number of items already
  in each bin for balanced distribution.
- Arm B vs best-fit: +0.0060, CI [+0.0051, +0.0070], W/T/L 109/85/6.
- Arm N vs best-fit: +0.0035, CI [+0.0026, +0.0043].
- Selection champions at gen 30: A 0.0485, B 0.0492 (best-fit selection
  0.0550, threshold 0.0510, tabular 0.0505). Transfer (cap 120): A 0.0510,
  B 0.0510, N 0.0532.
- **Verdict cell output: DISCOVERY — cold arm beats best-fit sealed (CI excl 0).**

### Phase 5 — `algorithm_hunt_phase5.ipynb` (running now)
Independent replication: fresh seeds everywhere (instances, sampling,
bootstrap), identical design otherwise. Launched Dec 10, 2026 evening ET.
Results will be appended here when the sealed verdict lands.

## Known weaknesses (already identified — go beyond these)

1. **Best-of-N control is under-budgeted:** 200 samples vs 600 evolutionary
   proposals. Evolution's added value over plain sampling is unproven at
   equal budget. (Best-of-600 is planned.)
2. **N=1 run.** One cold run proves discovery is possible, not reliable.
   Phase 5 is the first replication; 2–3 more cold seeds are planned.
3. **Contamination / prior knowledge.** Qwen2.5-Coder-32B was trained after
   FunSearch (2023) and EoH (2024). We have *search-level* independence (the
   winning strategy was not in the prompt or seed population), not
   *knowledge-level* independence (the model may recall published
   bin-packing priors). Champion code/ancestry audit vs published
   FunSearch/EoH heuristics is owed.
4. **n=250 vs literature n=5,000.** Our 0.0492 is not directly comparable to
   FunSearch's ~0.0068 at n=5,000. Zero-shot champion eval at n=5,000 is
   planned (CPU-cheap).
5. **Cold vs seeded is a tie** (0.0492 vs 0.0494, diff 0.0002 ≪ CI width).
   The defensible claim is "cold matched seeded without hints," not "cold
   beat seeded."
6. **Baselines may be under-tuned** (tabular sealed 0.0516 loses to
   threshold-fit 0.0511 despite the tabular family containing gap-only rules;
   threshold sweep / count-aware optimizer audit owed).
7. **Distribution was chosen after headroom analysis** (forking path);
   robustness on shifted distributions is only partially tested (cap-120
   transfer done; shape/uniform shifts owed).

## Prior art

- **FunSearch** — Romera-Paredes et al., *Nature* 2023,
  "Mathematical discoveries from program search with large language models."
  https://www.nature.com/articles/s41586-023-06924-0
- **EoH (Evolution of Heuristics)** — Liu et al., ICML 2024. Thought+code
  co-evolution; online bin packing with ~2,000 GPT-3.5 queries, reported
  beating FunSearch's heuristic on several settings.
  https://arxiv.org/abs/2401.02051 · https://github.com/FeiLiu36/EOH
- **ReEvo** — Ye et al., NeurIPS 2024. Verbal reflection in evolutionary
  search; 100–500 evaluations on TSP/CVRP/bin packing.
  https://arxiv.org/abs/2402.01145
- **AlphaEvolve** — DeepMind, 2025. Stronger models + richer feedback +
  evaluation cascades; thousands of samples where FunSearch used millions.
  https://arxiv.org/abs/2506.06031

## Files in this folder

- `DESIGN.md` — original design (Phases 1–2) and rationale.
- `algorithm_hunt.ipynb` — Phase 1 (1.5B proposer).
- `algorithm_hunt_phase2.ipynb` — Phase 2 (clone collapse).
- `algorithm_hunt_phase3.ipynb` — Phase 3 (diversity fixed, quality flat).
- `headroom/REPORT.md` + scripts/results — the headroom analysis.
- `algorithm_hunt_phase4.ipynb` — Phase 4 (discovery result above).
- `algorithm_hunt_phase5.ipynb` — Phase 5 replication (running).
- `algorithm_hunt_restart.ipynb` — intermediate restart variant (historical).
- Run checkpoints (candidate archives, pools, champions, results.json) live in
  Google Drive `MyDrive/algorithm-hunt-phase4/` — not in git. Ask if you need
  the champion code; it is not yet committed here. *(Known gap.)*

## Review questions

1. **Breakthrough or not?** Classify the Phase 4 result: noise / solid
   hobby-scale replication / publishable / field-relevant. What is the
   weakest point in the claim as stated above — and is there a flaw we have
   *not* listed?
2. **Cold matched seeded** — signal or luck? What result in Phase 5 (or
   further replications) would falsify the discovery interpretation? How
   many cold seeds, at what success rate, would convince you?
3. **Next experiments, ranked by information per Colab hour:** replicate
   same config / best-of-600 matched control / champion n=5,000 eval /
   second problem (online graph coloring, max independent set, constructive
   TSP, cap sets) / 7B ablation / 72B proposer / more or fewer samples per
   run / prompt or operator tweaks (reflection, crossover, island count).
   Justify the ranking; name anything we are missing.
4. **Model size:** does the evidence so far say proposer quality or sample
   count is the binding constraint? Would a smaller model with 5× samples,
   or a larger model with fewer, be the better test of the thesis?
5. **Publish?** Now, after replication + matched control, or not at all?
   Where (Show HN, r/LocalLLaMA, r/MachineLearning, LessWrong, arXiv/workshop)
   and what must the write-up include to survive scrutiny? What claim wording
   is defensible today?
