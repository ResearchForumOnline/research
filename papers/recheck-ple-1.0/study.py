"""Tabulate the public Recheck observation ledger. Standard library only.

Usage: python study.py  (beside observations.csv and public-tasks.csv)
This file does not contain prompts or run any models. The primary rows are
selected by protocol and attempt order, never by score. A missing token count
is treated as unknown except cache, which the kit omits when it is zero.
"""
import csv, json, math, sys, statistics
from collections import Counter, defaultdict
from pathlib import Path

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def num(x, convert=int):
    return None if x in ("",None,"None","NA") else convert(x)
def classification(r):
    if r is None or not r["measured"]:return "Unmeasured"
    if r["run_artifact"]!="ok":return "No usable submission"
    return "Usable, zero credit" if not r["dev_score"] else "Positive credit"
def summarize(rows):
    known=[r for r in rows if r and r["measured"]]
    good=[r for r in known if r["run_artifact"]=="ok"]
    earned=math.fsum(r["dev_score"] for r in good)
    assert all(0<=r["dev_score"]<=1 for r in known)
    assert all(r["dev_score"]==0 or r in good for r in known)
    def statistics_for(k):
        v=[r[k] for r in known if r[k] is not None and r[k]>=0]
        return dict(n=len(v),total=sum(v),median=statistics.median(v) if v else None,
                    low=min(v,default=None),high=max(v,default=None))
    return dict(tasks=len(rows),measured=len(known),usable=len(good),
                files=sum(r["file_count"]>0 for r in known),
                messages=sum(r["final_bytes"]>0 for r in known),
                partial=sum(r["provisional"] for r in known),
                score_sum=earned,zero_filled=earned/len(rows) if rows else None,
                conditional_mean=earned/len(good) if good else None,
                status=dict(Counter(classification(r) for r in rows)),
                metrics={k:statistics_for(k) for k in
                   ("agent_seconds","input","cache","new_input","output","bash","read","write_edit","solve_calls","model_errors","pip_installs")})
def load(base):
    public=read(base/"public-tasks.csv")
    meta={r["Official task ID"]:r for r in public}
    assert len(public)==len(meta)==29
    assert Counter(r["Scoring"] for r in public)=={"checks":12,"rubric":14,"checks-judge":3}
    rows=read(base/"observations.csv")
    seen=set()
    for r in rows:
        assert r["task"] in meta
        for k in ["version","controller_seconds","attempt","measured","input","cache","output","bash","read","write_edit","model_errors","solve_calls","review_calls","pip_installs","final_bytes","file_count","file_bytes","provisional"]:
            r[k]=num(r[k])
        for k in ["agent_seconds","dev_score"]:r[k]=num(r[k],float)
        key=r["series"],r["task"],r["attempt"]
        assert key not in seen
        seen.add(key)
        if r["input"] is not None:
            r["cache"]=r["cache"] or 0
            assert 0<=r["cache"]<=r["input"]
        r["new_input"]=None if r["input"] is None else r["input"]-r["cache"]
        assert r["measured"] in (0,1)
        if r["measured"]:assert r["dev_score"] is not None
        r["outcome"]=classification(r)
    rows.sort(key=lambda x:x["attempt"])
    # One first measurement for each model and task. A later measured retry
    # never replaces an earlier measured zero in the primary series.
    primary={}
    for r in rows:
        if r["measured"]:primary.setdefault((r["series"],r["task"]),r)
    first={t:primary.get(("qwen",t)) for t in meta}
    # Preserve missingness when the kit never returned a score. The
    # latest actual trial represents that task in the 29-row task view.
    for r in reversed(rows):
        if r["series"]=="qwen" and first[r["task"]] is None:
            first[r["task"]]=r
    paired=["fire-test-validation-memo","data-hall-mep-routing","wind-diaphragm-shear"]
    assert {r["task"] for r in rows if r["series"]=="gemma"}<=set(paired)
    second={t:primary.get(("gemma",t)) for t in paired}
    return meta,rows,first,second
def report(base):
    meta,rows,first,second=load(base)
    result={"ledger_rows":len(rows),"qwen":summarize(list(first.values())),
            "matched_qwen":summarize([first[t] for t in second]),
            "matched_gemma":summarize(list(second.values()))}
    for col in ["Domain","Scoring","Reads final message","Application environment"]:
        result[col]={k:summarize([first[t] for t in meta if meta[t][col]==k])
                     for k in sorted(set(row[col] for row in meta.values()))}
    primary=[r for r in first.values() if r is not None]
    result['qwen_by_controller']={str(s):summarize([r for r in primary if r["controller_seconds"]==s]) for s in [360,840]}
    result['retries_and_unmeasured']=[r['attempt'] for r in rows if r['series']=='qwen' and r not in primary]
    result['pilot_records']=[r['attempt'] for r in rows if r['series'].startswith('pilot')]
    result['unmeasured']=[r['attempt'] for r in rows if not r['measured']]
    assert all(r is None or r["version"]==5 for r in [first[t] for t in second])
    assert all(r is None or r["version"]==6 for r in second.values())
    result['unmeasured_tasks']=[t for t,r in first.items() if r is None or not r['measured']]
    result['possible_mean']=[result["qwen"]["zero_filled"],
        (result["qwen"]["score_sum"]+len(result["unmeasured_tasks"]))/len(first)]
    result['suite_seconds']=sum(r['controller_seconds'] for r in primary)
    return result
if __name__=="__main__":
    print(json.dumps(report(Path(__file__).resolve().parent),indent=2,ensure_ascii=False,allow_nan=False))
