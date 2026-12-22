"""Top-rated Claude skills for a topic, one compact line each. Read-only.
Usage: python find_skills.py "topic one" "topic two" ...   (searches "<topic> skill" and "claude <topic>")"""
import json, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
OK = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "CC0-1.0", "MPL-2.0", "ISC", "Unlicense"}
def search(q):
    u = "https://api.github.com/search/repositories?sort=stars&per_page=8&q=" + urllib.parse.quote(q)
    try:
        r = urllib.request.Request(u, headers={"User-Agent": "skill-search"})
        return json.load(urllib.request.urlopen(r, timeout=20))["items"]
    except Exception as e:
        print(f"! {q}: {e}", file=sys.stderr); return []
qs = [q for t in sys.argv[1:] for q in (f"{t} skill", f"claude {t}")]
if not qs: sys.exit(__doc__)
seen = {}
with ThreadPoolExecutor(4) as ex:
    for items in ex.map(search, qs): seen.update({r["full_name"]: r for r in items})
for r in sorted(seen.values(), key=lambda r: -r["stargazers_count"])[:12]:
    lic = (r["license"] or {}).get("spdx_id")
    print(r["stargazers_count"], r["full_name"], lic if lic in OK else f"{lic} (ideas only)", (r["pushed_at"] or "")[:10], "|", (r["description"] or "")[:90])
