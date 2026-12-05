#!/bin/bash
# usage: get.sh url out
curl -sL -m 60 -A "Mozilla/5.0" -o "$2" "$1"; echo "$2 $(stat -c %s "$2") $(head -c 5 "$2")"
