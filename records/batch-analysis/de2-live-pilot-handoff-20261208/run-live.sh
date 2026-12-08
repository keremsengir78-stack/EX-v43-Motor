#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
prepare=records/batch-analysis/de2-pilot-connected-dry-20261208
handoff=records/batch-analysis/de2-live-pilot-handoff-20261208
pilot=records/batch-analysis/de2-dfb-espn-form-pilot-20261208
calendar=evidence/dfb-2026-27-matchday-15
facts=/tmp/ex-history-proof-input
output=/workspace/scratch/ex-de2-live-20261211
if [[ -e "$output" ]]; then
    output="$output-retry-$(date -u +%Y%m%dT%H%M%S%NZ)"
fi
args=(
    --league de.2 --from-trt 2026-12-11 --through-trt 2026-12-11
    --cache /tmp/ex-app/cache
    --historical-facts "$facts/historical-facts/15008847334/historical-facts.jsonl"
    --domestic-packs "$facts/ucl-domestic-research"
    --weekly-scoreboards "$facts/weekly-capacity"
    --prior-form-reviews "$facts/prematch-and-research"
    --packs "$facts/prematch-and-research"
    --settlement-archive "$facts/settlement-and-performance"
    --official-calendar-package "$calendar"
    --de2-form-pilot "$pilot"
    --resume-report "$handoff"
    --output "$output"
)
if [[ ${1:-} != --check ]]; then
    now=$(date -u +%s)
    if (( now < $(date -ud '2026-12-09 17:30:00' +%s) || now >= $(date -ud '2026-12-11 17:30:00' +%s) )); then
        echo 'Canlı pencere dışında. 9 Aralık 20.30 ile 11 Aralık 20.30 TRT arasında çalıştırın.' >&2
        exit 2
    fi
fi
for path in /tmp/ex-app/cache "$facts"/{ucl-domestic-research,weekly-capacity,prematch-and-research,settlement-and-performance} "$facts/historical-facts/15008847334/historical-facts.jsonl"; do
    [[ -r "$path" ]] || { echo "Eksik girdi: $path" >&2; exit 2; }
done
[[ ! -e "$output" ]] || { echo "Çıktı zaten var: $output" >&2; exit 2; }
(cd "$calendar" && sha256sum -c SHA256SUMS)
if [[ ${1:-} == --check ]]; then
    python - "$prepare" "$pilot" "$handoff" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
from research.de2_form_pilot import load_accepted_pilot
from ex_final_cli import resume_form_queue

base, pilot, handoff = map(Path, sys.argv[1:])
_, current_queue = resume_form_queue(handoff, ["de.2"])
assert len(current_queue) == 320
_, queue = resume_form_queue(base, ["de.2"])
assert len(queue) == 320
seal = json.loads((base / "seal.json").read_bytes())["sha256"]
assert all(hashlib.sha256((base / name).read_bytes()).hexdigest() == digest
           for name, digest in seal.items())
report = json.loads((base / "report.json").read_bytes())
assert {row["event"] for row in report["market_rows"]} == {"401885024", "401885025"}
assert len(report["market_rows"]) == 8 and report["verified_fixture_count"] == 2
research, _ = load_accepted_pilot(pilot)
assert research["pilot_accepted"] == 108 and research["pilot_complete_windows"] == 16
print("Kuru prova, form kuyruğu ve pilot arşivi doğrulandı.")
PY
    printf '%q ' ./ex-final-run "${args[@]}"
    printf '\n'
    exit
fi
exec ./ex-final-run "${args[@]}"
