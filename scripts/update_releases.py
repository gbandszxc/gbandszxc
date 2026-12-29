"""同步公开项目的最近三条正式发布。运行前需登录 GitHub CLI。"""

import html
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

OWNER = "gbandszxc"
README = Path(__file__).resolve().parents[1] / "README.md"
NAMES = {
    "bili-hardcore-gui": "硬核试炼",
    "yuuka": "Yuuka",
    "tag-tune": "TagTune",
    "tsm-player": "TSM Player",
    "lunaria-files": "Lunaria Files",
    "fl-pokedex": "Fl-PokeDex",
}


def fetch_all(endpoint):
    command = ["gh", "api", "--paginate", "--slurp", endpoint]
    for attempt in range(3):
        try:
            pages = subprocess.check_output(command, text=True, timeout=60)
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))
    for page in json.loads(pages):
        yield from page


def public_releases():
    for repo in fetch_all(f"users/{OWNER}/repos?type=owner&per_page=100"):
        if repo["private"] or repo["fork"] or repo["name"] == OWNER:
            continue
        name = repo["name"]
        for release in fetch_all(f"repos/{OWNER}/{name}/releases?per_page=100"):
            if release["draft"] or release["prerelease"] or not release["published_at"]:
                continue
            yield release["published_at"], name, release["tag_name"], release["html_url"]


def render_log(releases):
    items = []
    for published, name, tag, url in sorted(releases, reverse=True)[:3]:
        instant = datetime.fromisoformat(published.replace("Z", "+00:00"))
        date = instant.astimezone(ZoneInfo("Asia/Shanghai")).date()
        title = html.escape(NAMES.get(name, name))
        items.append(
            f'<code>{date}</code>　<a href="{html.escape(url)}">{title} '
            f'<code>{html.escape(tag)}</code></a><br>'
        )
    if not items:
        raise RuntimeError("没有可展示的正式发布，保留原有日志")
    return "<p>\n" + "\n".join(items) + "\n</p>"


def update():
    source = README.read_text(encoding="utf-8")
    start, end = "<!-- log:start -->", "<!-- log:end -->"
    if source.count(start) != 1 or source.count(end) != 1 or source.index(start) >= source.index(end):
        raise ValueError("README 开发日志标记缺失、重复或顺序错误")
    before, _, tail = source.partition(start)
    _, _, after = tail.partition(end)
    log = render_log(public_releases())
    result = f"{before}{start}\n\n{log}\n\n{end}{after}"
    if result != source:
        README.write_text(result, encoding="utf-8")
        print("开发日志已更新")
    else:
        print("开发日志已是最新")


if __name__ == "__main__":
    update()
