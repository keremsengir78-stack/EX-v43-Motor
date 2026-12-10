from datetime import datetime,UTC
import json,sys
from pathlib import Path
from run_ex_prospective_pipeline import archive_history, read_forecast_pack
from ex_production_calibration_samples import settled_production_samples

root,results=map(Path,sys.argv[1:])
at=datetime.now(UTC)
out=root/"weekly-input"
live=[]
for f in sorted((root/"run").glob("*/daily-analysis.json")):
    for r in json.loads(f.read_bytes()):
        if r["live_evidence_window"]:
            live.append(r)
pack=out/at.strftime("%Y%m%dT%H%M%SZ")
(pack/"forecasts").mkdir(parents=True)
(pack/"receipt.json").write_text(json.dumps({"name":"ex-prospective-forecasts","kind":"LOCAL_GIT_ARCHIVED_LIVE_CAPTURE","created_at":at.isoformat()})+"\n")
(pack/"forecasts"/"forecasts.jsonl").write_text("")
(pack/"forecasts"/"daily-analysis.json").write_text(json.dumps(live,ensure_ascii=False,indent=2)+"\n")
read_forecast_pack(pack/"receipt.json")
official,conflicts={},set()
now=datetime.now(UTC)
archive_history(results,[],now,verified_outcomes=official,conflicts=conflicts)
outcomes=[v[1] for e,v in official.items() if e not in conflicts]
first=settled_production_samples(out,outcomes,now)
second=settled_production_samples(out,outcomes,now)
assert first==second==[]
r={"read_live_fixtures":len(live),"first_settlement":len(first),"second_settlement":len(second),
   "official_result_events_in_batch":sorted(x["fixture"]["event_id"] for x in live if x["fixture"]["event_id"] in official),
   "actual_dedup_after_valid_seal":"PENDING"}
(root/"weekly-proof.json").write_text(json.dumps(r,indent=2)+"\n")
print(r)
