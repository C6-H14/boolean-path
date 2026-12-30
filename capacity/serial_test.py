"""Closed test of frame arithmetic with real two-history relays.
The test counter uses a serial carry latch and two tape tracks instead of the
general sentinel simulation. Each edge is stepped, not treated as a wire
after a deviation. Parallel equal delay lines can be simulated separately.
"""
from logic_checks import K,E
def masks():
    return {tuple(sum((m>>i&1)*K[(j-i)%8] for i in range(8))%2 for j in range(8)):
        [8+i for i in range(8) if m>>i&1] for m in range(256)}
MASK=masks()
def run(n,early=False,export=False):
    L=8
    cuts=['K','Bit','Mark','Carry']
    net={'K':[('K',8)],'V':[('K',7)]}
    def xor(name,inputs,mask=None):
        net[name]=inputs[:]
        if mask is not None:net[name]+=[('K',d) for d in MASK[tuple(mask)]]
    def both(name,a,b):
        # 16 rounds
        p,q=a,b
        desired=[0,1,1,0,1,1,1,1]
        shift=[desired[i]^K[i]^K[i-3]^K[i-4]^K[i-5] for i in range(8)]
        xor(name+'Raw',[(p,8),(q,11),(q,12),(q,13)],shift)
        # y on 00 input is K
        xor(name,[(name+'Raw',5),(p,13)],K)
    # prepare streams at round offset -48 from their output
    for name,source,lag in [('b','Bit',n*L),('c','Carry',L),('m','Mark',n*L)]:
        xor(name,[(source,8*lag-48)])
    both('a','m','c')  # alarm after +16
    xor('w',[('m',24),('c',24),('a',8)])  # OR
    xor('b2',[('b',24)])
    both('newc','b2','w')
    xor('Bit',[('b',48),('w',24)],K)
    xor('Carry',[('newc',8)])
    xor('Mark',[('m',48)])
    for target in cuts:
        net[target]+=[('V',12),('K',19),('a',36),('K',36)]
    # periodic extension with cuts prescribed for negative frames only
    neg={'K':K*(n*L),'Mark':sum([E((j//L)%n==0) for j in range(n*L)],[]),
        'Bit':K*(n*L),'Carry':K*(n*L)}
    order=len(neg['K'])
    for v,edges in net.items():
        if v in neg:continue
        I=[sum(neg[u][(i-d)%order] for u,d in edges)%2 for i in range(order)]
        if v.endswith('Raw'):
            yy=[]
            for j in range(0,order,8):
                a,b=0,1
                for val in I[j:j+8]:
                    a,b=b,(a^b)*val; yy.append(b)
                assert (a,b)==(0,1)
            neg[v]=yy
        else:neg[v]=I
        assert all(neg[v][i]==I[i]*(neg[v][i-1]^neg[v][i-2]) for i in range(order))
    if export:return net,neg
    # Bit-parallel representation of d one-winding relays. Relay 0 transmits
    # the previous source output. Coincident additional zero-lag copies are
    # immaterial on legal histories and after zeros; here no replacements
    # by pure straight delays are made.
    chains=[]
    for v,edges in net.items():
        for u,d in edges:
            chains.append([v,u,d,sum(neg[u][(-2-k)%order]<<k for k in range(d)),
                              sum(neg[u][(-3-k)%order]<<k for k in range(d))])
    last={v:neg[v][-1] for v in net}
    prev={v:neg[v][-2] for v in net}
    stop=12 if early else n*(1<<n)*L*8+4
    for t in range(stop+3*order+300):
        I={v:0 for v in net}
        if t==0 and early:I['V']=1
        for ch in chains:
            v,u,d,y,z=ch
            m=(((y<<1)|last[u])&(y^z))&((1<<d)-1)
            I[v]^=m>>(d-1)
            ch[3:]=m,y
        out={v:I[v]*(last[v]^prev[v]) for v in net}
        if t<stop:
            idx,tap=divmod(t,8)
            j=idx//L; k,addr=divmod(j,n)
            assert out['K']==K[tap]
            assert out['Bit']==E(((k+1)>>addr)&1)[tap]
            assert out['Mark']==E(addr==0)[tap]
            assert out['Carry']==E((k&((2<<addr)-1))==((2<<addr)-1))[tap]
        else:assert not any(out[v] for v in cuts)
        prev,last=last,out
        if not any(out.values()) and not any(ch[3] for ch in chains):
            assert t>stop
            return t
    raise AssertionError('not cleared')
if __name__=='__main__':
    for n in range(1,9):
        print('serial',n,'bits: normal and early clear rounds',run(n),run(n,True))
