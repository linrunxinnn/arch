#!/usr/bin/env python3
"""复核作业10至12的调度语义、延迟和网络最短路径。"""
from collections import deque
from fractions import Fraction
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent.parent
assert 1+Fraction(15,100)*(Fraction(9,100)*4+Fraction(1,10)*3)==Fraction(1099,1000)
assert Fraction(13,10)/Fraction(1099,1000)==Fraction(1300,1099)
assert max(Fraction(i,4)+3 for i in range(12))==Fraction(23,4)
assert max(i//4+3 for i in range(12))==5

# 从提交的 Markdown 中读取双流出调度表和点积程序。
body=(ROOT/'作业11.md').read_text()
rows=[]
for line in body.split('## 三、')[0].splitlines():
    cells=[c.strip() for c in line.strip('|').split('|')]
    if len(cells)==3 and cells[0].isdigit() and '整数' not in cells[1]:
        instructions=[re.findall(r'`([^`]+)`',c) for c in cells[1:]]
        rows.append([s for slot in instructions for s in slot])
assert len(rows)==10 and all(rows)
blocks=re.findall(r'```mips\n(.*?)```',body,re.S)
dot=[[line.strip()] for line in blocks[-1].strip().splitlines()]
assert len(dot)==12

def parse(s):
    s=re.sub(r'^Loop:\s*','',s)
    return [p for p in re.split(r'[\s,()#]+',s) if p]

def run(program,n,dot_product):
    r1=1000+8*(n-1); r2=5000+8*(n-1)
    x={1000+8*i:float((i*7)%13-6)/8 for i in range(n)}
    y={5000+8*i:float((i*3)%11-5)/4 for i in range(n)}
    memory={**x,**y}
    regs={'R1':r1,'R2':r2 if dot_product else 992,'R3':992,'F2':0.0 if dot_product else 1.25}
    produced={}; cycle=0; writes=[]
    def get(reg,consumer):
        if reg in produced:
            at,kind=produced[reg]
            gap=2 if kind=='L.D' and consumer in ('ADD.D','MUL.D') else 1
            if kind in ('ADD.D','MUL.D'):gap=3 if consumer=='S.D' else 4
            if kind=='DADDUI' and consumer=='BNE':gap=2
            assert cycle-at>=gap,(cycle,reg,consumer,at,kind)
        return regs[reg]
    for group in range(n//(2 if dot_product else 4)):
        branch=None
        for index,bundle in enumerate(program):
            cycle+=1
            assert len(bundle)<=2
            for instruction in bundle:
                op,*args=parse(instruction)
                if op=='L.D':
                    dst,offset,base=args
                    addr=get(base,op)+int(offset)
                    regs[dst]=memory[addr];produced[dst]=(cycle,op)
                elif op=='S.D':
                    src,offset,base=args
                    addr=get(base,op)+int(offset)
                    memory[addr]=get(src,op);writes.append(addr)
                elif op in ('ADD.D','MUL.D'):
                    dst,a,b=args;av=get(a,op);bv=get(b,op)
                    regs[dst]=av+bv if op=='ADD.D' else av*bv
                    produced[dst]=(cycle,op)
                elif op=='DADDUI':
                    dst,src,value=args
                    regs[dst]=get(src,op)+int(value);produced[dst]=(cycle,op)
                elif op=='BNE':
                    a,b,_=args
                    branch=get(a,op)!=get(b,op)
                    assert index==len(program)-2,'must execute exactly one delay slot'
                else:raise AssertionError(op)
        assert branch==(group<n//(2 if dot_product else 4)-1)
    if dot_product:
        expected=0.0
        for i in reversed(range(n)): expected+=x[1000+8*i]*y[5000+8*i]
        assert regs['F2']==expected,(regs['F2'],expected)
        assert regs['R1']==992 and regs['R2']==4992
    else:
        assert sorted(writes)==sorted(x)
        assert all(memory[a]==v+1.25 for a,v in x.items())
        assert regs['R1']==992

for n in [4,8,20]:run(rows,n,False)
for n in [2,4,10,50]:run(dot,n,True)

# 穷举不足4个循环体时整数槽无空转调度的存在性。
# 每项load→add→store至少5周期；各load的最早add互不抢同一槽。
def possible(n):
    total=2*n+2
    def search(t,loads,stores,pointer):
        if t>total:return len(stores)==n
        if t==total-1:
            return pointer is not None and t-pointer>=2 and search(t+1,loads,stores,pointer)
        if t==total:
            return any(j not in stores and t-at>=5 for j,at in loads.items()) and len(stores)==n-1
        for j in range(n):
            if j not in loads:
                if search(t+1,{**loads,j:t},stores,pointer):return True
            elif j not in stores and t-loads[j]>=5:
                if search(t+1,loads,stores|{j},pointer):return True
        if pointer is None and search(t+1,loads,stores,t):return True
        return False
    return search(1,{},set(),None)
assert [possible(n) for n in range(1,5)]==[False,False,False,True]

# GCD结论通过实际读写集合独立验证。
writes=set(range(2,101,2));reads={i-1 for i in writes}
assert writes.isdisjoint(reads)

shuffle=lambda x:((x<<1)&31)|(x>>4)
butterfly=lambda x:((x&1)<<4)|(x&14)|(x>>4)
assert [12^4,shuffle(8),butterfly(9),(28+8)%32,shuffle(4)^1,shuffle(18^1)]==[8,16,24,4,9,7]
# 9.2：4位编号的子/超函数。
x=0b0110
assert [x^8, (x&8)|((x&3)<<1)|((x>>2)&1), ((x&1)<<3)|(x&6)|(x>>3), ((x&4)<<1)|((x&8)>>1)|(x&3)]==[14,5,6,10]

def distances(start,adj):
    q=deque([start]);d={start:0}
    while q:
        x=q.popleft()
        for y in adj(x):
            if y not in d:d[y]=d[x]+1;q.append(y)
    assert len(d)==32
    return d
adj=lambda x:[x^1,shuffle(x)]
assert max(max(distances(x,adj).values()) for x in range(32))==9
assert distances(5,adj)[7]==6
path=[5,4,8,9,18,19,7]
assert all(b in adj(a) for a,b in zip(path,path[1:]))
shift=lambda x:{(x+s*2**k)%32 for k in range(5) for s in [-1,1]}
assert all(len(shift(x))==9 for x in range(32))
assert max(max(distances(x,shift).values()) for x in range(32))==3
d=distances(2,shift)
assert sorted(x for x in d if d[x]==3)==[13,15,21,23]
print('PASS: branch CPI, pipeline timing, parsed schedules and multi-iteration semantics, minimum unrolling, GCD, all-pairs network distances')
