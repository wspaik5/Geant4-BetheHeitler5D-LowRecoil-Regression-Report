set -eu
bash E/prepare.sh
printf '%s\n' 11.2.2 11.5.0 11.2.1-cut 11.2.1 11.2.2-open 11.5.0-open 11.0.3 11.1.3 |xargs -P4 -n1 bash -c 'bash E/job.sh "$1" >E/logs/"$1".log 2>&1' _
