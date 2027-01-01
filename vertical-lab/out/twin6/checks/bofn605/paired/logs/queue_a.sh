#!/bin/bash
# the sequential queue on one CPU: random search in both labs, then gpbo7 in the conventional lab
for job in "vertical random_uniform 0" "vertical random_uniform 1" "conventional random_uniform 0" "conventional random_uniform 1" "conventional gpbo7 0" "conventional gpbo7 1"; do
  set -- $job
  echo "$(date -u +%H:%M:%S) start $job" >> /tmp/runs605/queue_a.log
  /tmp/runs605/launch.sh $1 $2 $3 > /tmp/runs605/logs/${1}_${2}_s${3}.log 2>&1
  echo "$(date -u +%H:%M:%S) end $job rc=$?" >> /tmp/runs605/queue_a.log
done
