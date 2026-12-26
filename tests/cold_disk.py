"""Small complete physical chain testing a FREE write, NOT a full counter.
The loader design is reused from the submission, the actual original-variable
evolution and the independent prediction are computed here. No external bits.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'frozen'))
from one_sided import make_prep, near_loader

def simulate(q, shift):
    v=[224,226,480]
    tmp=[[220,208],[194,98],[472,416]]
    stream,raw=make_prep(q,v,tmp,[0,0,0],[1,1,1])
    stream[1:1]=[0]*shift
    raw[1:1]=[0]*shift
    load=near_loader(stream)
    r=8*q-4
    t=(2*q+r)//4+5*q+shift
    n=t+224+6
    assert raw[5*q+shift+224:5*q+shift+227]==[1,0,1]
    z=1
    for _ in range(r):
        z=((z<<1)^(z>>1))&((1<<(8*q-1))-1)
    arm=[14 if z>>i&1 else 6 for i in range(r)]
    before=load+[6]*(2*q-1)
    pre=before+[4]+arm
    inv=lambda g:sum((1-((g>>(3-i))&1))<<i for i in range(4))
    gates=[inv(g) for g in pre]+[int(g,16) for g in '8DD9DD999D9DD8B']+[9]*(4*n)+[12]
    full=(1<<len(gates))-1
    tables=[int(''.join(str((g>>i)&1) for g in gates[::-1]),2) for i in range(4)]
    a,b,c,d=tables
    diskbits=int('0001'*n,2)
    x=0
    predicted=0
    writes=[]
    for j in range(4*(t+3*q)):
        for offset in (2*q,2*q+r):
            lag=j-offset-1
            expected=int(j==0 or (lag>=0 and lag%4==0 and raw[lag//4]))
            assert 1^((x>>(len(before)+offset-2*q))&1)==expected,(j,offset)
        if j%4==0 and j>=4:
            i=j//4
            disk=(~x>>(len(pre)+16))&diskbits
            if i==1:predicted=1<<(4*(n-1))
            assert predicted==disk,(i,shift)
            write=i==n
            if (1^(x>>(len(pre)+12)&1)) and disk&1:writes.append(i)
            predicted=((predicted<<4)^(predicted>>4)^int(write))&diskbits
        l=x<<1;u=x>>1
        x=(~l&~u&a)|(~l&u&b)|(l&~u&c)|(l&u&d)
    assert writes==[n],writes
    print('N',len(gates),'Q',q,'shift',shift,'first free',t,'disk writes',writes,'checked until slot',t+3*q-1)
if __name__=='__main__':
    for s in (0,1,28,31,63):simulate(512,s)
