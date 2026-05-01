#!/bin/bash

HOST="http://35.189.62.149:30007"
LOCUST_FILE="locustfile.py"

PODS=2

OUTPUT_FILE="summary_pods_${PODS}.csv"

echo "pods,users,total_requests,failures,avg_response_time_ms,rps" > "$OUTPUT_FILE"

for u in 1 2 3 5 8 10
do
  echo "======================================"
  echo "Running test: $PODS pod(s), $u user(s)"
  echo "======================================"

  PREFIX="tmp_pods_${PODS}_users_${u}"

  locust -f "$LOCUST_FILE" \
    --host="$HOST" \
    --users "$u" \
    --spawn-rate 1 \
    --run-time 4m \
    --headless \
    --csv "$PREFIX"

  STATS_FILE="${PREFIX}_stats.csv"

  if [ ! -f "$STATS_FILE" ]; then
    echo "ERROR: Stats file not found: $STATS_FILE"
    continue
  fi

  AGG=$(grep "Aggregated" "$STATS_FILE")

  TOTAL=$(echo "$AGG" | awk -F',' '{print $3}')
  FAIL=$(echo "$AGG" | awk -F',' '{print $4}')
  AVG=$(echo "$AGG" | awk -F',' '{print $6}')
  RPS=$(echo "$AGG" | awk -F',' '{print $10}')

  echo "$PODS,$u,$TOTAL,$FAIL,$AVG,$RPS" >> "$OUTPUT_FILE"

  echo "Saved: pods=$PODS users=$u requests=$TOTAL failures=$FAIL avg=${AVG}ms rps=$RPS"

  # Clean temp files
  rm ${PREFIX}_*.csv

  echo "Cooling down..."
  sleep 20
done

echo "======================================"
echo "All tests completed"
echo "Results saved in $OUTPUT_FILE"
echo "======================================"


echo ""
echo "===== FORMATTED RESULTS TABLE ====="
column -s, -t "$OUTPUT_FILE"