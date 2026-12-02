
import json
import urllib.request
from datetime import date, timedelta
from pathlib import Path

USERNAME = "vinhphuctruong"
API_URL = (
    f"https://github-contributions-api.jogruber.de/v4/"
    f"{USERNAME}?y=last"
)

COLORS = [
    "#302536",
    "#FCE7F3",
    "#F9A8D4",
    "#EC4899",
    "#BE185D",
]

CELL = 12
GAP = 4
STEP = CELL + GAP
LEFT = 65
TOP = 65

def fetch_data():
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "Sakura-GitHub-Calendar"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))

def create_svg(data):
    contributions = data["contributions"]

    if not contributions:
        raise ValueError("No contribution data received")

    days = {
        date.fromisoformat(item["date"]): item
        for item in contributions
    }

    dates = sorted(days)
    first_day = dates[0]
    last_day = dates[-1]

    start = first_day - timedelta(
        days=(first_day.weekday() + 1) % 7
    )

    end = last_day + timedelta(
        days=(5 - last_day.weekday()) % 7
    )

    weeks = ((end - start).days + 1) // 7
    width = LEFT + weeks * STEP + 35
    height = 220

    total = data.get("total", {}).get("lastYear", 0)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">',
        '<rect width="100%" height="100%" rx="18" fill="#17121F"/>',
        '<text x="25" y="30" fill="#FFC0CB" '
        'font-size="17" font-weight="bold">'
        'SAKURA CONTRIBUTION CALENDAR</text>',
        f'<text x="{width-210}" y="30" fill="#E8A0BF" '
        'font-size="12">'
        f'{total} contributions / last year</text>',
    ]

    # Weekday labels
    for row, label in enumerate(["Sun", "Mon", "Tue", "Wed",
                                  "Thu", "Fri", "Sat"]):
        if row in (1, 3, 5):
            y = TOP + row * STEP + 10
            svg.append(
                f'<text x="22" y="{y}" fill="#E8A0BF" '
                f'font-size="10">{label}</text>'
            )

    # Month labels
    previous_month = None

    current = start
    while current <= end:
        col = (current - start).days // 7

        if current.day <= 7 and current.month != previous_month:
            x = LEFT + col * STEP
            month = current.strftime("%b")
            svg.append(
                f'<text x="{x}" y="53" fill="#FFB7C5" '
                f'font-size="11">{month}</text>'
            )
            previous_month = current.month

        current += timedelta(days=1)

    # Contribution cells
    current = start

    while current <= end:
        if current in days:
            item = days[current]
            level = max(0, min(4, int(item["level"])))

            col = (current - start).days // 7
            row = (current - start).days % 7

            x = LEFT + col * STEP
            y = TOP + row * STEP

            svg.append(
                f'<rect x="{x}" y="{y}" '
                f'width="{CELL}" height="{CELL}" rx="3" '
                f'fill="{COLORS[level]}">'
                f'<title>{item["date"]}: '
                f'{item["count"]} contributions</title>'
                f'</rect>'
            )

        current += timedelta(days=1)

    # Sakura falling petals
    petals = [
        (150, 12, 8),
        (380, 5, 11),
        (650, 10, 9),
        (850, 0, 13),
    ]

    for x, delay, duration in petals:
        svg.append(
            f'<g transform="translate({x},0)" opacity="0.8">'
            '<ellipse cx="0" cy="0" rx="4" ry="7" '
            'fill="#FFB7C5">'
            '<animateTransform attributeName="transform" '
            'type="translate" values="0 -15; 20 225" '
            f'dur="{duration}s" begin="-{delay}s" '
            'repeatCount="indefinite"/>'
            '</ellipse></g>'
        )

    svg.append('</svg>')

    Path("dist").mkdir(exist_ok=True)

    Path("dist/sakura-contributions.svg").write_text(
        "\n".join(svg),
        encoding="utf-8"
    )

    print("Sakura contribution calendar generated!")

if __name__ == "__main__":
    create_svg(fetch_data())
