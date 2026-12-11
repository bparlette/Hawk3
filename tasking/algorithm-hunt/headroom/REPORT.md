# Headroom check — Phase 3 (local, Dec 10 2026)
Code: headroom.py, headroom2.py; raw: results.txt, results2.txt

## Exact setup (from notebook)
- Train (selection): 6 instances x 150 items, uniform randint[10,90], cap 100, seed 20261210
- Held-out (measurement only): 4 x 250 items, Weibull scale58 shape2 rounded, resample outside [1,120], cap 120, seed 20262209
- Excess = mean over instances of (bins-L1)/L1, L1=ceil(sum/cap). RELATIVE fraction: 0.0501 = 5.01%.
- Interface: score(item, remaining_list, capacity) -> list per open bin. FULL ARRAY (not per-bin).
- New bin: only when no feasible open bin; cannot proactively open. Tie: first max (strict >).
- Fitness score = train excess + 0.001*runtime_s. Softmax T=0.005 (Arm A).
- Granularity: 1 bin on 1 of 6 train instances = ~0.0022 excess step.

## Reproduction
Exact seeds: train BF 0.07575, FF 0.09376, FFD 0.03316; held BF 0.05006 (=0.0501), FF 0.05705, FFD 0.00474. Matches reported baselines.

## Fresh 200-instance paired suites
Train-dist: BF 0.08727, FFD 0.04145 (certified OPT=L1 4/200), BF vs L2 0.07386.
Held-dist: BF 0.04512, FFD 0.00506 (certified OPT=L1 94/200), L2=L1.
Offline headroom huge both; online headroom small.

Hand heuristics: dead-zone (all cuts, hard+soft), target-gap, FunSearch-vector, sum-of-squares counts: all much WORSE than BF on both dists (+0.02..+0.066). Notebook example seeds dead_zone/target_gap also far worse on exact suites.
Threshold-fit: worse on train-dist (best thr0.16 +0.00026 CI incl 0), BETTER on held-dist thr0.06: 0.04161 diff -0.00351 CI[-0.00448,-0.00253], 88W/89T/23L. Exact held4 thr0.08: 0.04516 vs BF 0.05006.
Expected-waste W(g): identical to BF (monotonic in gap for these pmfs).

Tabular T[gap_pct] 101p coordinate descent:
- train-dist-trained: train40 -0.00269, fresh train200 +0.00137 (overfit), fresh held200 -0.00091 CI[-0.00170,-0.00014]
- held-dist-trained: fresh held200 -0.00138 CI[-0.00219,-0.00061]; fresh train200 +0.00109
- mixed-trained: fresh held200 -0.00164 CI[-0.00246,-0.00085]; fresh train200 +0.00110; exact train6 -0.00228, exact held4 -0.00243

## Verdict
NOT distribution ceiling on held-out (threshold/tabular beat BF, CI excl 0; FFD/OPT far below).
NOT interface (full array already; FunSearch-vector form tested, worse here).
SEARCH + BENCHMARK-DESIGN problem: (1) selection on only 6 uniform-train instances, coarse 0.0022 steps, ties; (2) train/held distribution mismatch — gains on Weibull held-out (threshold) are penalized on uniform train, so selection actively rejects held-out winners; (3) seeded non-monotonic examples are strongly deleterious, poisoning prompt/pool.
Online headroom is real but small (~0.0015-0.0035 absolute, 3-8% relative), not FunSearch-scale, because n=150-250 and sizes large vs cap.
Phase 4 fixes: select on >=50 instances from held-like (Weibull) distribution + sealed test; continuous tie-breaker; seed threshold-fit; drop dead-zone/target-gap seeds.
