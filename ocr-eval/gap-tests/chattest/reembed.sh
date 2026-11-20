#!/usr/bin/env bash
# Re-run intake (no extraction: a primary exists) with embeddings for the Frizell upload; print run status and log tail.
H="Origin: http://192.168.2.58:5173"; B=http://192.168.2.58:5173/api
RID=$(curl -s -m 30 -H "$H" -H "Content-Type: application/json" -X POST $B/runs -d '{"queue_paths":["/opt/osii/OSII/osii-data/uploads/09d15a74dee8-waterpoweranout01frizgoog.pdf"],"workflow":"intake","run_extraction":true,"build_embeddings":true,"synthesizer_name":null}' | python3 -I -c "import json,sys; print(json.load(sys.stdin)['run_id'])")
start=$(date +%s)
for i in $(seq 1 360); do st=$(curl -s -H "$H" $B/runs/$RID | python3 -I -c "import json,sys; d=json.load(sys.stdin); print(d['status'], d.get('indexing_status') or '')"); case "$st" in done*|error*|failed*|cancelled*) break;; esac; sleep 5; done
echo "run $RID: $st after $(( $(date +%s) - start )) s"
curl -s -H "$H" "$B/runs/$RID/logs" | python3 -I -c "import json,sys; d=json.load(sys.stdin); print('\n'.join(d.get('logs',[]) if isinstance(d,dict) else d))" | tail -5
