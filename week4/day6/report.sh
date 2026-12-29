#!/bin/bash

if [ ! -f "$1" ]; then
    echo "Usage: ./report.sh <logfile>"
    exit 1
fi

echo "Hourly Error Report"

awk '$4 >= 500 {print $1}' "$1" | cut -c1-13 | sort | uniq -c