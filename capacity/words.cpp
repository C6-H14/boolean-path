// D is the largest two-tick delay, not the physical arm parameter.
// A free bit toggles eligibility at power-of-two future lags.
#include <iostream>
using namespace std;
int n,D;
unsigned H,leader;
int solve(unsigned mask,int s){
 if(s==n)return 1;
 int y=solve(mask,s+1);
 if(mask&(1u<<s))y+=solve(mask^(H<<s),s+1);
 return y;
}
int main(){
 for(D=1;D<=16;D*=2) for(n=5;n<=18;n++){
 H=0;for(int i=1;i<=D;i*=2)H|=1u<<i;
 unsigned best=0;
 for(unsigned r=0;r<(1u<<n);r++){
  unsigned v=solve(r,0);if(v>best)best=v,leader=r;
 }
 cout<<D<<" "<<n<<" "<<best<<" "<<leader<<endl;
 }
}
