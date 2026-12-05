"""Update small profile cards from public GitHub data. Python standard library only."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime
from zoneinfo import ZoneInfo

OWNER = "Hansen"
ROOT = Path(__file__).resolve().parents[1]


def fetch_repos():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "hansen-profile"}
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    repos = []
    page = 1
    while True:
        request = Request(f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}", headers=headers)
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def card(total, stars, date, dark):
    bg, stroke, ink, muted = ("#161b22", "#30363d", "#e6edf3", "#a6adb6") if dark else ("#f6f5f3", "#ddd9d2", "#24292f", "#656d76")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="180" viewBox="0 0 800 180" role="img" aria-labelledby="title desc">
<title id="title">怀森的 GitHub 足迹</title><desc id="desc">{total} 个公开原创项目，累计 {stars} 个星标。更新于 {date}。</desc>
<rect x="1" y="1" width="798" height="178" rx="12" fill="{bg}" stroke="{stroke}"/>
<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif">
<text x="34" y="44" fill="{muted}" font-size="14">把想法做出来，也把过程留下来。</text>
<text x="34" y="102" fill="{ink}" font-size="36" font-weight="600">{total}</text>
<text x="88" y="100" fill="{muted}" font-size="16">公开项目</text>
<path d="M246 67V111" stroke="{stroke}"/>
<text x="282" y="102" fill="{ink}" font-size="36" font-weight="600">{stars}</text>
<text x="336" y="100" fill="{muted}" font-size="16">项目获星</text>
<text x="34" y="151" fill="{muted}" font-size="12">公开原创仓库 · 不含主页仓库与 Fork · 更新于 {date}</text>
</g></svg>'''


def main():
    repos = [r for r in fetch_repos() if not r["fork"] and not r.get("private", False) and r["name"].lower() != OWNER.lower()]
    date = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d")
    total, stars = len(repos), sum(r["stargazers_count"] for r in repos)
    for dark in (False, True):
        path = ROOT / "assets" / ("activity-dark.svg" if dark else "activity-light.svg")
        path.write_text(card(total, stars, date, dark), encoding="utf-8")
    print(json.dumps({"public_projects": total, "stars": stars, "updated": date}, ensure_ascii=False))


if __name__ == "__main__":
    main()
