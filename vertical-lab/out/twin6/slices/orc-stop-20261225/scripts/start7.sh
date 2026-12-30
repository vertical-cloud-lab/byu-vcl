#!/bin/bash
# start the fetcher and/or the uploader in the background; PIDs in /tmp/g7/*.pid
P=pack7a,pack7b,pack7c,pack7d,pack7e,pack7f,pack7g,pack7h,pack7i,pack7j,pack7k,pack7l,pack7m
cd /tmp/up
case "$1" in
  fetch) nohup python3 fetch7.py /tmp/g7 $P >> /tmp/g7/fetch7.out 2>&1 & echo $! > /tmp/g7/fetch.pid ;;
  up)    nohup /tmp/pwenv/bin/python upall7.py /tmp/g7 $P "${2:-2}" >> /tmp/g7/upall7.out 2>&1 & echo $! > /tmp/g7/up${UP_TAG}.pid ;;
esac
