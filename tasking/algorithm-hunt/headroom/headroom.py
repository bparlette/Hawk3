import random, math, json, itertools, statistics
from multiprocessing import Pool

MASTER=20261210
def gen_train(n,seed):
    rng=random.Random(seed)
    return [([rng.randint(10,90) for _ in range(150)],100) for _ in range(n)]
def gen_held(n,seed):
    rng=random.Random(seed); out=[]
    for _ in range(n):
        items=[]
        while len(items)<250:
            s=int(round(rng.weibullvariate(58.0,2.0)))
            if 1<=s<=120: items.append(s)
        out.append((items,120))
    return out

def lb1(items,cap): return -(-sum(items)//cap)
def lb2(items,cap):
    # Martello-Toth L2 (alpha=cap/2 variant, standard form)
    big=[x for x in items if x>cap/2]
    med=[x for x in items if cap/3 < x <= cap/2]  # not used in simple L2 below
    # L2: bins for >C/2 plus ceil(max(0, sum_{C/3<x<=C/2}... )) -- use known simple bound:
    # count >C/2 each own bin; remaining volume bound
    rem_vol=sum(x for x in items if x<=cap/2)
    free=sum(cap-x for x in big)
    extra=max(0, math.ceil((rem_vol-free)/cap)) if rem_vol>free else 0
    return max(lb1(items,cap), len(big)+extra)

def pack(items,cap,score_fn):
    """score_fn(item, remaining_list, cap)->list scores; feasible argmax, tie=first; new bin only if none feasible"""
    rem=[]
    for item in items:
        best=-1; bests=None
        if rem:
            scores=score_fn(item,rem,cap)
            for i,s in enumerate(scores):
                if rem[i]>=item and (bests is None or s>bests):
                    bests=s; best=i
        if best<0: rem.append(cap-item)
        else: rem[best]-=item
    return len(rem), rem

def pack_rule(items,cap,choose):
    rem=[]
    for item in items:
        j=choose(item,rem,cap) if rem else -1
        if j<0: rem.append(cap-item)
        else: rem[j]-=item
    return len(rem), rem

def excess_list(instances, fn, mode='score'):
    out=[]
    for items,cap in instances:
        B,rem = pack(items,cap,fn) if mode=='score' else pack_rule(items,cap,fn)
        L=lb1(items,cap)
        out.append((B-L)/L)
    return out

def summarize(name, ex, base=None):
    m=sum(ex)/len(ex)
    s=f"{name:38s} mean={m:.5f}"
    if base is not None:
        d=[a-b for a,b in zip(ex,base)]
        md=sum(d)/len(d)
        # paired bootstrap
        rng=random.Random(42); boots=[]
        n=len(d)
        for _ in range(2000):
            boots.append(sum(d[rng.randrange(n)] for _ in range(n))/n)
        boots.sort()
        s+=f"  diff_vs_BF={md:+.5f} 95%CI[{boots[50]:+.5f},{boots[1949]:+.5f}] wins={sum(1 for x in d if x<0)}/{n} ties={sum(1 for x in d if x==0)} losses={sum(1 for x in d if x>0)}"
    print(s, flush=True)
    return m

# heuristics as score fns
def bf(item,rem,cap): return [-(r-item) for r in rem]
def ff(item,rem,cap): return [-i for i in range(len(rem))]
def wf(item,rem,cap): return [(r-item) for r in rem]

def make_deadzone(cut_frac):
    def f(item,rem,cap):
        out=[]
        for r in rem:
            gap=r-item
            if gap==0: out.append(1e6)
            elif 0<gap<cut_frac*cap: out.append(-1e4-gap)
            else: out.append(-gap)
        return out
    return f
def make_deadzone_soft(cut_frac,pen):
    def f(item,rem,cap):
        out=[]
        for r in rem:
            gap=r-item
            s=-gap/cap
            if gap==0: s+=2
            elif 0<gap<cut_frac*cap: s-=pen
            out.append(s)
        return out
    return f
def make_threshold(thr):
    def f(item,rem,cap):
        out=[]
        for r in rem:
            gap=(r-item)/cap
            if gap<0: out.append(-1e9)
            elif gap<=thr: out.append(10-gap)
            else: out.append(-abs(gap-0.25))
        return out
    return f
def make_smallgap(pen,cut=0.15):
    def f(item,rem,cap):
        out=[]
        for r in rem:
            gap=(r-item)/cap
            if gap<0: out.append(-1e9)
            elif gap<0.03: out.append(100-gap)
            else: out.append(-gap+pen*min(gap,cut))
        return out
    return f
def funsearch(item,rem,cap):
    x=item/cap; scores=[]; feas=[r for r in rem if r>=item]
    if not feas: return [-1e9]*len(rem)
    best_r=min(feas)
    for r in rem:
        if r<item: scores.append(-1e18); continue
        b=r/cap
        v=1000.0-b*(b-x)
        if r==best_r:
            v=v*x-((b-x)**4)
        scores.append(v)
    return scores
def target_gap(item,rem,cap):
    return [-abs((r-item)-0.22*cap)/cap + (1.5 if r==item else 0) for r in rem]

def sos_choose(item,rem,cap):
    # sum-of-squares: minimize sum over bins of N(gap)^2 after placement (Falkenauer-style counts)
    from collections import Counter
    cnt=Counter(rem)
    best=-1; bestv=None
    for i,r in enumerate(rem):
        if r<item: continue
        # delta in sum N^2: removing one r, adding one r-item
        d=-(2*cnt[r]-1)+(2*cnt[r-item]+1 if r-item!=r else 0)
        # tie-break best-fit
        key=(d, r-item)
        if bestv is None or key<bestv: bestv=key; best=i
    return best

def ffd_excess(instances):
    out=[]; cert1=0; cert2=0
    for items,cap in instances:
        rem=[]
        for item in sorted(items,reverse=True):
            placed=False
            for i,r in enumerate(rem):
                if r>=item: rem[i]-=item; placed=True; break
            if not placed: rem.append(cap-item)
        B=len(rem); L=lb1(items,cap); L2=lb2(items,cap)
        out.append((B-L)/L)
        if B==L: cert1+=1
        if B==L2: cert2+=1
    return out,cert1,cert2

# ---- tabular ----
TRAIN_TAB=None
def tabular_eval(args):
    T,instances=args
    tot=0.0; tau=0.0
    for items,cap in instances:
        rem=[]
        for item in items:
            best=-1; bests=None
            for i,r in enumerate(rem):
                if r>=item:
                    gap_pct=int(round((r-item)*100/cap))
                    s=T[gap_pct]
                    if bests is None or s>bests: bests=s; best=i
            if best<0: rem.append(cap-item)
            else: rem[best]-=item
        B=len(rem); L=lb1(items,cap)
        tot+=(B-L)/L
        fills=[(cap-r)/cap for r in rem]
        tau+=1-sum(f*f for f in fills)/B
    M=len(instances)
    eps=0.5/(M*200)  # << one-bin delta
    return tot/M + eps*(tau/M), tot/M

def main():
    exact_train=gen_train(6,MASTER)
    exact_held=gen_held(4,MASTER+999)
    print("=== EXACT REPRODUCTION (notebook seeds) ===")
    for name,inst in [('train 6x150 U[10,90] cap100',exact_train),('heldout 4x250 Weibull(58,2) cap120',exact_held)]:
        print(name)
        bf_ex=excess_list(inst,bf)
        summarize('  best_fit',bf_ex)
        summarize('  first_fit',excess_list(inst,ff),bf_ex)
        ffd,c1,c2=ffd_excess(inst)
        summarize('  FFD offline',ffd,bf_ex)
        print(f"    FFD certified OPT=L1: {c1}/{len(inst)}  OPT=L2: {c2}/{len(inst)}")
        for items,cap in inst:
            B,_=pack(items,cap,bf); print(f"    inst n={len(items)} cap={cap} sum={sum(items)} L1={lb1(items,cap)} L2={lb2(items,cap)} BFbins={B}")

    print("\n=== FRESH LARGE SUITES (paired) ===")
    fresh_train=gen_train(200,777001)
    fresh_held=gen_held(200,777002)
    results={}
    for suite,inst in [('TRAIN-DIST fresh 200',fresh_train),('HELDOUT-DIST fresh 200',fresh_held)]:
        print(f"\n-- {suite} --")
        bf_ex=excess_list(inst,bf); results[suite]={'best_fit':bf_ex}
        summarize('best_fit',bf_ex)
        summarize('first_fit',excess_list(inst,ff),bf_ex)
        summarize('worst_fit',excess_list(inst,wf),bf_ex)
        ffd,c1,c2=ffd_excess(inst); summarize('FFD offline',ffd,bf_ex)
        print(f"  FFD certified OPT=L1 {c1}/200, OPT=L2 {c2}/200")
        # L2 excess of BF (tighter bound)
        l2ex=[]
        for items,cap in inst:
            B,_=pack(items,cap,bf); L=lb2(items,cap); l2ex.append((B-L)/L)
        summarize('best_fit vs L2 bound',l2ex)
        for cut in [0.10,0.15,0.20,0.25]:
            summarize(f'deadzone_hard cut={cut}',excess_list(inst,make_deadzone(cut)),bf_ex)
        for cut,pen in [(0.12,0.8),(0.08,1.2),(0.15,0.5),(0.20,0.5)]:
            summarize(f'deadzone_soft cut={cut} pen={pen}',excess_list(inst,make_deadzone_soft(cut,pen)),bf_ex)
        for thr in [0.02,0.04,0.06,0.08,0.12,0.16,0.20]:
            summarize(f'threshold_fit thr={thr}',excess_list(inst,make_threshold(thr)),bf_ex)
        for pen in [0.2,0.5,1.0]:
            summarize(f'smallgap pen={pen}',excess_list(inst,make_smallgap(pen)),bf_ex)
        summarize('funsearch_vector',excess_list(inst,funsearch),bf_ex)
        summarize('target_gap 0.22',excess_list(inst,target_gap),bf_ex)
        summarize('sum_of_squares_counts',excess_list(inst,sos_choose,mode='rule'),bf_ex)

    print("\n=== TABULAR CEILING T[gap_pct] 101 params ===")
    tab_train=gen_train(40,555001)   # coordinate descent train (train-dist)
    tab_held_train=gen_train(200,555002)
    T=[-g/100.0 for g in range(101)]  # best-fit init
    base_loss,base_ex=tabular_eval((T,tab_train))
    print(f"init(=BF) tab_train loss={base_loss:.6f} excess={base_ex:.5f}")
    cur_loss=base_loss
    with Pool(4) as pool:
        for delta in [0.10,0.05,0.02]:
            for pass_i in range(2):
                improved=0
                # evaluate all single-param +/- moves in parallel, take best per param sequentially-ish:
                # do greedy sweeps in chunks: compute candidates, apply improving moves one param at a time rechecking best
                cands=[]
                for g in range(101):
                    for sgn in (+1,-1):
                        T2=list(T); T2[g]+=sgn*delta; cands.append((g,sgn,T2))
                losses=pool.map(tabular_eval,[(c[2],tab_train) for c in cands])
                # apply best move only, repeat would be slow; instead apply all moves that individually improve, then verify
                T_new=list(T); applied=0
                best_per={}
                for (g,sgn,T2),(loss,ex) in zip(cands,losses):
                    if g not in best_per or loss<best_per[g][0]: best_per[g]=(loss,sgn)
                for g,(loss,sgn) in best_per.items():
                    if loss<cur_loss-1e-12:
                        T_new[g]+=sgn*delta; applied+=1
                new_loss,new_ex=tabular_eval((T_new,tab_train))
                print(f"delta={delta} pass={pass_i} individually-improving={applied} joint loss {cur_loss:.6f}->{new_loss:.6f} excess={new_ex:.5f}",flush=True)
                if new_loss<cur_loss-1e-12:
                    T=T_new; cur_loss=new_loss; improved=applied
                else:
                    # fall back: single best move
                    bi=min(range(len(cands)),key=lambda i:losses[i][0])
                    if losses[bi][0]<cur_loss-1e-12:
                        T=cands[bi][2]; cur_loss=losses[bi][0]
                        print(f"  applied single best move g={cands[bi][0]} sgn={cands[bi][1]} loss={cur_loss:.6f}")
                    else:
                        print("  no improving move"); break
    print("T=", [round(x,3) for x in T])
    def tab_score(item,rem,cap,T=T):
        return [T[int(round((r-item)*100/cap))] if r>=item else -1e18 for r in rem]
    for suite,inst in [('tab train 40',tab_train),('fresh train-dist 200 (555002)',tab_held_train),
                       ('fresh train-dist 200 (777001)',fresh_train),('fresh heldout-dist 200',fresh_held),
                       ('exact train 6',exact_train),('exact heldout 4',exact_held)]:
        bf_ex=excess_list(inst,bf)
        summarize(f'tabular on {suite}',excess_list(inst,tab_score),bf_ex)
    json.dump({'T':T},open('tabular_T.json','w'))

if __name__=='__main__':
    main()
