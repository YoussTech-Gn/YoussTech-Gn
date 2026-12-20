"""The year of contributions drawn as one connected line network, for desktop and phone."""
from brand import AMBER, BG, EMBER, FG, MUTED, RED, bold, path, semi

# width, height, side margin, chart base line, chart rise
DESKTOP = {'w': 900, 'h': 400, 'm': 48, 'base': 300, 'rise': 150}
PHONE = {'w': 420, 'h': 440, 'm': 24, 'base': 300, 'rise': 140}


def weekly(days):
    """[(first day, total)] for whole weeks ending on the latest day."""
    ordered = sorted(days)
    skip = len(ordered) % 7
    return [(ordered[i], sum(days[d] for d in ordered[i:i + 7])) for i in range(skip, len(ordered), 7)]


def _header(total, box):
    kicker = path(semi, 'ACTIVITY', box['m'], 40, 13, AMBER)[0]
    head, end = path(bold, total, box['m'] - 4, 100, 68, FG)
    if box is DESKTOP:
        return kicker + head + path(semi, 'contributions in the last year', end + 16, 100, 18, MUTED)[0]
    return kicker + head + path(semi, 'contributions in the last year', box['m'], 130, 16, MUTED)[0]


def _chart(weeks, box):
    top = max(total for _, total in weeks) or 1
    span = box['w'] - 2 * box['m']
    # square root keeps the quiet weeks visible next to the busiest one
    pts = [(box['m'] + i * span / (len(weeks) - 1), box['base'] - (total / top) ** .5 * box['rise'])
           for i, (_, total) in enumerate(weeks)]
    route = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    drops = ''.join(f'M{x:.1f} {y:.1f}V{box["base"] + 12}' for x, y in pts)
    web = ''.join(f'M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}' for a, b in zip(pts, pts[3:]))
    nodes = ''.join(
        f'<circle class="n" style="animation-delay:{.3 + i * .035:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="{2 + 2.6 * total / top:.1f}"/>'
        for i, ((x, y), (_, total)) in enumerate(zip(pts, weeks)))
    every = 2 if box is DESKTOP else 3
    months = ''.join(path(semi, day.strftime('%b').upper(), pts[i][0] - 10, box['base'] + 34, 11, MUTED)[0]
                     for i, (day, _) in enumerate(weeks)
                     if day.day <= 7 and day.month % every == 1 and pts[i][0] < box['w'] - box['m'] - 14)
    best = max(range(len(weeks)), key=lambda i: weeks[i][1])
    x, y = pts[best]
    peak = path(semi, f'best week: {weeks[best][1]:,}', min(max(x - 120, box['m']), box['w'] - 160), y - 10, 13, FG)[0]
    return (f'<path class="s" d="{drops}" stroke="{EMBER}" stroke-opacity=".16" fill="none"/>'
            f'<path class="s" d="{web}" stroke="{AMBER}" stroke-opacity=".22" fill="none"/>'
            f'<path class="r" pathLength="1" d="{route}" stroke="url(#g)" stroke-width="2.4" stroke-linejoin="round" fill="none"/>'
            f'{nodes}<g class="s">{peak}</g>{months}')


def _stats(items, box):
    rule = f'<path d="M{box["m"]} {box["base"] + 48}H{box["w"] - box["m"]}" stroke="#ffffff" stroke-opacity=".09"/>'
    out, x = rule, box['m']
    for value, name in items:
        if box is DESKTOP:
            number, after = path(bold, value, x, box['base'] + 76, 24, EMBER)
            label, after = path(semi, name, after + 8, box['base'] + 76, 14, MUTED)
            x = after + 44
        else:
            number = path(bold, value, x, box['base'] + 90, 28, EMBER)[0]
            label = path(semi, name, x, box['base'] + 112, 13, MUTED)[0]
            x += 134
        out += number + label
    return out


def card(data, box):
    total = f'{sum(data["days"].values()):,}'
    items = [(f'{data["pull_requests"]:,}', 'pull requests'), (f'{data["public_repos"]:,}', 'public repos'),
             (str(sum(1 for c in data['days'].values() if c)), 'active days')]
    w, h = box['w'], box['h']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{total} contributions in the last year">
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="{box["m"]}" y1="0" x2="{w - box["m"]}" y2="0"><stop stop-color="{RED}"/><stop offset=".55" stop-color="{EMBER}"/><stop offset="1" stop-color="#ffd2b0"/></linearGradient></defs>
<style>
.r{{stroke-dasharray:1;animation:draw 2.4s ease both}}
.n{{fill:{AMBER};animation:show .4s ease both}}
.s{{animation:show 1s ease 2s both}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes show{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.r,.n,.s{{animation:none}}}}
</style>
<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>
{_header(total, box)}{_chart(weekly(data['days']), box)}{_stats(items, box)}</svg>'''
