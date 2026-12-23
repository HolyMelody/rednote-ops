#!/bin/bash
# cron 入口：固定 PATH 与时区，日志自己管
export PATH=/usr/local/bin:/usr/bin:/bin
export TZ=Asia/Shanghai
export LANG=C.UTF-8
exec python3 /data/xhs-monitor/watch.py "$@"
