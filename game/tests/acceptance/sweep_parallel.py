# SPDX-License-Identifier: MIT
import sys,os,time,concurrent.futures as cf,json
sys.path.insert(0,os.path.abspath('engine/tools'))
import sweep
import random
def shard(item):
    lv,sub,views=item
    start=time.monotonic()
    path=f'{target}/L{lv}-{sub:02d}'
    bad=sweep.sweep(lv,views,path)
    counts=sum(line.startswith("CMP ") for line in open(f"{path}/L{lv}.out"))
    assert counts == len(views)*len(sweep.DETAIL),(counts,len(views))
    print(lv,sub,len(views),counts,'holes',len(bad),'sec',round(time.monotonic()-start,2),flush=True)
    json.dump(bad,open(path+'/result.json','w'))
    return counts,len(bad)
if __name__=='__main__':
    import tempfile
    target=tempfile.mkdtemp(prefix="hm-pixels-",dir=os.environ.get("SWEEP_OUT"))
    print('Temporary results',target,flush=True)
    jobs=[]
    for lv in range(4):
        views=sweep.views_of(lv)
        if os.environ.get("SAMPLE_DETAILS") == "1":
            # One view per block, varying the offset to include more headings.
            rng = random.Random(211 + lv)
            views = [rng.choice(views[j:j+12]) for j in range(0, len(views), 12)]
        elif os.environ.get("FOCUS_CHAPEL") == "1" and lv != 3:
            views = views[::12]
        for i in range(0,len(views),250):jobs.append((lv,i//250,views[i:i+250]))
    print('jobs',len(jobs),'views',sum(len(i[2]) for i in jobs),flush=True)
    with cf.ThreadPoolExecutor(int(os.getenv("WORKERS","2"))) as pool:
        counts=list(pool.map(shard,jobs))
        print('comparisons',sum(c for c,b in counts),'bad views',sum(b for c,b in counts))
        if any(b for _, b in counts):
            raise SystemExit(1)
