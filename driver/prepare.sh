set -eu
f=source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc
for v in 11.2.2 11.5.0; do
 test -f E/work/$v.cc
 sed 's/if (z1 > expLowLim)/if (z1 > -80.0)/' E/work/$v.cc >E/work/$v-open.cc
done
sed 's/const G4double x0       = G4Exp(xl1 + (xu1 - xl1)\*rndmv6\[1\]);/const G4double zz = xl1 + (xu1 - xl1)*rndmv6[1]; const G4double x0 = zz > -20.0 ? G4Exp(zz) : 0.0;/' E/work/11.2.1.cc >E/work/11.2.1-cut.cc
sed 's/200000 calls/10000 calls/;s/i<200000/i<10000/' src/main.cc >E/src/main.cc
sed 's/!=200000/!=10000/' src/stats.cc >E/src/stats.cc
g++ -std=c++17 -O3 E/src/stats.cc -o E/work/stats
for v in 11.2.2-open 11.5.0-open 11.2.1-cut;do diff -u E/work/${v%-*}.cc E/work/$v.cc >E/src/$v.diff || test $? = 1; test -s E/src/$v.diff;done
