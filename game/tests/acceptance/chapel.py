# SPDX-License-Identifier: MIT
"""Two runs from separate trees, stock then experimental. Pose tests, no game progression."""
import hm_detail as k
import sweep
import sys,os,csv
from pathlib import Path
free=sweep.standable(3)
S=[(10.9,7.6,270),(10.95,8.4,270),(10.97,7,268),(10.95,6.1,268),(10.9,5.3,270),(10.9,4.8,270),(10.95,3.7,270),(10.95,2.7,270),
 (10.95,1.3,90),(10.95,2.0,90),(10.95,3.0,90),(10.95,4.2,90),(10.95,5,90),(9.38,4.48,0),(12.62,4.46,180),
 (9.36,7.65,299),(12.57,7.78,240),(9.62,6.2,308),(12.68,6.08,220),(9.65,1.35,55),(12.62,1.6,130),
 (9.35,4.46,332),(12.62,4.53,210),(10.98,7.15,300),(10.98,6.58,227),(10.95,6.25,305),(10.9,5.96,240),(10.93,5.2,135),(10.95,4.5,30),(10.95,4.5,150),(10.9,3.8,10),(10.9,3.8,190)]
k.VIEWS=[(3,f'v{i:02}',x,y,a) for i,(x,y,a) in enumerate(S) if free(x,y)]
k.profiles={q:k.profiles[q] for q in ('q0','q4','q7')}
with open(k.out/'poses.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['level','view','x','y','angle']);w.writerows(k.VIEWS)
if __name__=='__main__':
    original=k.run_level
    k.run_level=lambda i:original(i) if i==3 else {}
    k.capture()
