// Independent literal truth-table reader for small general-network certificates.
// Row: one-based index, unused name, hexadecimal truth table, input a, input b.
// Index 0 is the constant 0. Usage: raw_table expected_time < file
#include <iostream>
#include <vector>
#include <string>
#include <cassert>
using namespace std;
struct Gate{int f,a,b;};
int main(int argc,char**argv){
    assert(argc==2);
    int i,f,a,b; string label;
    vector<Gate> gates(1, {0,0,0});
    while(cin>>dec>>i>>label>>hex>>f>>dec>>a>>b){
        assert(i==(int)gates.size()&&i!=a&&i!=b&&0<=f&&f<=15);
        gates.push_back({f,a,b});
    }
    int n=gates.size()-1;
    vector<int> out(n+1),x(n+1),y(n+1);
    for(i=1;i<=n;i++){
        Gate g=gates[i];
        for(int j:{g.a,g.b}){
            assert(0<=j&&j<=n);
            if(j)assert(++out[j]<=2);
        }
        assert(1&(g.f>>(2*(g.a!=0)+(g.b!=0))));
    }
    long long lim=stoll(argv[1]);
    for(long long t=1;t<=lim;t++){
        int sum=0;
        for(i=1;i<=n;i++){
            auto g=gates[i];sum+=y[i]=(g.f>>(2*x[g.a]+x[g.b]))&1;
        }
        if(sum==n){
            cout<<"N="<<n<<" first all ones="<<t<<" fixed, degree <=2"<<endl;
            return t!=lim;
        }
        swap(x,y);
    }
    return 1;
}
