v=$1
export LD_LIBRARY_PATH="$PWD/libcommon/lib:$PWD/lib$v/lib"
d=$PWD/datasets
export G4LEDATA=$d/G4EMLOW9.0 G4ENSDFSTATEDATA=$d/G4ENSDFSTATE3.0 G4LEVELGAMMADATA=$d/PhotonEvaporation6.1.2 G4PARTICLEXSDATA=$d/G4PARTICLEXS4.2
if [[ "$v" != 11.5.0 ]];then
 export G4ENSDFSTATEDATA=$PWD/datasets/G4ENSDFSTATE2.3 G4LEVELGAMMADATA=$PWD/datasets/PhotonEvaporation5.7
 if [[ "$v" == 10* ]];then export G4LEDATA=$PWD/datasets/G4EMLOW7.13;else export G4LEDATA=$PWD/datasets/G4EMLOW8.5;fi
fi
