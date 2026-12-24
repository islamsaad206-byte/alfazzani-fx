#!/usr/bin/env bash
set -e

LOG_FILE="${PREFIX:-$HOME}/radar_smoke.log"
uvicorn app.main:app --host 127.0.0.1 --port 8000 >"$LOG_FILE" 2>&1 &
SERVER_PID=$!
trap 'kill $SERVER_PID 2>/dev/null || true' EXIT

sleep 2

echo "1) Health:"
curl -sf "http://127.0.0.1:8000/health" && echo ""

echo "2) Dashboard:"
curl -sf -o /dev/null -w "HTTP %{http_code}\n" "http://127.0.0.1:8000/"

echo "3) Energy:"
curl -sf "http://127.0.0.1:8000/commodities/energy?limit=2" | head -c 200 && echo ""

echo "4) Parallel FX:"
curl -sf "http://127.0.0.1:8000/fx/parallel?limit=2" && echo ""

echo "5) Intelligence History:"
curl -sf "http://127.0.0.1:8000/intelligence/history?limit=2" | head -c 200 && echo ""

echo "SMOKE TEST OK"
