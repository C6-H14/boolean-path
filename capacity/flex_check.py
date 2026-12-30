from flex import gates
def run(q,a=4,R=None,cycles=3,force=False):
    if R is None:R=2*q
    M=a*q+R
    rows=gates(q,M)
    names={t:i for i,t,*_ in rows};g=[(0,0,0)]+[x[2:] for x in rows]
    assert len(rows)==2*(q+M)+C((64*q-1).bit_length())
    x=[0]*len(g);h=(64*q-1).bit_length()
    u=6*h+60+1+1+12*q-5
    f=u+a*q
    ix=[names[t] for t in ['Ps','tag','inj1','del3','s'+str(2*q-2),'Pb','b'+str(2*M-2),'D','Z','run','H']]
    hits=[[],[]]
    for j in range(2*(f+cycles*M+5)):
        t=j//2;s=j%2
        p,tag,i,d,y,b,z,D,Z,W,H=[1-x[l] for l in ix]
        if t>6 and p:hits[s].append(t)
        if t>10:
            e=2 if force and not s and t>=f+M+R+1 else 0
            # first abnormal child gap is between f+M and f+2M+2
            k,l=divmod(t-u-e-1,M)
            v=l//q;bit=l%q
            expected=k>=0 and v<a and l%q==q-1 or t==u or (l==M-1)
            if t<u:expected=False
            if force and not s and f+M+R<=t<=f+M+R+2:
                expected=t==f+M+R+2
            assert p==expected,(q,t,s,p,u,l,hits[s][-10:])
            if t>=u and t<f+M+R:
                assert tag==int((t-u)%M==0),(t,s,tag)
                assert i==int((t-u)%M==2),(t,s,i)
                assert d==int((t-u)%M==q+2),(t,s,d)
            if t>u:
                assert y==((((2**q-a+v)>>bit)&1) if v<a else 0),(t,s,y,k,l,v,bit)
            if t>=f+2:
                assert b==int((t-f-2-e)%M==0),(t,s,b)
            if t>f+2 and not force:
                r,w=divmod(t-f-3,M)
                assert z==(r>>w)&1,(t,s,z,r,w)
            assert W and H,(t,W,H)
        x=[(c>>(2*x[v]+x[w]))&1 for c,v,w in g]
        if force and (j+1)//2==f+3:x[names['Kb']]=0
    print('q,M,a,R,N,seed,cycles,artificial request',q,M,a,R,len(rows),u,cycles,force,'ok',flush=True)
def C(h):return 117*h+1058
if __name__=='__main__':
    import sys
    run(64)
    run(65,8,342,3,True)
    if 'full' in sys.argv:
        run(64,12,132,4)
        run(67,20,400,3,True)
        run(97,28,220,2)
