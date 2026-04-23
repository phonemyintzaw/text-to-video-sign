#!/usr/bin/env bash
# Simple load test for the ASL translation pipeline.
# Usage: ./load_test.sh [requests] [base_url]
# Example: ./load_test.sh 20 http://localhost:3000

REQUESTS=${1:-20}
BASE=${2:-http://localhost:3000}

PHRASES=(
  "hello world"
  "the weather is nice today"
  "my name is"
  "thank you very much"
  "where is the bathroom"
  "i need help"
  "good morning"
  "how are you"
  "please sit down"
  "i do not understand"
)

echo "Sending $REQUESTS translation requests to $BASE..."
echo ""

JOB_IDS=()

for i in $(seq 1 $REQUESTS); do
  PHRASE=${PHRASES[$((RANDOM % ${#PHRASES[@]}))]}
  RESPONSE=$(curl -s -X POST "$BASE/api/translate" \
    -H "Content-Type: application/json" \
    -d "{\"text\":\"$PHRASE\"}")

  CACHED=$(echo "$RESPONSE" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('cached','false'))")
  JOB_ID=$(echo "$RESPONSE" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('jobId',''))" 2>/dev/null)

  if [ "$CACHED" = "True" ] || [ "$CACHED" = "true" ]; then
    echo "  [$i] CACHE HIT  — \"$PHRASE\""
  else
    echo "  [$i] QUEUED     — \"$PHRASE\" (jobId: $JOB_ID)"
    JOB_IDS+=("$JOB_ID")
  fi
done

echo ""
echo "Waiting for ${#JOB_IDS[@]} queued jobs to complete..."
sleep 15

echo ""
echo "Results:"
DONE=0
ERRORS=0
for JOB_ID in "${JOB_IDS[@]}"; do
  STATUS=$(curl -s "$BASE/api/job/$JOB_ID" | python3 -c "import sys,json; print(json.load(sys.stdin).get('status','?'))")
  PIPELINE_MS=$(curl -s "$BASE/api/job/$JOB_ID" | python3 -c "import sys,json; print(json.load(sys.stdin).get('pipelineMs','?'))")
  if [ "$STATUS" = "done" ]; then
    DONE=$((DONE + 1))
    echo "  ✓ $JOB_ID — ${PIPELINE_MS}ms"
  else
    ERRORS=$((ERRORS + 1))
    echo "  ✗ $JOB_ID — $STATUS"
  fi
done

echo ""
echo "Fetching metrics..."
curl -s "$BASE/api/metrics" | python3 -m json.tool
