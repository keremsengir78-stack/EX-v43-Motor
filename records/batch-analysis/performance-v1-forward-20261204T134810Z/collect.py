import datetime as dt
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from ex_leagues import APPROVED_LEAGUES
from ex_history_sources import ESPN

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
cut = dt.datetime.now(dt.timezone.utc)
days = [cut.date() + dt.timedelta(days=i) for i in range(5)]
def collect(job):
    league, slug, day = job
    url = f"{ESPN}/{slug}/scoreboard?dates={day:%Y%m%d}"
    row = dict(league=league, slug=slug, day=day.isoformat(), url=url)
    try:
        with urlopen(url, timeout=12) as response:
            raw = response.read()
        stamp = dt.datetime.now(dt.timezone.utc)
        payload = json.loads(raw)
        if {r['slug'] for r in payload['leagues']} != {slug} or len(payload['events']) >= 25:
            raise ValueError('unexpected or potentially truncated board')
        digest = hashlib.sha256(raw).hexdigest()
        (out / (digest + '.json')).write_bytes(raw)
        row.update(sha256=digest, observed_at=stamp.isoformat())
    except (OSError, ValueError, KeyError) as exc:
        row['error'] = str(exc)
    return row

with ThreadPoolExecutor(max_workers=10) as pool:
    rows = list(pool.map(collect, [(league, record[1], day) for league, record in APPROVED_LEAGUES.items() for day in days]))
(out / 'sources.json').write_text(json.dumps(rows, indent=2)+'\n')
print(len(rows), [r for r in rows if 'error' in r])
