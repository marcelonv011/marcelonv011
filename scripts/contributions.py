"""Render the public contribution calendar as a green animated snake."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import sys


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        item = dict(attrs)
        if "data-date" in item and "data-level" in item:
            self.days[date.fromisoformat(item["data-date"])] = int(item["data-level"])


def render(days):
    if len(days) < 300:
        raise ValueError("Incomplete contribution calendar")
    first = min(days)
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    palette = ["#26352c", "#205732", "#298144", "#43af55", "#7adb76"]
    food = set()
    cells = []
    for day, level in sorted(days.items()):
        col, row = divmod((day - origin).days, 7)
        cells.append(f'<rect x="{col*15+4}" y="{row*15+4}" width="12" height="12" rx="3" fill="{palette[level]}"/>')
        if level:
            food.add((col,row))
    route = [(0,0)]
    meals = {}
    while food:
        x,y = route[-1]
        tx,ty = min(food, key=lambda pos:(abs(x-pos[0])+abs(y-pos[1]),pos))
        while (x,y) != (tx,ty):
            if x != tx:
                x += 1 if x < tx else -1
            else:
                y += 1 if y < ty else -1
            route.append((x,y))
            if (x,y) in food:
                meals[x,y] = len(route)-1
                food.remove((x,y))
        food.discard((tx,ty))
    if len(route) < 2:
        route.append((1,0))
    path = "M"+" ".join(f"{x*15+10},{y*15+10}" for x,y in route)
    duration = max(8,len(route)*.1)
    for (x,y),step in meals.items():
        fraction = min(.999,step/(len(route)-1))
        cells.append(f'<rect x="{x*15+4}" y="{y*15+4}" width="12" height="12" rx="3" fill="{palette[0]}" opacity="0"><animate attributeName="opacity" values="0;1;1" keyTimes="0;{fraction:.5f};1" calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/></rect>')
    for i in reversed(range(5)):
        color = "#b1ff86" if i == 0 else "#45de55"
        cells.append(f'<rect x="-5" y="-5" width="10" height="10" rx="4" fill="{color}"><animateMotion path="{path}" dur="{duration}s" begin="{i*.1}s" repeatCount="indefinite"/></rect>')
    width = ((max(days)-origin).days//7+1)*15+6
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 111"><title>Contribuciones públicas de Marcelo</title><rect width="100%" height="100%" rx="6" fill="#101b14"/>'+''.join(cells)+'</svg>'

if __name__ == "__main__":
    parser = Calendar()
    if len(sys.argv) > 1:
        parser.feed(Path(sys.argv[1]).read_text())
    else:
        url = "https://github.com/users/marcelonv011/contributions"
        with urlopen(Request(url, headers={"User-Agent":"GitHub-profile-calendar"}),timeout=30) as response:
            parser.feed(response.read().decode())
    Path("assets/contributions.svg").write_text(render(parser.days))
