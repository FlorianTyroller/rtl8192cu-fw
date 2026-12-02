#!/bin/sh
# waitthen.sh SECONDS CMD... - sleep, then run the command (for waits on the Pi inside one ssh call).
S=$1
shift
sleep "$S"
exec "$@"
