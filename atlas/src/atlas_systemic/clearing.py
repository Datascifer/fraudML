"""Eisenberg–Noe one-currency proportional clearing, exact rational arithmetic.

Restricted regular network: every positive-debt institution pays some outside
creditors, ensuring strict column sums for transposed internal fractions.
No endogenous prices, bank runs, seniority or recovery haircut.
"""
from fractions import Fraction as F
from itertools import combinations
from collections import defaultdict

def exact(v):
    if type(v) not in (int,F) or v<0:raise ValueError("nonnegative exact amount required")
    return F(v)

def setup(w,outside,x):
    n=len(w)
    if not n or n>50 or len(outside)!=n or len(x)!=n or any(len(r)!=n for r in w):raise ValueError("shape")
    w=[[exact(v) for v in row] for row in w];o=list(map(exact,outside));x=list(map(exact,x))
    bar=[sum(row)+o[i] for i,row in enumerate(w)]
    if any(w[i][i] or (bar[i]>0 and o[i]==0) for i in range(n)):raise ValueError("restricted regularity/self-debt")
    pi=[[w[i][j]/bar[i] if bar[i] else F(0) for j in range(n)] for i in range(n)]
    return bar,pi,o,x

def linear(a,b):
    a=[list(row)+[rhs] for row,rhs in zip(a,b,strict=True)]
    for i in range(len(a)):
        pivot=next((j for j in range(i,len(a)) if a[j][i]),None)
        if pivot is None:raise ValueError("singular system")
        a[i],a[pivot]=a[pivot],a[i];q=a[i][i];a[i]=[z/q for z in a[i]]
        for j in range(len(a)):
            if j!=i:
                q=a[j][i];a[j]=[v-q*u for v,u in zip(a[j],a[i],strict=True)]
    return [row[-1] for row in a]

def candidate(defaults,bar,pi,x):
    d=sorted(defaults);n=len(bar);p=list(bar)
    a=[[F(i==j)-pi[j][i] for j in d] for i in d]
    b=[x[i]+sum(pi[j][i]*bar[j] for j in range(n) if j not in defaults) for i in d]
    for i,value in zip(d,linear(a,b),strict=True):p[i]=value
    return p

def fixed(p,bar,pi,x):
    n=len(bar)
    return all(0<=p[i]<=bar[i] and p[i]==min(bar[i],x[i]+sum(pi[j][i]*p[j] for j in range(n))) for i in range(n))

def clear(w,outside,x):
    bar,pi,o,x=setup(w,outside,x);n=len(bar);p=list(bar);defaults=set()
    for step in range(n+1):
        new={i for i in range(n) if bar[i]>x[i]+sum(pi[j][i]*p[j] for j in range(n))}
        if not defaults<=new:raise AssertionError("default set shrank")
        if new==defaults:
            if not fixed(p,bar,pi,x):raise AssertionError("nonzero exact fixed point residual")
            paid_out=[p[i]*o[i]/bar[i] if bar[i] else F(0) for i in range(n)]
            return {"payments":p,"defaults":sorted(i for i in range(n) if p[i]<bar[i]),
                    "outside_shortfall":sum(o)-sum(paid_out),"outside_paid":sum(paid_out),
                    "internal_shortfall":sum(bar)-sum(p)-sum(o)+sum(paid_out),"iterations":step}
        defaults=new;p=candidate(defaults,bar,pi,x)
    raise AssertionError("default iteration limit")

def exhaustive(w,outside,x):
    bar,pi,o,x=setup(w,outside,x);n=len(bar)
    if n>10:raise ValueError("reference enumeration limit")
    answers=set()
    for k in range(n+1):
        for d in combinations(range(n),k):
            p=candidate(set(d),bar,pi,x)
            if fixed(p,bar,pi,x):answers.add(tuple(p))
    if len(answers)!=1:raise AssertionError("unique reference required")
    return list(answers.pop())

def topology(n,dense):
    # Identical internal lender/borrower margins (60) and outside claims (40).
    if n<3:raise ValueError("network size")
    w=[[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        if dense:
            for j in range(n):
                if j!=i:w[i][j]=F(60,n-1)
        else:w[i][(i+1)%n]=F(60)
    return w,[40]*n

def stress():
    rows=[]
    for n in (4,6,8):
        for dense in (False,True):
            w,o=topology(n,dense)
            for shock in (0,20,40,60):
                for victim in range(n):
                    x=[60]*n;x[victim]-=shock
                    r=clear(w,o,x)
                    if r["payments"]!=exhaustive(w,o,x):raise AssertionError("reference disagreement")
                    rows.append({"n":n,"topology":"dense" if dense else "ring","shock":shock,"victim":victim,
                                 "defaults":len(r["defaults"]),"outside_shortfall":str(r["outside_shortfall"]),
                                 "internal_shortfall":str(r["internal_shortfall"])})
    return rows
