"""Two long XOR arms, central controller of adjustable width, hex original."""
def gates(q,d=8,mix=True):
    assert q>=4 and q&(q-1)==0 and 8<=d<=2*q and d&(d-1)==0
    seq=[];rules={}
    def define(t,g,x=None,y=None):
        assert t not in rules
        rules[t]=(g,x,y)
    def pair(t,g,x=None,y=None):
        seq.extend(['b'+t,t]);define('b'+t,g,x,y);define(t,'copy','b'+t)
    def double(t,g,a,b):
        i='i'+t;j='j'+t
        seq.extend([i,t,j,'pad'+t]);define(i,*a);define(j,*b)
        define(t,g,i,j);define('pad'+t,'zero')
    for i in range(1,2*q):
        seq.append('z'+str(i))
        if i==1:define('z1','xor','end','z2')
        elif i==2*q-1:define('z'+str(i),'copy','z'+str(i-1))
        else:define('z'+str(i),'xor','z'+str(i-1),'z'+str(i+1))
    seq.reverse()
    for name,l in [('F',d-1),('X',d),('Q',d-2)]:
        for i in range(l):
            t=name+str(i);prev=name+str(i-1)
            if i==0 and name=='F':pair(t,'zero')
            elif i==0 and name=='X':pair(t,'diff','X'+str(d-1),'F'+str(d-2))
            elif i==1 and name=='X':pair(t,'and',prev,'run')
            elif i==0 and name=='Q':pair(t,'and','payload','L')
            elif i==1 and name=='Q':double(t,'or',('diff','Q0','XX2'),('copy','p2'))
            elif i==2 and name=='Q':double(t,'diff',('copy','Q1'),('diff','tagD2','R2'))
            else:pair(t,'copy',prev)
    pair('XX1','copy','X');pair('XX2','copy','XX1')
    double('p2','or',('diff','p','R'),('copy','S'));pair('tagD','copy','tag');pair('tagD2','copy','tagD')
    pair('X','diff','X'+str(d-2),'F'+str(d-3))
    pair('S','zero');pair('R','copy','S');pair('R2','copy','R');pair('D','diff','K','R')
    seq.extend(['bphase','phase','zero','padPhase'])
    define('bphase','and','phase','run');define('phase','diff','bphase','zero')
    define('zero','zero');define('padPhase','zero')
    double('U','or',('diff','U','D'),('copy','R'))
    double('H','or',('diff','run','D'),('and','run','U'))
    # insert echo 2 positions before join, near H by reordering
    seq[-2:]=['echo','padEcho','join','run','rc','padRun']+seq[-2:]
    define('echo','copy','H');define('padEcho','zero')
    if mix:define('join','or','H','echo')
    else:define('join','copy','H')
    define('run','and','join','rc');define('rc','copy','run');define('padRun','zero')
    pair('p','and','read','X')
    double('g','and',('or','g','p'),('or','read','X'))
    double('K','and',('or','g','p'),('and','read','X'))
    double('tag','and',('and','K','phase'),('diff','run','R'))
    double('L','and',('or','L','p'),('diff','run','R'))
    double('payload','xor',('or','g','p'),('copy','read'))
    seq.extend(['end','read','sum','mem','past','pad','feed'])
    define('end','copy','Q'+str(d-3))
    define('sum','xor','z1','w1');define('mem','copy','end')
    define('past','copy','mem');define('read','xor','sum','past')
    define('pad','zero');define('feed','copy','z1')
    for i in range(1,2*q):
        seq.append('w'+str(i))
        if i==1:define('w1','xor','feed','w2')
        elif i==2*q-1:define('w'+str(i),'copy','w'+str(i-1))
        else:define('w'+str(i),'xor','w'+str(i-1),'w'+str(i+1))
    assert len(seq)==len(rules)==len(set(seq))
    ids={t:i+1 for i,t in enumerate(seq)};ids[None]=0
    inv={'zero':15,'copy':12,'xor':9,'and':14,'or':8,'diff':13}
    rows=[]
    for i,t in enumerate(seq,1):
        g,x,y=rules[t];x=ids[x];y=ids[y]
        assert all((i-j)%2==1 for j in (x,y) if j and not (t=='join' and j==ids['echo']))
        rows.append((i,t,inv[g],x,y))
    return rows

def inspect(q,d,mix=True):
    a=gates(q,d,mix)
    spec=[t for i,t,g,x,y in a if any(j and abs(i-j)!=1 for j in (x,y))]
    bad=[(t,i,j) for i,t,g,x,y in a for j in (x,y) if j and not (i-j)%2]
    print('q,d',q,d,'N',len(a),'special',len(spec),'same-color',bad)
    assert (not mix and not bad) or (mix and len(bad)==1 and abs(bad[0][1]-bad[0][2])==2)
    return spec
if __name__=='__main__':
    for q,d in [(4,8),(8,8),(64,16),(256,64)]:print(inspect(q,d))
