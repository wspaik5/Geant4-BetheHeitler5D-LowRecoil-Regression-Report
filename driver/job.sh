#!/bin/bash
set -euxo pipefail
ulimit -c 0
tag=$1;v=${tag%-*};if [[ $v == 11.2.1 ]];then v=11.2.2;fi
source env.sh "$v"
case $v in
11.0.3) export G4LEDATA=$PWD/datasets/G4EMLOW8.0;;
11.1.3) export G4LEDATA=$PWD/datasets/G4EMLOW8.2;;
esac
p=G4processes; if [[ $v == 11.5.0 ]];then p=G4processes_core;fi
g++ -O3 -DNDEBUG -std=c++17 -DVERSION_TAG=\"$v\" -Ilib$v/include/Geant4 -Ilib$v/include E/src/main.cc E/work/$tag.cc -Llib$v/lib -l$p -lG4track -lG4geometry -lG4materials -lG4particles -lG4intercoms -lG4global -lCLHEP -o E/work/$tag
ldd E/work/$tag
for pass in first repeat;do
 time E/work/$tag 14 E/work/$tag.$pass.csv >E/logs/$tag.$pass.log 2>&1
 sha256sum E/work/$tag.$pass.csv >>E/results/$tag.sha256
done
cmp E/work/$tag.{first,repeat}.csv
E/work/stats <E/work/$tag.first.csv >E/results/$tag.stats
zstd -q -3 E/work/$tag.first.csv -o E/results/$tag.csv.zst
