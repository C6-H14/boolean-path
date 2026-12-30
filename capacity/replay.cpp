// C++17: exact sparse replay of the two-row recurrence after physical loading.
#include <cassert>
#include <iostream>
#include <vector>
#include <map>
#include <cstdint>
#include <algorithm>
#include <array>
using namespace std;
using ll=long long;
int main(){
 int n,k,V,E;array<ll,4> pos;
 cin>>n>>k>>V>>E;for(ll& v:pos)cin>>v;
 assert(cin&&n>0&&n<=24&&k<48);
 ll q=1LL<<k;
 map<ll,int> index;
 vector<ll> X(V);vector<int> A(V),B(V);
 for(int i=0;i<V;i++){
  cin>>X[i]>>A[i]>>B[i];
  assert(0<=X[i]&&X[i]<q&&(!i||X[i]>X[i-1]));
  index.emplace(X[i],i);
 }
 assert(X.back()==q-1&&!A.back()&&!B.back());
 vector<vector<int>> in(V);
 for(int j=0;j<E;j++){
  ll a,b;cin>>a>>b;
  ll d=(b+q-a)%q;assert(d&&!(d&(d-1)));
  in[index.at(b)].push_back(index.at(a));
 }
 for(int i=0;i<V;i++){
  vector<int> expected;
  for(int h=0;h<k;h++){
   ll z=(X[i]+q-(1LL<<h))%q;
   auto t=index.find(z);if(t!=index.end())expected.push_back(t->second);
  }
  sort(expected.begin(),expected.end());sort(in[i].begin(),in[i].end());
  assert(in[i]==expected);
 }
 array<int,4> cuts; for(int j=0;j<4;j++)cuts[j]=index.at(pos[j]);
 for(int early=0;early<=1;early++){
  vector<int> old=A,prev=B,y(V);
  prev.back()=early;
  int stop=early?12:n*(1<<n)*64+4;
  ll last=-1;
  bool ok=false;
  for(int t=0;t<stop+1024*n+200;t++){
   int live=0;
   for(int i=0;i<V;i++){
    int v=0;
    for(int j:in[i])v^=j<i?y[j]:prev[j];
    y[i]=v&(old[i]^prev[i]);
    if(y[i]){last=t*q+X[i];live++;}
   }
   int addr=t/64%n,turn=t/64/n;
   array<int,4> ref={0,((turn+1)>>addr)&1,addr==0,(turn&((2<<addr)-1))==((2<<addr)-1)};
   for(int u=0;u<4;u++){
    int w=t>=stop?0:("01101101"[t%8]-'0')^(ref[u]&(t%8<2));
    if(y[cuts[u]]!=w){cerr<<"incorrect frame "<<t<<" root "<<u<<endl;return 1;}
   }
   old.swap(prev);prev.swap(y);
   if(!live&&count(old.begin(),old.end(),1)==0){
    assert(t>=stop&&last>0);
    ll D=2*q;
    // first free time is D+tau+4D. Long arm distal bit has final pulse at +4D-1.
    cout<<"n="<<n<<" early="<<early<<" N="<<(52*q+5)<<" cut="<<stop<<" zero_pair="<<t
        <<" last_index="<<last<<" derived_T="<<(17*D+5+4*last)<<endl;
    ok=true;break;
   }
  }
  assert(ok);
 }
}
