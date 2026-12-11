# Algorithm Hunt — Design

**Notebook:** `algorithm_hunt.ipynb` (Phase 1) · `algorithm_hunt_phase2.ipynb`
(Phase 2, this folder)
**Date:** 2026-12-09 · **Status:** Phase 1 run on Colab Dec 10, 2026 and
stopped early — baseline question answered (see "Phase 1 result" below).
Phase 2 notebook prepared Dec 10, 2026 for a Colab Pro run with a bigger
coder proposer on an explicitly selected premium GPU.
**Lineage:** third sibling in the closed-loop series, after
`../2026-12-09-pokemon-closed-loop/` and `../2026-12-09-sprite-closed-loop/`.
Same design DNA — proposer, external verifier, three arms, per-generation
checkpointing — pointed at the problem where the pattern has its most famous
published result.

## What this is

DeepMind's **FunSearch** (2023) paired an LLM with an automatic evaluator:
the LLM proposes program mutations, the evaluator scores them against ground
truth, and only verified winners breed. It produced a genuinely new result
in mathematics (an improved cap-set construction) and a better online
bin-packing heuristic than the textbook methods. The alphaXiv paper *"By
Their Own Making"* makes the same point from the other side: a loop that
retrains on its own **unverified** output gets more confident, not more
accurate. This experiment runs both halves of that claim on one GPU: a
verified arm, an unverified control arm, and a frozen baseline, all hunting
for a bin-packing heuristic.

## The problem and the scoreboard

**Online bin packing.** Items arrive one at a time and must be placed
immediately into a bin of fixed capacity, never moved. A candidate is a
Python function with a fixed signature:

```python
def score(item, remaining):
    # item: size of the item to place
    # remaining: list of remaining capacities of the open bins
    # return: one float score per open bin (higher = better bin)
```

The harness places each item in the feasible bin with the highest score,
opening a new bin when nothing fits. A candidate's score is the mean
**excess bins over the lower bound** (ceil(total size / capacity)) across
the training instances, plus 0.001 × runtime in seconds. Lower is better.

**Instance suites.** Training: 6 instances, capacity 100, 150 items each,
sizes uniform in [10, 90]. Held-out: 4 instances, capacity 120, 250 items
each, sizes drawn from a Weibull distribution (scale 58, shape 2 — the
OR-library tradition FunSearch drew on). The held-out suite is generated
once, checkpointed to `instances.json`, and **never used for selection** —
only to measure champions and baselines. Beating the baselines *on the
training suite* would prove nothing; the distribution shift is the test.

**Baselines** (implemented directly, measured on both suites at build time):

| Suite | first-fit | best-fit | FFD (offline) |
|---|---|---|---|
| train | 0.0925 | 0.0857 | 0.0359 |
| held-out | 0.0508 | 0.0415 | 0.0047 |

(excess bins over lower bound; lower is better. FFD — first-fit decreasing —
sorts items first, so it sees the future; it is an offline reference, not
part of the success criterion.)

## Success criterion

**Arm A's final champion must sit below both the first-fit (0.0508) and
best-fit (0.0415) held-out lines by a margin larger than the
generation-to-generation wiggle in its own curve.** Anything less — a win on
train only, a win within noise, a win by Arm B — is reported as what it is.
The chart (`chart.png`) is drawn so this verdict is readable at a glance:
three arm curves, two baseline lines, one dashed offline reference.

## Mapping: paper / FunSearch → this experiment

| Paper / FunSearch | Here |
|---|---|
| Proposer LLM | Qwen2.5-Coder-1.5B-Instruct on Colab (4-bit if available, else fp16; fallback Qwen2.5-1.5B-Instruct), prompted with the arm's best programs + scores, temperature sampling |
| Evaluator / ground truth | Deterministic bin-packing evaluator (below) — exact, not learned |
| Programs database / islands | Per-arm breeding pool (max 60); Arm A keeps best 40 + 20 most recent correct |
| Verified loop | **Arm A**: only evaluator-correct programs breed, parents sampled 70% from top 8 by score, else any correct program |
| Unverified self-loop (paper's control) | **Arm B**: every syntactically valid program breeds regardless of correctness or score; parents uniform; pool pruned FIFO |
| Frozen passive model | **Arm C**: the seed heuristic (best-fit in candidate format), re-measured every generation — its flat held-out line is a built-in sanity check |
| Figure 8d analog | `chart.png`: held-out excess vs generation for A/B/C with first-fit and best-fit baseline lines |
| The discovery artifact | Every improved champion saved as a `.py` file under `champions/` — the discovered heuristic *is* the deliverable |

30 generations × 20 candidates per arm by default; both configurable in the
notebook's config cell.

## The evaluator (the verifier)

Candidate code is executed in a restricted namespace: a whitelist of safe
builtins (`abs, min, max, sum, len, range, float, int, bool, list, tuple,
dict, set, enumerate, zip, sorted, reversed, round, pow, isinstance`), and
`import` may only bring in `math`. A SIGALRM hard timeout (default 2 s per
instance) kills runaway code. The harness masks infeasible bins, and the
resulting packing is checked by an independent verifier (every item packed
exactly once; no bin over capacity).

**Hard fail** — no score, cannot breed in Arm A — if the candidate: has a
syntax error, fails to define `score`, errors at load or runtime, exceeds
the timeout, returns a malformed score list (wrong length, NaN), or produces
an invalid packing. "Syntactically valid" for Arm B's acceptance rule means:
parses, loads in the sandbox, and defines a callable `score` — correctness
beyond that is recorded but ignored, by design.

## Checkpoint layout & resume (Colab-failure-proofing)

State root: Google Drive (`MyDrive/algorithm-hunt/`) when mounted, else
local disk with a printed warning.

```
algorithm-hunt/
  results.json            # baselines + per-arm history + completion ledger; ATOMIC rewrite after every arm-generation
  chart.png               # headline figure; redrawn at the end of every driver run
  instances.json          # both suites, generated once, never regenerated
  pool_A.json, pool_B.json
  candidates_A.jsonl, candidates_B.jsonl   # every candidate + score + status, appended per generation
  champions/
    A_gen<g>.py, B_gen<g>.py   # written whenever an arm's champion improves
    A_best.py, B_best.py
```

**Resume:** on startup the driver loads `results.json` and the pools, and
skips every completed arm-generation. A crashed session loses at most the
arm-generation in progress. There is no step that only happens "at the
end": the chart is redrawn from the ledger on disk.

## How to run

1. Upload `algorithm_hunt.ipynb` to Google Colab; set runtime to GPU
   (T4 free tier is fine — the evaluator is CPU-only; only the proposer
   needs the GPU).
2. Run all cells top to bottom. Drive mounts automatically (approve the
   prompt); if declined, it falls back to local disk with a warning.
3. If the session dies: reopen, Run All — it resumes from the ledger.
4. Smoke test first if desired: set `GENERATIONS=3`,
   `CANDIDATES_PER_GEN=4`, `PROPOSER_MODE='stub'` in the config cell.
5. Outputs to inspect: `chart.png`, `results.json`, and
   `champions/A_best.py` — the best heuristic the verified arm found.

No Hugging Face token or secret is needed: both proposer models are public.

## Expected runtime (estimates, not measurements)

The evaluator is seconds per generation (6 instances × 150 items of pure
Python per candidate). The LLM dominates: 20 samples of ≤512 tokens per
arm-generation from a 1.5B model.

- **T4 (free Colab):** ~2–6 min per arm-generation → **~2–6 h** for the full
  30-generation, two-evolving-arm run. **A100: ~1–2.5 h.**
- Realistically spread over several sessions via the checkpoints.

## Local verification (run 2026-12-09 on this VM, no GPU)

Unlike its GPU-bound siblings, this experiment's core is CPU Python, so the
notebook's own code cells were executed end-to-end locally:

- **Evaluator sanity — all passed.** On both suites: FFD beats first-fit;
  best-fit beats or matches first-fit (numbers in the table above). The
  seed heuristic's measured excess equals the best-fit baseline exactly
  (it *is* best-fit). Deliberately broken candidates hard-fail with the
  right reasons: syntax error → `syntax_error`; division by zero →
  `runtime_error`; wrong-shape return → `runtime_error`; missing `score`
  → `no_score_fn`; an infinite loop → killed at the 0.5 s test timeout →
  `timeout`. `verify_packing` directly catches an overfilled bin
  (60 + 60 > 100) and a missing item.
- **Mini end-to-end run — machinery verified.** 3 generations × 4
  candidates, stub proposer, shrunken suites: pools updated per arm rules,
  all checkpoints written (results ledger, pools, 12 logged candidates per
  arm, champion files, chart), Arm C's held-out line perfectly flat
  (0.0446 on the mini held-out suite), and a re-run of the driver skipped
  every completed generation with history unchanged (resume works). On the
  mini suites first-fit and best-fit tie (0.0446) and no stub mutant beat
  the seed in 3 generations — the mini run verifies machinery, not
  discovery; the stub mostly makes monotone-equivalent variants of
  best-fit, which is exactly the limitation the real LLM proposer exists
  to escape.
- **Notebook statics:** `json.tool` clean, `nbformat.validate` clean, all
  11 code cells compile.

## Honest limits

- **The proposer is far weaker than FunSearch's.** FunSearch used a
  much larger code model and millions of samples across a distributed
  system; this is a 1.5B model and ~1,200 candidates per arm. A win here
  would be a real but *narrow* result: one problem, one distribution
  family, toy scale. A loss is also informative — it would locate roughly
  where the pattern stops working as the proposer shrinks.
- **One problem, one shift.** The held-out suite shifts distribution,
  capacity, and item count together; the experiment cannot attribute a
  win (or loss) to any single axis of shift.
- **The runtime penalty is a tie-breaker, not a cost model** (0.001 ×
  seconds); a pathologically slow but correct heuristic is penalized only
  lightly, and the 2 s timeout is the real guard.
- **The sandbox is a seatbelt, not a vault.** Restricted builtins + import
  whitelist + timeout stop accidents and casual escapes; they are not a
  security boundary against adversarial code. Only run candidates from
  the notebook's own proposer.
- **Arm B's champion is measured, not bred-from.** For the chart, Arm B's
  champion is its best *correct* program so far — bookkeeping for
  measurement. Its breeding pool genuinely ignores correctness; if B's
  pool fills with invalid programs and its champion stagnates at the
  seed, that is the control result the design predicts.
- **Stub fallback changes what is measured.** If the LLM fails to load on
  Colab, the notebook falls back to stub mutations *with a printed
  warning*; results from such a run measure the stub and must be reported
  that way.

## Phase 1 result (Colab run, Dec 10, 2026 — stopped early)

Proposer: Qwen2.5-Coder-1.5B-Instruct. The run was stopped before
completion by Cherie's Dec 10 decision ("Take full advantage of pro colab.
Stop and start it the right way") after the baseline question was answered
and Colab session fragility kept eating progress (two kernel deaths; a
silent Drive mount timeout meant generations 3–8 checkpointed only to
local disk and were lost with the session — the numbers below were
observed and reported live, but those generation files no longer exist).

Observed correct-candidate counts (of 20 per arm-generation):

- **Arm A (verified), gens 1–8:** 5, 4, 9, 7, 5, 4, 3, 5 — flat, no
  upward trend.
- **Arm B (unverified), gens 1–7:** 4, 1, 0, 0, 3, 2, 1 — worse, as the
  control design predicts.
- **Champion held-out excess never moved:** 0.0415 (the best-fit seed)
  in every observed generation. No arm beat best-fit; Arm A's champion
  never improved on the seed at all.

**Baseline verdict:** at 1.5B, verified breeding does not get traction on
this problem — the proposer is too weak for the loop to compound. That is
the Phase 1 answer, and it is what Phase 2 is measured against. (Drive
checkpoints for gens 1–2 survive under `MyDrive/algorithm-hunt/`.)

## Phase 2 (Dec 10, 2026 — Cherie's call)

Notebook: `algorithm_hunt_phase2.ipynb`. Changes from Phase 1, and only
these:

- **Proposer: `Qwen/Qwen2.5-Coder-32B-Instruct`** (fallback
  `Qwen/Qwen2.5-Coder-14B-Instruct`). Cherie: "You can still do coder",
  then "Then why not bigger" — with an explicitly selected premium GPU
  and 575 compute units banked, Phase 2 tests the full size leap within
  the same family (1.5B → 32B), a better-controlled comparison than
  switching families. Loaded 4-bit first (~18GB, fits any A100 variant
  and even an L4); bf16 (~64GB) only when the GPU reports ≥70GB total
  memory (80GB A100).
- **Explicit premium GPU selection:** the account (rbparle@gmail.com) is
  Google AI Pro with 575 compute units; Phase 1 accepted Colab's default
  assignment and got bounced A100 → L4 → T4. Phase 2 selects the GPU
  type explicitly (Runtime → Change runtime type → A100/L4).
- **State root:** `MyDrive/algorithm-hunt-phase2/` — separate from Phase
  1 checkpoints, which are not clobbered.
- **Stop-at-closing-code-fence generation:** `_extract_code` discards
  everything after the first complete code block, so generation now stops
  at the closing fence instead of burning tokens past it.
- **Checkpoint-persistence proof cell** immediately after Drive mount:
  writes a nonce probe file into the state root, reads it back, prints
  PASS/FAIL loudly, and **refuses to run in Colab if state is not
  verifiably on Drive** — the direct fix for Phase 1's silent mount
  timeout.

Evaluator, held-out suite, baselines, self-tests, arms, checkpoint/resume
logic, champion saving, and the 30 generations × 20 candidates budget are
unchanged.

## Phase 3 (built Dec 10, 2026 — not yet run)

Notebook: `algorithm_hunt_phase3.ipynb`. Built while Phase 2 was still
running; launch only after Phase 2 finishes (one Colab session at a time).

**Why:** Phase 2's 32B proposer hit 20/20 correct candidates per generation
with the champion stuck at exactly best-fit's held-out excess (0.0415)
through generation 5. Three external opinions were adjudicated Dec 10,
2026; consensus diagnosis is the **monotonicity trap**: any strictly
decreasing function of leftover gap `(remaining - item)` has exactly
best-fit's argmax, so the model kept writing best-fit in different algebra.
Correctness ratcheted; behavioral novelty did not. (All three opinions
wrongly assumed a single training instance; the suite is 6 instances, so
fitness quantization is real but weaker than claimed. Harmonic algorithms
were rejected as worst-case designs that usually lose to best-fit on
i.i.d. average case.)

**Changes, and only these:**

- **Signature `score(item, remaining, capacity)`** for all arms, so
  thresholds expressed as fractions of capacity transfer cap 100 → 120.
  Seed heuristic updated; still exactly best-fit. This breaks strict
  Phase 2 comparability for Arms B and C (noted, accepted).
- **Anti-monotonicity prompt:** explicitly states decreasing functions of
  `(remaining - item)` are mathematically identical to best-fit and will
  be rejected; demands piecewise / dead-zone / exact-fit-bonus /
  target-gap scoring. Four structurally different seed programs
  (dead-zone, target-gap, multi-target, exact-fit/sliver) are shown in
  the prompt and placed in Arm A's initial pool, labeled
  `origin='seed_example:*'` — seeds, not champions.
- **Behavioral dedupe (Arm A):** evaluation records each candidate's
  packing trace (per-instance placement decisions + bin counts) and its
  SHA-1 hash. Candidates whose trace equals best-fit's or an existing
  member of their island are rejected from the breeding pool. Distinct
  behaviors and dedupe rejections logged per generation. Arm B is exempt
  by design (unverified control).
- **Islands (Arm A):** 4 islands, softmax/Boltzmann parent sampling
  within island (`SOFTMAX_T=0.005`), migration every 5 generations
  (best correct of each island copied to the next; migration copies are
  the one sanctioned cross-island trace duplicate). Per-island pool cap
  15 (`POOL_MAX // ISLANDS`), pruned best-half + most-recent-half.
- **Fresh instances:** master seed 20261210 (Phase 1/2: 12345) — same
  distributions/shapes, new draws, so Phase 3 cannot overfit Phase 2's
  suites. Consequence: Phase 3 baselines differ from Phase 2's; measured
  locally at build time — train FF 0.0938 / BF 0.0758 / FFD 0.0332,
  held-out FF 0.0570 / **BF 0.0501** / FFD 0.0047. Success is beating
  Phase 3's own best-fit line, not 0.0415. Held-out exam still never
  used for selection.
- **bitsandbytes install cell first** (`pip install -U
  bitsandbytes>=0.46.1`, Colab-only; no-op locally) — Phase 2's first
  load failed without it and stub generations ran instead.
- **State root:** `MyDrive/algorithm-hunt-phase3/`. Evaluator safety,
  checkpoint/resume, persistence proof, fence-stop generation,
  temperature 0.8 / top_p 0.95 / 512 tokens, 30 gens × 20 candidates:
  unchanged. One robustness fix: the `transformers` import for the
  fence-stopper is now guarded, so local stub mode runs without it.

**Realistic target:** held-out excess **0.02–0.035** (FunSearch's sub-1%
Weibull result was at 5,000+ items; at 250 items one bin ≈ 0.4% excess).

**Local validation (Dec 10, 2026, stub proposer, no GPU):** JSON +
nbformat clean, all 13 code cells compile. Self-tests pass, including
new dedupe ground truth: a monotonic clone (`1/(leftover+1)`) hashes
identically to best-fit; all four example seeds are correct, hash
differently from best-fit, and score worse on train (excess 0.0937–0.1162
vs BF 0.0758) as expected for untuned seeds. Stub mini-run, 6 gens × 20:
Arm A correct 14–18/20 with 5–13 distinct behaviors/gen and 7–12
dedupe rejections/gen (58 total); Arm B 20/20 correct but exactly 1
distinct behavior/gen (stub mutates only the monotone seed — the trap,
demonstrated); migration fired at gen 5 (4 migrants); pool A ended with
38 unique traces among 42 members (4 migration duplicates). Champion
stayed the best-fit seed under stub, as expected. Chart + champion files
written; re-run skipped all 12 completed arm-generations (resume works).
