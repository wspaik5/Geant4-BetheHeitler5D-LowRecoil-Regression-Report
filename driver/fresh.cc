#include "G4BetheHeitler5DModel.hh"
#include "G4EmParameters.hh"
#include "G4NistManager.hh"
#include "G4GenericIon.hh"
#include "G4IonConstructor.hh"
#include "G4ProcessManager.hh"
#include "G4ParticleTable.hh"
#include "G4MaterialCutsCouple.hh"
#include "G4ProductionCuts.hh"
#include "G4Gamma.hh"
#include "G4Electron.hh"
#include "G4Positron.hh"
#include "G4VEmAngularDistribution.hh"
#include "Randomize.hh"
#include <fstream>
#include <charconv>
#include <cfloat>
#include <algorithm>
using namespace std;
extern "C" void info44(){
 auto p=G4EmParameters::Instance();
 G4cout<<"ConversionType="<<p->GetConversionType()<<" isolated="<<p->OnIsolated()<<" EnablePolarisation="<<p->EnablePolarisation()<<" photon polarization=(0,0,0) recoil=automatic 5D only"<<G4endl;
 p->Dump();
}
#include "G4Version.hh"
int main(int argc,char** argv){
 if(argc!=3)return 1;
 int j=stoi(argv[1]);const char* dest=argv[2];
 if(j!=10&&j!=11&&j!=12&&j!=14)return 2;
 cout<<G4Version<<" "<<G4Date<<" C++ "<<__VERSION__<<" Engine="<<G4Random::getTheEngine()->name()<<endl;
 cout<<"Initialise G4_Ar single element, production cuts couple index 0, unpolarised +z, 10000 calls"<<endl;
 const char* names[]={"G4_He","G4_Ar","G4_Si","G4_Rn"};
 double es[]={10,100,1000,10000,75000,100000,200000,1e6,1e7};
 auto name=names[(j/9)%4];double e=es[j%9];
 G4Random::setTheSeed(48001+j);
 auto gamma=G4Gamma::Gamma(); G4Electron::Electron();G4Positron::Positron();
 G4IonConstructor().ConstructParticle();
 auto ion=G4GenericIon::GenericIon();ion->SetParticleDefinitionID();ion->SetProcessManager(new G4ProcessManager(ion));
 G4ParticleTable::GetParticleTable()->SetReadiness();
 auto mat=G4NistManager::Instance()->FindOrBuildMaterial(name);
 if(!mat || mat->GetNumberOfElements()!=1)abort();
 G4MaterialCutsCouple couple(mat,new G4ProductionCuts());couple.SetIndex(0);
 G4VEmModel* m;
 m=new G4BetheHeitler5DModel();
 m->SetLowEnergyLimit(2*CLHEP::electron_mass_c2);m->SetHighEnergyLimit(G4EmParameters::Instance()->MaxKinEnergy());
 m->Initialise(gamma,G4DataVector());
 G4cout<<name<<" E_MeV="<<e<<" seed="<<48001+j<<" conv="<<m->GetName()<<" angular_object="<<m->GetAngularDistribution()->GetName()<<" sampling="<<"5D internal"<<" Emin_MeV="<<m->LowEnergyLimit()<<" Emax_MeV="<<m->HighEnergyLimit()<<" mantissa="<<DBL_MANT_DIG<<","<<LDBL_MANT_DIG<<G4endl;
 info44();
 G4DynamicParticle photon(gamma,G4ThreeVector(0,0,1),e);
 vector<G4DynamicParticle*> v;
 ofstream f(dest);
 f<<"Geant4_version,material,E_MeV,model,type,event_id,ep_px,ep_py,ep_pz,ep_E,em_px,em_py,em_pz,em_E,r_px,r_py,r_pz,r_E,r_T,qx,qy,qz,q,qT,dE,theta,thetaE,mass,xplus,qLD,qLD_minus_q\n";
 string prefix=string(VERSION_TAG)+","+string(name)+","+to_string(int(e))+","+m->GetName()+",";
 char line[4096];
 for(int i=0;i<10000;i++){
  v.clear();m->SampleSecondaries(&v,&couple,&photon,0.,DBL_MAX);
  if(v.size()!=3)abort();
  auto ep=v[0]->GetDefinition()==G4Positron::Positron()?v[0]:v[1];
  auto em=v[0]==ep?v[1]:v[0];auto r=v.size()==3?v[2]:nullptr;
  if(ep->GetDefinition()!=G4Positron::Positron()||em->GetDefinition()!=G4Electron::Electron())abort();
  bool trip=r&&r->GetDefinition()==G4Electron::Electron();
  auto a=ep->GetMomentum(),b=em->GetMomentum(),qv=photon.GetMomentum()-a-b;
  double q=qv.mag(),theta=atan2(a.cross(b).mag(),a.dot(b)),p=a.mag(),u=b.mag(),m2=pow(em->GetMass(),2);
  long double x=-(long double)a.x()-b.x(),y=-(long double)a.y()-b.y(),z=(long double)e-a.z()-b.z(),ql=sqrtl(x*x+y*y+z*z);
  double mass=sqrt(2*m2+2*m2*(p*p+u*u+m2)/(hypot(p,sqrt(m2))*hypot(u,sqrt(m2))+p*u)+4*p*u*pow(sin(theta/2),2));
  f<<prefix<<(trip?"triplet,":"nuclear,")<<i;
  char* c=line;
  auto put=[&](double val){*c++=',';c=to_chars(c,line+4096,val,chars_format::general,17).ptr;};
  for(auto d:{ep,em,r}){
    if(d){auto h=d->GetMomentum();put(h.x());put(h.y());put(h.z());put(d->GetTotalEnergy());}
    else for(int l=0;l<4;l++)*c++=',';
  }
  double t=r?r->GetKineticEnergy():0;
  if(r)put(t);else *c++=',';
  for(double val:{qv.x(),qv.y(),qv.z(),q,qv.perp(),e-ep->GetTotalEnergy()-em->GetTotalEnergy()-t,theta,e*theta,mass,ep->GetTotalEnergy()/e})put(val);
  *c++=',';c=to_chars(c,line+4096,ql,chars_format::general,21).ptr;put(ql-q);*c++='\n';f.write(line,c-line);
  for(auto d:v)delete d;
  if((i+1)%50000==0||i==0)G4cout<<"sampled "<<i+1<<G4endl;
 }
 f.close();if(!f)abort();
}
