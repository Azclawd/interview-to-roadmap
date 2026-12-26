#!/usr/bin/env bash
# Rebuild the whole example from the raw transcripts. Takes about a second.
set -euo pipefail
cd "$(dirname "$0")"
S=../../scripts
PROFILE=.interview-to-roadmap/profile.json
DATA="--index work/quote-index.json --synthesis work/synthesis.json"
python3 $S/redact_pii.py transcripts --out work/redacted --profile $PROFILE
python3 $S/build_quote_index.py work/redacted --out work/quote-index.json --topics topics.json --overrides overrides.json
python3 $S/check_evidence.py $DATA --profile $PROFILE --blind work/blind-pass.json --transcripts work/redacted --out work/qa-report.json
python3 $S/render_reports.py $DATA --qa work/qa-report.json --blind work/blind-pass.json --out reports
python3 $S/export_backlog.py $DATA --qa work/qa-report.json --profile $PROFILE --out backlog
