#!/bin/bash
# Idempotent start of the local provider proxy on 127.0.0.1:18787.
DIR="$(cd "$(dirname "$0")" && pwd)"
if curl -s -o /dev/null --max-time 2 http://127.0.0.1:18787/v1/models; then
  echo "provider-proxy already running"
  exit 0
fi
nohup python3 "$DIR/provider-proxy.py" >> "$DIR/proxy.log" 2>&1 &
echo $! > "$DIR/proxy.pid"
for i in 1 2 3 4 5; do
  sleep 1
  if curl -s -o /dev/null --max-time 2 http://127.0.0.1:18787/v1/models; then
    echo "provider-proxy started (pid $(cat "$DIR/proxy.pid"))"
    exit 0
  fi
done
echo "provider-proxy failed to start; see $DIR/proxy.log" >&2
exit 1
