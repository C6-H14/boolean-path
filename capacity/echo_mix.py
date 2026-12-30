"""Emit synchronous gate lists, including two mirrored delay arms.
Original Boolean variables, positions one-based. Truth table bit 2*x+y.
Missing argument index 0 is ignored. State A is odd, B even.
"""
from pathlib import Path
import sys
def gates(B,mix=True):
    assert B==3 or (B>=4 and B&(B-1)==0)
    n=B*B//2
    seq=[];rules={}
    def define(t,g,x=None,y=None):
        assert t not in rules
        rules[t]=(g,x,y)
    for i in range(1,2*n):
        seq.append('z'+str(i))
        if i==1:define('z1','xor','end','z2')
        elif i==2*n-1:define('z'+str(i),'copy','z'+str(i-1))
        else:define('z'+str(i),'xor','z'+str(i-1),'z'+str(i+1))
    seq.reverse()
    r='read'
    def pair(t,g,x=None,y=None):
        seq.extend(['b'+t,t])
        define('b'+t,g,x,y);define(t,'copy','b'+t)
    for name,l in [('F',B-1),('G',B),('X',B),('Y',B+1),('Q',B-1+int(B==3))]:
        for i in range(l):
            t=name+str(i);prev=name+str(i-1)
            if i==0 and name in 'FG':pair(t,'zero')
            elif i==0 and name in 'XY':
                pair(t,'diff',name+str(l-1),('F' if name=='X' else 'G')+str(l-2))
            elif i==1 and name in 'XY':pair(t,'and',prev,'run')
            elif i==0 and name=='Q':
                seq.extend(['out','Q0']);define('out','xor',r,'c');define('Q0','and','out','live')
            elif i==1 and name=='Q':
                seq.extend(['qcopy','Q1'])
                define('qcopy','copy','Q0')
                define('Q1','xor','qcopy','tag')
            else:pair(t,'copy',prev)
    pair('S','zero');pair('R','copy','S');pair('D','diff','K','R')
    seq.extend(['tag','phase','save','U','zero','H','echo','pad1','join','run','rc','pad2','guardU','pad3','boot','pad4','pulseH','pad5','prevU','pad6'])
    define('tag','and','K','phase');define('phase','diff','save','zero')
    define('save','and','phase','run');define('zero','zero')
    define('guardU','diff','U','D');define('boot','copy','R')
    define('U','or','guardU','boot')
    define('pulseH','diff','run','D');define('prevU','and','run','U')
    define('H','or','pulseH','prevU')
    define('echo','copy','H')
    if mix:define('join','or','H','echo')
    else:define('join','copy','H')
    define('run','and','join','rc')
    define('rc','copy','run')
    for a in range(1,7):define('pad'+str(a),'zero')
    seq.extend(['carry','c','pulse','P','prevL','K','stop','L','live','dum','end'])
    define('carry','and',r,'c')
    define('pulse','copy','P')
    define('c','xor','carry','pulse')
    define('P','and','bX0','bY0')
    define('K','and','carry','pulse')
    define('prevL','or','L','P')
    define('stop','diff','run','S')
    define('L','and','prevL','stop')
    define('live','copy','L')
    define('dum','zero')
    define('end','copy','Q'+str(B-2+int(B==3)))
    seq.extend(['read','sum','mem','past','pad','feed'])
    define('sum','xor','z1','w1')
    define('mem','copy','end')
    define('past','copy','mem')
    define('read','xor','sum','past')
    define('pad','zero')
    define('feed','copy','z1')
    for i in range(1,2*n):
        seq.append('w'+str(i))
        if i==1:define('w1','xor','feed','w2')
        elif i==2*n-1:define('w'+str(i),'copy','w'+str(i-1))
        else:define('w'+str(i),'xor','w'+str(i-1),'w'+str(i+1))
    assert len(seq)==len(rules)==len(set(seq))
    ids={t:i+1 for i,t in enumerate(seq)};ids[None]=0
    inv={'zero':15,'copy':12,'xor':9,'and':14,'or':8,'diff':13}
    # diff(x,y)=x AND NOT y in complemented variables, original x OR NOT y.
    rows=[]
    for i,t in enumerate(seq,1):
        g,x,y=rules[t];x=ids[x];y=ids[y]
        assert all((i-j)%2==1 for j in (x,y) if j and not (t=='join' and j==ids['echo']))
        rows.append((i,t,inv[g],x,y))
    return rows


def inspect(B):
    a=gates(B)
    spec=[t for i,t,g,x,y in a if any(j and abs(i-j)!=1 for j in (x,y))]
    bad=[(t,i,j) for i,t,g,x,y in a for j in (x,y) if j and not (i-j)%2]
    print('B',B,'N',len(a),'special',len(spec),'same-color',bad)
    assert len(a)==2*B**2+10*B+39
    assert bad and len(bad)==1 and abs(bad[0][1]-bad[0][2])==2
    return spec
if __name__=='__main__':
    for B in [3,4,8,16,32]:print(inspect(B))
