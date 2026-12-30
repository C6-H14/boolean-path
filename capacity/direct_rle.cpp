// Standalone check from a physical run-length word. No circuit or reference
// values. C++17. Only for the proposed two readback examples.
// Uses proved parity identities, and therefore is not a per-cell simulation.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
#include <utility>
using namespace std;
using ll=long long;
using Word=vector<pair<char,int>>;
vector<unsigned char> decode(Word g,char copy){
 vector<unsigned char> v(1,0);
 assert((g.back()==make_pair('F',1)));g.pop_back();
 for(int i=0;i<(int)g.size();++i){
  assert(g[i].first==copy);int c=g[i].second;
  if(i+1<(int)g.size()&&g[i+1].first=='9'){
    v.insert(v.end(),c-1,1);
    int l=g[++i].second+1;assert((l&(l+1))==0);
    for(int j=1;j<=l;j++)v.push_back(!(j&(j+1)));
  }else v.insert(v.end(),c,1);
 }
 return v;
}
int main(){
 char c;int count0;Word w;ll N=0;int root=-1;
 while(cin>>c>>count0){assert(count0>0);
  if(c=='B'){assert(root==-1&&count0==1);root=w.size();}
  w.emplace_back(c,count0);N+=count0;}
 assert(root>=2&&root+2<(int)w.size()&&w[root-1].first=='9'&&w[root+1].first=='9');
 int D=w[root+1].second+1,M=w[root-1].second+1;
 assert(D>=4&&!(D&(D-1))&&M==4*D&&N==26LL*D+5);
 Word left(w.begin(),w.begin()+root-1);reverse(left.begin(),left.end());
 Word right(w.begin()+root+2,w.end());
 auto P=decode(right,'A');auto Q=decode(left,'C');
 assert(w[0]==make_pair('F',1)&&w[1].first=='C'&&w[1].second>=3);
 int stop=12*D+2,tau=8*D+5,q=D/2;
 assert((int)P.size()==stop+1&&(int)Q.size()==stop-3*D+1);
 // Enumerate all physical relative times to the end of loading.
 // pending[t] bit 0=A, bit 1=B, toggled only by actual central ones.
 vector<unsigned char> pending(stop+1);
 vector<int> ids;vector<unsigned char> old,prev;
 for(int t=1;t<=stop;t++){
    int a=pending[t]&1,b=pending[t]>>1;
    int Q0=(t>3*D)?Q[t-3*D]:0;
    int bit=(a^P[t])&(1^a^b^Q0);
    if(t>=stop-1)assert(a==0&&b==0&&P[t]==1&&Q0==1);
    if(!bit)continue;
    for(int j=2;j<=M&&t+j<=stop;j*=2)pending[t+j]^=(j<=D?1:2);
    if(t==1||t==2)continue;
    assert(t>=tau&&(t-tau)%4==0);
 }
 // Reconstruct stored rows directly, in two simultaneous slices.
 for(int i=0;i<q;i++){
   int x=tau+4*i,y=x+4*q;
   auto read=[&](int t){
    int a=pending[t]&1,b=pending[t]>>1;
    return (a^P[t])&(1^a^b^Q[t-3*D]);};
   int v=read(x),u=read(y);
   if(v||u||i==q-1){ids.push_back(i);old.push_back(v);prev.push_back(u);}
 }
 assert(!old.back()&&!prev.back());
 const int s=ids.size();
 vector<int> where(q,-1);
 for(int i=0;i<s;i++)where[ids[i]]=i;
 // Negative index -j-1 means read previous row j.
 vector<int> start={0},pred;
 for(int i=0;i<s;i++){
   for(int h=1;h<q;h*=2){
     int y=where[(ids[i]+q-h)%q];
     if(y>=0)pred.push_back(y<i?y:-y-1);
   }
   start.push_back(pred.size());
 }
 cout<<"physical N="<<N<<" q="<<q<<" nonempty+switch="<<s<<" retained edges="<<pred.size()<<endl;
 for(int early=0;early<2;early++){
   // C -> F at 3 suppresses only the last two bits of Q. The final
   // additional isolated other-parity pulse cannot reproduce.
   auto a=old,b=prev,y=prev;b.back()=early;ll last=-1;
   int prior=1;
   for(int t=0;;t++){
     int live=0;
     for(int i=0;i<s;i++){
       int val=0;
       if(a[i]^b[i]){
        for(int j=start[i];j<start[i+1];j++){
          int u=pred[j];val^=(u<0?b[-1-u]:y[u]);}}
       y[i]=val;
       if(val){live++;last=ll(t)*q+ids[i];}
     }
     if(!live&&!prior)break;
     prior=live;a.swap(b);b.swap(y);
     if(t>1000000){cerr<<"verification bound exceeded"<<endl;return 2;}
   }
   assert(last>ll(q)*10);
   cout<<"gate3="<<(early?'F':'C')<<" last="<<last<<" T="<<17LL*D+5+4*last<<endl;
 }
}
