from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
COLORS = ["#181818", "#40050b", "#71101a", "#9d101d", "#ff666b"]


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "td" and "data-date" in attributes and "data-level" in attributes:
            self.days[date.fromisoformat(attributes["data-date"])] = int(attributes["data-level"])


def main():
    request = Request(
        "https://github.com/users/frsttw/contributions",
        headers={"User-Agent": "ProfileCalendar/1.0"},
    )
    with urlopen(request, timeout=30) as response:
        calendar = ContributionCalendar()
        calendar.feed(response.read().decode("utf-8"))
    if len(calendar.days) < 350:
        raise RuntimeError("GitHub contribution calendar was incomplete")

    first = min(calendar.days)
    first -= timedelta(days=(first.weekday() + 1) % 7)
    width = ((max(calendar.days) - first).days // 7 + 1) * 13 + 24
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="128" viewBox="0 0 {width} 128">',
        '<rect width="100%" height="100%" rx="8" fill="#000000"/>',
        '<text x="12" y="19" fill="#e8e6e3" font-family="Arial,sans-serif" font-size="12">Contributions</text>',
    ]
    for day, level in sorted(calendar.days.items()):
        offset = (day - first).days
        x, y = 12 + offset // 7 * 13, 29 + offset % 7 * 12
        parts.append(f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{COLORS[level]}"/>')
    parts.append('</svg>')
    (ROOT / "assets" / "contributions.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
