set -eu
sed 's/46001+j/48001+j/g' E/src/main.cc >E/src/fresh.cc
sed 's|E/src/main.cc|E/src/fresh.cc|;s|v=${tag%-\*}|v=11.5.0|' E/job.sh >E/jobfresh.sh
for v in 11.5.0 11.5.0-open;do
 cp E/work/$v.cc E/work/$v-fresh.cc
 bash E/jobfresh.sh $v-fresh >E/logs/$v-fresh.log 2>&1 &
done
wait
