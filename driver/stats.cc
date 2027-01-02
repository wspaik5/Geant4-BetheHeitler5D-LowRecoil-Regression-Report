#include <bits/stdc++.h>
using namespace std;
using V=vector<double>;
double quant(V& a,double p){
 double h=(a.size()-1)*p;size_t i=h;
 return a[i]+(h-i)*(a[min(i+1,a.size()-1)]-a[i]);
}
struct S{
 V q,t,m;double de=0,dl=0;map<long,int> counts;
 void put(double x,double a,double b,double c,double d){
  if(!isfinite(x+a+b+c+d))abort();
  q.push_back(x);t.push_back(a);m.push_back(b);de=max(de,abs(c));dl=max(dl,abs(d));counts[floor(a*4)]++;
 }
 void show(string tag,string group,double frac){
  if(!q.size())return;
  for(auto v:{&q,&t,&m})sort(v->begin(),v->end());
  long bin=0;int n=0;
  for(auto [k,c]:counts)if(c>n)n=c,bin=k;
  cout<<tag<<","<<group<<","<<q.size()<<","<<frac<<","<<quant(q,.68)<<","<<quant(q,.5)<<","<<(bin+.5)/4<<","<<quant(t,.5);
  for(auto p:{.05,.16,.5,.84,.95})cout<<","<<quant(m,p);
  cout<<","<<de<<","<<dl<<","<<n<<endl;
 }
};
int main(int argc,char**argv){
 cout<<setprecision(17);
 string l,tag;S s[3];getline(cin,l);
 while(getline(cin,l)){
  vector<string> f;istringstream in(l);string v;
  while(getline(in,v,','))f.push_back(v);
  if(f.size()!=31||(argc==1&&f[1]!="G4_Ar"))abort();
  if(argc==1&&stoul(f[5])!=s[0].q.size())abort();
  string key=f[0]+","+f[2]+","+f[3];if(!tag.empty()&&tag!=key)abort();tag=key;
  for(int i:{0,f[4]=="triplet"?2:1})s[i].put(stod(f[22]),stod(f[26]),stod(f[27]),stod(f[24]),stod(f[30]));
 }
 if(argc==1&&s[0].q.size()!=10000)abort();
 for(int i=0;i<3;i++)s[i].show(tag,vector<string>{"all","nuclear","triplet"}[i],(double)s[2].q.size()/s[0].q.size());
}
