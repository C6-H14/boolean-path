"""Synchronous networks with dyadic nested clocks. No hidden initialization.
The input b to the first ring and the depth h determine all other sizes.
"""
def sizes(b,h):
    assert b>=4 and b&(b-1)==0 and h>=1 and b>2*h
    m=[b]
    for i in range(h):
        if m[-1]>2000000:raise ValueError('symbolic size only')
        m.append(m[-1]<<m[-1])
    return m

def periods(b,h):
    m=sizes(b,h)
    g=m[1]//2+2*b+2
    for i in range(1,h):
        g+=m[i+1]-m[i]*(1<<((-g)%m[i]))
    A=sum(m)+2*(h+1)
    return A,g,m[-1]

def gates(b,h,mix=True):
    # generate in odd,even alternating positions. The two ends of each arm
    # and the named state variables are on odd positions.
    m=sizes(b,h-1) if h>1 else [b]
    assert b>=4 and b&(b-1)==0 and h>=1 and b>2*h
    assert m[-1]<3000000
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
    def arm(i,n,left):
        name=('a' if left else 'b_')+str(i)+'_'
        for j in (range(n-1,0,-1) if left else range(1,n)):
            t=name+str(j);seq.append(t)
            if j==n-1:define(t,'copy',name+str(j-1))
            elif j==1:define(t,'xor',('end' if left else 'feed')+str(i),name+'2')
            else:define(t,'xor',name+str(j-1),name+str(j+1))
    arm(h-1,m[-1],True)
    pair('S','zero');pair('R','copy','S')
    seq.extend(['bphase','phase','zero','padPhase'])
    define('bphase','and','phase','run');define('phase','diff','bphase','zero')
    define('zero','zero');define('padPhase','zero')
    D='D'+str(h-1)
    double('U','or',('diff','U',D),('copy','R'))
    double('H','or',('diff','run',D),('and','run','U'))
    seq[-2:]=['echo','padEcho','join','run','rc','padRun']+seq[-2:]
    define('echo','copy','H');define('padEcho','zero')
    if mix:define('join','or','H','echo')
    else:define('join','copy','H')
    define('run','and','join','rc');define('rc','copy','run');define('padRun','zero')
    for j in range(b+1):
        if j==0:pair('F0','zero')
        else:pair('F'+str(j),'copy','F'+str(j-1))
    xi=('diff','X'+str(b-1),'F'+str(b))
    double('X0','and',xi,('copy','run'))
    double('X1','or',('diff','X0','Z'),('copy','Y2'))
    for j in range(2,b):pair('X'+str(j),'copy','X'+str(j-1))
    pair('Y1','and','X0','Z');pair('Y2','copy','Y1')
    pair('old','copy','run');pair('boot','diff','old','run')
    double('T','or',xi,('copy','boot'))
    double('Z','or',('diff','Z','T'),('and',D,'phase'))
    # smaller rings placed entirely within the central region
    for i,n in enumerate(m):
        if i<h-1:
            seq.append('before'+str(i));define('before'+str(i),'zero')
            arm(i,n,True)
        k=str(i);a='a'+k+'_';b2='b_'+k+'_'
        P='X0' if not i else 'D'+str(i-1)
        if n==4:pair('read'+k,'copy',a+'3')
        else:double('read'+k,'xor',('xor',a+'5',b2+'3'),('copy',b2+'5'))
        double('c'+k,'or',('and','read'+k,'c'+k),('copy',P))
        double('K'+k,'and',('and','read'+k,'c'+k),('copy',P))
        pair('D'+k,'diff','K'+k,'R')
        double('L'+k,'and',('or','L'+k,P),('diff','run','S'))
        double('Q'+k,'and',('xor','read'+k,'c'+k),('copy','L'+k))
        seq.extend(['end'+k,'spare'+k,'feed'+k])
        define('end'+k,'copy','Q'+k);define('spare'+k,'zero')
        define('feed'+k,'copy',a+'1')
        arm(i,n,False)
    assert len(seq)==len(rules)==len(set(seq))
    ids={t:i+1 for i,t in enumerate(seq)};ids[None]=0
    inv={'zero':15,'copy':12,'xor':9,'and':14,'or':8,'diff':13}
    rows=[]
    for i,t in enumerate(seq,1):
        g,x,y=rules[t];x=ids[x];y=ids[y]
        assert all((i-j)%2==1 for j in (x,y) if j and not (t=='join' and j==ids['echo']))
        rows.append((i,t,inv[g],x,y))
    return rows
if __name__=='__main__':
    for b,h in [(4,1),(8,1),(8,2),(16,1)]:
        a=gates(b,h)
        print(b,h,len(a),len(a)-2*sum(sizes(b,h)[:-1]),sum(any(j and abs(i-j)!=1 for j in [x,y]) for i,t,g,x,y in a))
