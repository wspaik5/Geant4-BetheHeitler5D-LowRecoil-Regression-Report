import csv,hashlib,subprocess,pathlib,math
P=pathlib.Path
out=csv.writer(open('E/results/summary.csv','w'))
out.writerow('model_variant linked_version seed n nuclear q68 thetaE_mode mass50 recoil_pT_below_1 nuclear_min_recoil_pT sha_first sha_repeat repeat_match'.split())
for tag in '11.0.3 11.1.3 11.2.1 11.2.1-cut 11.2.2 11.2.2-open 11.5.0 11.5.0-open 11.5.0-fresh 11.5.0-open-fresh'.split():
 f='E/results/'+tag
 raw=subprocess.check_output(['zstd','-dc',f+'.csv.zst'])
 sha=hashlib.sha256(raw).hexdigest()
 a,b=[l.split()[0] for l in P(f+'.sha256').read_text().splitlines()]
 assert a==b==sha
 seed=48015 if tag.endswith('fresh') else 46015
 for run in ['first','repeat']:
  assert 'seed='+str(seed)+' ' in P(f'E/logs/{tag}.{run}.log').read_text()
 rows=list(csv.DictReader(raw.decode().splitlines()))
 assert len(rows)==10000 and all(int(r['event_id'])==i and r['material']=='G4_Ar' and float(r['E_MeV'])==1e5 for i,r in enumerate(rows))
 nu=[r for r in rows if r['type']=='nuclear']
 pt=[math.hypot(float(r['r_px']),float(r['r_py'])) for r in nu]
 s=[r for r in csv.reader(open(f+'.stats')) if r[3]=='nuclear'][0]
 assert int(s[4])==len(nu)
 q=sorted(float(r['q']) for r in nu)
 h=.68*(len(q)-1);i=int(h)
 assert abs(q[i]+(h-i)*(q[i+1]-q[i])-float(s[6]))<1e-12
 out.writerow([tag,s[0],seed,len(rows),len(nu),s[6],s[8],s[12],sum(v<1 for v in pt),min(pt),a,b,'PASS'])
 print(tag,len(nu),round(float(s[6]),5),s[8],round(float(s[12]),4),sum(v<1 for v in pt),min(pt))
