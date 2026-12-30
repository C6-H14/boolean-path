// Exhaust prefixes of backward words, skipping any branch-rich unresolved
// residue once the budget is reached. Unresolved always counted as survivor.
#include <array>
#include <iostream>
#include <vector>
#include <cstdint>
#include <cassert>
#include <algorithm>
using namespace std;
using ul=uint64_t;
constexpr int W=16;
using Arr=array<ul,W>;
int P,rule,cnt,lim=4096; Arr a,b;
vector<Arr> build(){
 // g_i=(1+g_{i-1})/(1+z*(1+g_{i-1})) mod z^(P-1)
 vector<Arr> R(P+1);
 for(int i=1;i<=P;i++){
  Arr numer=R[i-1];numer[0]^=1;
  Arr x=numer;
  for(int j=0;j<P-1;j++){
   if(!(x[j/64]>>(j%64)&1))continue;
   int t=(j+1)/64,e=(j+1)%64;
   for(int k=t;k<P/64;k++){
    x[k]^=numer[k-t]<<e;
    if(e&&k>t)x[k]^=numer[k-t-1]>>(64-e);
   }
  }
  x[P/64-1]&=~(ul(1)<<63);R[i]=x;
 }
 assert(R.back()==Arr{});
 return R;
}
bool survives(const Arr& u,const Arr& v,int i){
 if(i>=P-1||++cnt>lim)return true;
 for(int bit=(i==0);bit<=1;bit++){
    int f=(u[0]^(bit?a[0]:0))&1,g=(v[0]^(bit?b[0]:0))&1;
    if((rule>>(2*f+g)&1)!=bit)continue;
    Arr s,t;ul p=0,q=0;
    for(int k=(P-2-i)/64;k>=0;k--){
       ul X=u[k]^(bit?a[k]:0),Y=v[k]^(bit?b[k]:0);
       s[k]=(X>>1)|(p<<63);t[k]=(Y>>1)|(q<<63);
       p=X;q=Y;
    }
    if(survives(s,t,i+1))return true;
 }
 return false;
}
int main(int argc,char**argv){
 P=argc>1?stoi(argv[1]):256;
 assert(P<=1024&&P>=64&&(P&(P-1))==0);
 if(argc>2)lim=stoi(argv[2]);
 auto R=build();
 for(int op:{14,8,2}){
  rule=op;
  long long s=0,h=0;
  for(int i=0;i<P;i++)for(int j=(op==2?0:i);j<P;j++){
    int mult=(op!=2&&i!=j)?2:1;
    a=R[i];b=R[j];cnt=0;
    if(survives(Arr{},Arr{},0))s+=mult;
    if(cnt>lim)h+=mult;
  }
  cout<<"P="<<P<<" cap="<<lim<<" rule="<<op<<" remaining="<<s<<"/"<<P*P<<" including cutoff="<<h<<endl;
 }
}
