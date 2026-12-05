# -*- coding: utf-8 -*-
"""Advanced analyses for the dual-transition CKD manuscript.
All values read from the user's original GBD 2023 files. Pure standard library.

1) Joinpoint regression: segmented log-linear model with automatic breakpoint
   selection (grid search + BIC), on annual age-standardised attributable DALY
   rates for high BMI (and FPG, SBP) per location, 1990-2023.
2) Frontier analysis: SDI vs age-standardised CKD DALY rate; piecewise-linear
   frontier (envelope) via convex-hull-like lower envelope; effective
   difference (excess burden) per location. n=5 with SDI (Taiwan n/a).
3) Das Gupta decomposition: change in total (all-age) CKD deaths and DALYs,
   1990->2023, into population growth, population ageing, and epidemiological
   change, using age-specific numbers (reverse-engineered age populations).
"""
import csv, os, math, json
from collections import defaultdict

ROOT = r"D:/学习/亚洲5国CKD"
RISK = os.path.join(ROOT, "归因补充", "五国年龄标准化risk.csv")
STD_FILES = [
    os.path.join(ROOT,"主数据-标化","日本全CKD年龄标准化及全年龄cause.csv"),
    os.path.join(ROOT,"主数据-标化","乌兹别克斯坦全CKD年龄标化及全年龄cause.csv"),
    os.path.join(ROOT,"主数据-标化","印度尼西亚全CKD年龄变化及全年龄cause.csv"),
    os.path.join(ROOT,"主数据-标化","印度全CKD年龄标准化及全年龄cause.csv"),
    os.path.join(ROOT,"主数据-标化","中国及台湾 全CKD-年龄标准化及全年龄-cause.csv"),
]
AGE_FILES = [
    os.path.join(ROOT,"主数据-年龄分组","中国及台湾CKD-年龄组-cause.csv"),
    os.path.join(ROOT,"主数据-年龄分组","印度和乌兹别克斯坦CKD年龄分组cause.csv"),
    os.path.join(ROOT,"主数据-年龄分组","日本和印度尼西亚CKD年龄组cause.csv"),
]
SDI = {"Japan":(0.795726064,0.875884075),"China":(0.465309258,0.727553274),
       "Indonesia":(0.460320628,0.665731524),"Uzbekistan":(0.509085108,0.632090937),
       "India":(0.341586052,0.606982048)}
LOCS=["Japan","Taiwan","China","Indonesia","Uzbekistan","India"]

def fnum(s):
    try: return float(s)
    except: return None

def read_rows(path):
    with open(path,encoding="utf-8-sig",errors="replace") as fh:
        for row in csv.DictReader(fh):
            yield row

# ------------------------------------------------------------------ Joinpoint
def get_risk_series():
    # (loc,rei,year) -> rate  [age-standardized, Both sexes, DALYs, Rate]
    d=defaultdict(dict)
    for row in read_rows(RISK):
        if (row["age_name"]=="Age-standardized" and row["sex_name"]=="Both"
            and row["measure_name"].startswith("DALY")):
            v=fnum(row["val"])
            if v is None: continue
            d[(row["location_name"],row["rei_name"])][int(row["year"])]=v
    return d

def linfit(xs,ys):
    n=len(xs)
    if n<2: return None
    mx=sum(xs)/n; my=sum(ys)/n
    sxx=sum((x-mx)**2 for x in xs)
    if sxx==0: return None
    b=sum((xs[i]-mx)*(ys[i]-my) for i in range(n))/sxx
    a=my-b*mx
    sse=sum((ys[i]-(a+b*xs[i]))**2 for i in range(n))
    return a,b,sse

def joinpoint(series, max_k=2, min_seg=5):
    """Grid search up to max_k joinpoints on log(y) vs year; choose by BIC."""
    years=sorted(series)
    ys=[math.log(series[y]) for y in years]
    N=len(years)
    best=None
    for k in range(0,max_k+1):
        # positions of breakpoints (indices between segments)
        from itertools import combinations
        cuts=list(range(min_seg,N-min_seg+1)) if k>=1 else []
        cand=combinations(range(min_seg,N-min_seg+1),k) if k>=1 else [()]
        for cps in cand:
            bounds=[0]+list(cps)+[N]
            sse=0; segs=[]; ok=True
            for s in range(len(bounds)-1):
                lo,hi=bounds[s],bounds[s+1]
                if hi-lo<2: ok=False; break
                fit=linfit(years[lo:hi],ys[lo:hi])
                if fit is None: ok=False; break
                a,b,sg=fit; sse+=sg
                segs.append((years[lo],years[hi-1],100*(math.exp(b)-1),lo,hi))
            if not ok: continue
            # BIC: n*ln(SSE/n) + p*ln(n), p = 2*(k+1)+k breakpoints
            if sse<=0: bic=-1e9
            else: bic=N*math.log(sse/N)+(2*(k+1)+k)*math.log(N)
            if best is None or bic<best["bic"]:
                best={"k":k,"bps":[years[c-1] for c in cps],"bic":bic,"sse":sse,"segs":segs}
    return best

def joinpoint_all():
    d=get_risk_series()
    out={}
    for loc in LOCS:
        out[loc]={}
        for rei in ["High body-mass index","High fasting plasma glucose","High systolic blood pressure"]:
            s=d.get((loc,rei),{})
            if len(s)<10: 
                out[loc][rei]={"error":"insufficient data","n":len(s)}; continue
            jp=joinpoint(s)
            out[loc][rei]={
                "n":len(s),"first":min(s),"last":max(s),
                "k":jp["k"],"breakpoints":jp["bps"],"bic":round(jp["bic"],2),
                "segments":[{"from":a,"to":b,"APC":round(apc,2)} for a,b,apc,_,_ in jp["segs"]]
            }
    return out

# ------------------------------------------------------------------ Frontier
def get_asdr():
    # (loc,year) -> age-standardised CKD DALY Rate (Both sexes, total CKD cause)
    d=defaultdict(dict)
    for fp in STD_FILES:
        for row in read_rows(fp):
            if (row["age_name"]=="Age-standardized" and row["sex_name"]=="Both"
                and row["cause_name"]=="Chronic kidney disease"
                and row["measure_name"].startswith("DALY")
                and row["metric_name"]=="Rate"):
                v=fnum(row["val"])
                if v is not None:
                    d[(row["location_name"],int(row["year"]))]=v
    return d

def frontier_analysis():
    asdr=get_asdr()
    pts=[]
    for loc,(s0,s1) in SDI.items():
        if (loc,2023) in asdr:
            pts.append((s1,asdr[(loc,2023)],loc))
    pts.sort()
    # Lower convex hull = "minimum achievable burden" frontier (data envelopment).
    # Build lower hull over (SDI, ASDR) points.
    def cross(o,a,b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0:
            lower.pop()
        lower.append(p)
    def pred_on_hull(s):
        for i in range(len(lower)-1):
            x0,y0,_=lower[i]; x1,y1,_=lower[i+1]
            if x0<=s<=x1:
                if x1==x0: return min(y0,y1)
                return y0+(y1-y0)*(s-x0)/(x1-x0)
        if s<lower[0][0]: return lower[0][1]
        return lower[-1][1]
    res=[]
    for s,y,loc in pts:
        pred=pred_on_hull(s)
        res.append({"loc":loc,"sdi":round(s,3),"asdr":round(y,2),
                    "frontier_pred":round(pred,2),"effective_diff":round(y-pred,2)})
    hull=[(round(x,3),round(y,2),l) for x,y,l in lower]
    b=None; a=None
    if len(lower)>=2:
        b=round((lower[-1][1]-lower[0][1])/(lower[-1][0]-lower[0][0]),2) if lower[-1][0]!=lower[0][0] else None
    return {"hull":hull,"slope":b,"points":res,
            "note":"Lower convex-hull frontier of minimum achievable ASDR given SDI (exploratory, n=5, DEA-style). Effective difference = observed minus frontier ASDR; positive = excess burden beyond best practice."}

# ------------------------------------------------------------------ Das Gupta
def get_age_numbers():
    # (loc,measure,year,age) -> Number  ; and Rate
    num=defaultdict(dict); rate=defaultdict(dict)
    for fp in AGE_FILES:
        for row in read_rows(fp):
            loc=row["location_name"]
            if loc not in ["China","Taiwan","India","Uzbekistan","Japan","Indonesia"]: continue
            meas="Deaths" if row["measure_name"]=="Deaths" else ("DALYs" if row["measure_name"].startswith("DALY") else None)
            if meas is None or row["sex_name"]!="Both": continue
            if row["cause_name"]!="Chronic kidney disease": continue
            age=row["age_name"]; yr=int(row["year"])
            nv=fnum(row["val"])
            if nv is None: continue
            if row["metric_name"]=="Number": num[(loc,meas,yr)][age]=nv
            elif row["metric_name"]=="Rate": rate[(loc,meas,yr)][age]=nv
    return num,rate

def dasgupta(num,rate,loc,meas):
    n0=num.get((loc,meas,1990),{}); n1=num.get((loc,meas,2023),{})
    r0=rate.get((loc,meas,1990),{}); r1=rate.get((loc,meas,2023),{})
    ages=sorted(set(a for a in set(n0)&set(n1)&set(r0)&set(r1)))
    if not ages: return None
    # reverse-engineer age-specific population from Number and Rate(per 100k)
    def pop_at(yr,nn,rr):
        p={}
        for a in ages:
            if a in nn and a in rr and rr[a]>0:
                p[a]=nn[a]/(rr[a]/100000.0)
        return p
    P0=pop_at(1990,n0,r0); P1=pop_at(2023,n1,r1)
    common=sorted(set(P0)&set(P1))
    if not common: return None
    T0=sum(P0.values()); T1=sum(P1.values())
    A0={a:P0[a]/T0 for a in common}; A1={a:P1[a]/T1 for a in common}
    # Rates are per 100,000; convert to proportions so that P_a * prop_a = Number_a
    R0={a:r0[a]/100000.0 for a in common}; R1={a:r1[a]/100000.0 for a in common}
    B0=sum(n0[a] for a in common); B1=sum(n1[a] for a in common)
    # Exact three-factor Das Gupta decomposition: the effect of each factor
    # is the average marginal contribution over all 3! = 6 substitution
    # orders. This partitions B1-B0 exactly (the earlier midpoint
    # approximation left a residual of up to 15% for China).
    def B(sP,sA,sR):
        P=T0 if sP==0 else T1
        A=A0 if sA==0 else A1
        R=R0 if sR==0 else R1
        return sum(P*A[a]*R[a] for a in common)
    from itertools import permutations
    eff={'P':0.0,'A':0.0,'R':0.0}; sel={'P':0,'A':1,'R':2}
    for order in permutations(('P','A','R')):
        state=[0,0,0]; prev=B(0,0,0)
        for f in order:
            j=sel[f]; state[j]=1
            cur=B(state[0],state[1],state[2])
            eff[f]+=(cur-prev); prev=cur
    for f in eff: eff[f]/=6.0
    dpop,dage,dep=eff['P'],eff['A'],eff['R']
    tot=B1-B0
    return {"loc":loc,"measure":meas,"B1990":round(B0,0),"B2023":round(B1,0),
            "delta":round(tot,0),"pop_growth":round(dpop,0),"pop_ageing":round(dage,0),
            "epidemiological":round(dep,0),
            "pct_pop":round(100*dpop/tot,1) if tot else None,
            "pct_age":round(100*dage/tot,1) if tot else None,
            "pct_epi":round(100*dep/tot,1) if tot else None,
            "n_ages":len(common)}

def dasgupta_all():
    num,rate=get_age_numbers()
    out={}
    for loc in LOCS:
        out[loc]={}
        for meas in ["Deaths","DALYs"]:
            r=dasgupta(num,rate,loc,meas)
            out[loc][meas]=r if r else {"error":"no matched age data"}
    return out

# ------------------------------------------------------------------ run
if __name__=="__main__":
    print("Running Joinpoint..."); jp=joinpoint_all()
    print("Running Frontier..."); fr=frontier_analysis()
    print("Running Das Gupta..."); dg=dasgupta_all()
    result={"joinpoint":jp,"frontier":fr,"dasgupta":dg}
    with open("advanced_result.json","w",encoding="utf-8") as f:
        json.dump(result,f,indent=1,ensure_ascii=False)
    # text report
    with open("advanced_output.txt","w",encoding="utf-8") as f:
        f.write("===== JOINPOINT (high BMI, age-standardised attributable DALY Rate) =====\n")
        for loc in LOCS:
            for rei in ["High body-mass index","High fasting plasma glucose","High systolic blood pressure"]:
                d=jp[loc][rei]
                if "error" in d: f.write(f"{loc:12s} {rei:32s} ERR {d}\n"); continue
                f.write(f"{loc:12s} {rei:32s} k={d['k']} bp={d['breakpoints']} segs="+
                        "; ".join(f"{s['from']}-{s['to']}:{s['APC']:+.1f}%" for s in d["segments"])+"\n")
        f.write("\n===== FRONTIER (SDI vs age-standardised CKD DALY Rate, 2023) =====\n")
        f.write(f"frontier hull (SDI,ASDR,loc)={fr['hull']}\n")
        for p in fr["points"]:
            f.write(f"  {p['loc']:12s} SDI={p['sdi']:.3f} ASDR={p['asdr']:.1f} pred={p['frontier_pred']:.1f} eff.diff={p['effective_diff']:+.1f}\n")
        f.write("\n===== DAS GUPTA (1990->2023, age-standardised-pop reconstruction) =====\n")
        for loc in LOCS:
            for meas in ["Deaths","DALYs"]:
                d=dg[loc][meas]
                if "error" in d: f.write(f"{loc:12s} {meas:6s} ERR {d}\n"); continue
                f.write(f"{loc:12s} {meas:6s} {d['B1990']:.0f}->{d['B2023']:.0f} Δ={d['delta']:.0f} "
                        f"| pop {d['pop_growth']:.0f} ({d['pct_pop']}%) ageing {d['pop_ageing']:.0f} ({d['pct_age']}%) "
                        f"epi {d['epidemiological']:.0f} ({d['pct_epi']}%) [n_ages={d['n_ages']}]\n")
    print("DONE -> advanced_result.json, advanced_output.txt")
