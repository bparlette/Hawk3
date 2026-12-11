import sys; sys.path.insert(0,'.')
from headroom import *
from multiprocessing import Pool
import json

exact_train=gen_train(6,MASTER); exact_held=gen_held(4,MASTER+999)
fresh_train=gen_train(200,777001); fresh_held=gen_held(200,777002)

print("=== notebook EXAMPLE_SEEDS + threshold on EXACT suites ===")
seeds={
 'dead_zone_seed': make_deadzone_soft(0.12,0.8),
 'target_gap_seed': target_gap,
 'threshold0.06': make_threshold(0.06),
 'threshold0.08': make_threshold(0.08),
}
for suite,inst in [('exact train6',exact_train),('exact held4',exact_held)]:
    bf_ex=excess_list(inst,bf); print(suite, 'BF', round(sum(bf_ex)/len(bf_ex),5))
    for n,f in seeds.items(): summarize(' '+n, excess_list(inst,f), bf_ex)

# Expected-waste potential W(g) per distribution (discrete pmf estimated analytically)
def pmf_train(cap): # U[10,90] scaled? items absolute, cap100; for cap120 same items? use frac approx
    return {s:1/81 for s in range(10,91)}
def pmf_held(cap):
    # Weibull scale58 shape2, rounded, conditioned 1..120
    import math
    def cdf(x): return 1-math.exp(-(x/58)**2)
    p={}
    for s in range(1,121):
        p[s]=cdf(s+0.5)-cdf(s-0.5)
    z=sum(p.values()); return {s:v/z for s,v in p.items()}
def make_W(pmf,cap):
    # W(g) for g=0..cap: expected final waste; recursion W(g)= P(no fit)*g + sum_{s<=g} p(s)W(g-s) /? 
    # Standard: items arrive iid; bin eventually gets item s<=g with prob proportional... use: W(g)= [sum_{s<=g} p(s)W(g-s) + P(s>g)*g ]  (one-step approx, iterated)
    W=[0.0]*(cap+1)
    for g in range(cap+1):
        if g==0: W[g]=0; continue
        tot=0.0; pfit=0.0
        for s,pr in pmf.items():
            if s<=g: tot+=pr*W[g-s]; pfit+=pr
        W[g]=tot+(1-pfit)*g
    return W
for suite,inst,pmf in [('train-dist',fresh_train,pmf_train(100)),('held-dist',fresh_held,pmf_held(120))]:
    cap=inst[0][1]; W=make_W(pmf,cap)
    def f(item,rem,cap,W=W):
        return [-(W[r-item]-W[r]) if r>=item else -1e18 for r in rem]
    bf_ex=excess_list(inst,bf)
    summarize(f'expected_waste_W {suite}', excess_list(inst,f), bf_ex)

print("\n=== TABULAR trained on HELDOUT-DIST (ceiling there) ===")
def run_tabular(tab_train,label):
    T=[-g/100.0 for g in range(101)]
    cur,_=tabular_eval((T,tab_train)); print(label,'init loss',round(cur,6))
    with Pool(4) as pool:
        for delta in [0.10,0.05,0.02]:
            for p in range(2):
                cands=[]
                for g in range(101):
                    for sgn in (+1,-1):
                        T2=list(T); T2[g]+=sgn*delta; cands.append((g,sgn,T2))
                losses=pool.map(tabular_eval,[(c[2],tab_train) for c in cands])
                best={}
                for (g,sgn,T2),(loss,ex) in zip(cands,losses):
                    if g not in best or loss<best[g][0]: best[g]=(loss,sgn)
                Tn=list(T); applied=0
                for g,(loss,sgn) in best.items():
                    if loss<cur-1e-12: Tn[g]+=sgn*delta; applied+=1
                nl,ne=tabular_eval((Tn,tab_train))
                print(f' delta={delta} pass={p} applied={applied} loss {cur:.6f}->{nl:.6f} ex={ne:.5f}',flush=True)
                if nl<cur-1e-12: T,cur=Tn,nl
                else:
                    bi=min(range(len(cands)),key=lambda i:losses[i][0])
                    if losses[bi][0]<cur-1e-12: T,cur=cands[bi][2],losses[bi][0]
                    else: break
    return T

T_held=run_tabular(gen_held(40,555003),'held-dist tab')
def mk(T): return lambda item,rem,cap: [T[int(round((r-item)*100/cap))] if r>=item else -1e18 for r in rem]
for suite,inst in [('fresh held200',fresh_held),('fresh train200',fresh_train),('exact held4',exact_held),('exact train6',exact_train)]:
    summarize(f'tabular(held-trained) {suite}', excess_list(inst,mk(T_held)), excess_list(inst,bf))
json.dump({'T_held':T_held},open('tabular_T_held.json','w'))

print("\n=== TABULAR trained MIXED 20 train-dist + 20 held-dist ===")
T_mix=run_tabular(gen_train(20,555004)+gen_held(20,555005),'mixed tab')
for suite,inst in [('fresh held200',fresh_held),('fresh train200',fresh_train),('exact held4',exact_held),('exact train6',exact_train)]:
    summarize(f'tabular(mixed) {suite}', excess_list(inst,mk(T_mix)), excess_list(inst,bf))
json.dump({'T_mix':T_mix},open('tabular_T_mix.json','w'))
