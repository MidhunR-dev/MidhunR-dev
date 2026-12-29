"""Draws assets/stats.svg from live GitHub data.

  python scripts/stats.py              needs GITHUB_TOKEN and GH_USER
  python scripts/stats.py --empty      placeholder used before the first run
  python scripts/stats.py --file x.json   use a saved API response
"""
import json, os, sys, urllib.request
from pathlib import Path
from lib import *

OUT = Path(__file__).parent.parent / 'assets' / 'stats.svg'
RAMP = {'NONE': '#EBEDF0', 'FIRST_QUARTILE': '#9BE9A8', 'SECOND_QUARTILE': '#40C463',
        'THIRD_QUARTILE': '#30A14E', 'FOURTH_QUARTILE': '#216E39'}
QUERY = '''query($login:String!,$after:String){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{contributionCount contributionLevel weekday date}}}}
 repositories(first:100,after:$after,ownerAffiliations:OWNER,privacy:PUBLIC){
  totalCount pageInfo{hasNextPage endCursor}
  nodes{isFork stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}'''


def ask(login, token):
    user, nodes, after = None, [], None
    while True:
        body = json.dumps({'query': QUERY, 'variables': {'login': login, 'after': after}}).encode()
        req = urllib.request.Request('https://api.github.com/graphql', body,
                                     {'Authorization': f'bearer {token}', 'User-Agent': 'readme-stats'})
        with urllib.request.urlopen(req, timeout=30) as r:
            res = json.load(r)
        if res.get('errors') or not res['data']['user']:
            sys.exit(f"GitHub API error: {res.get('errors') or 'user not found'}")
        user = res['data']['user']
        nodes += user['repositories']['nodes']
        page_info = user['repositories']['pageInfo']
        if not page_info['hasNextPage']:
            user['repositories']['nodes'] = nodes
            return user
        after = page_info['endCursor']


def summarise(user):
    cal = user['contributionsCollection']['contributionCalendar']
    days = [d for w in cal['weeks'] for d in w['contributionDays']]
    # today may still be empty: that does not break the streak yet
    past = days[:-1] if days and not days[-1]['contributionCount'] else days
    streak = 0
    for d in reversed(past):
        if not d['contributionCount']:
            break
        streak += 1
    sizes = {}
    for repo in user['repositories']['nodes']:
        if not repo['isFork']:
            for e in repo['languages']['edges']:
                sizes[e['node']['name']] = sizes.get(e['node']['name'], 0) + e['size']
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:3]
    return {'contrib': cal['totalContributions'], 'repos': user['repositories']['totalCount'],
            'stars': sum(r['stargazerCount'] for r in user['repositories']['nodes']), 'streak': streak,
            'langs': [(n, 100 * s / total) for n, s in top], 'weeks': cal['weeks']}


def draw(s):
    b = box(36, 34, 1120, 564, 24, CRM, 5, 9) + titlebar(34, 32, 1124, 'SYSTEM_MONITOR.EXE')
    tiles = (('contrib', 'contributions, past year', RED), ('repos', 'public repos', BLU),
             ('stars', 'stars earned', YEL), ('streak', 'day streak', GRN))
    for i, (k, label, c) in enumerate(tiles):
        x, y = 66 + (i % 2) * 262, 120 + (i // 2) * 122
        n = f'{s[k]:,}' if s else '--'
        b += box(x, y, 240, 102, 18, WH, 4, 5)
        b += f'<circle cx="{x+212}" cy="{y+26}" r="9" fill="{c}" stroke="{INK}" stroke-width="3"/>'
        b += text(n, x + 20, y + 58, min(48, 48 * 165 / width(n, 48, ls=-1)), ls=-1) + text(label, x + 21, y + 85, 16.5, f='b')
    b += box(600, 120, 522, 224, 18, WH, 4, 5) + text('Languages', 624, 157, 23)
    langs = s['langs'] if s else []
    if not langs:
        b += text('No code to show yet' if s else 'Waiting for the first update', 624, 235, 20, f='b')
    for i, (name, v) in enumerate(langs):
        y, w = 180 + i * 50, max(8, 270 * v / langs[0][1])
        b += text(name, 624, y + 22, min(19, 19 * 116 / width(name, 19, 'b')), f='b')
        b += f'<path d="M752 {y}h{w-5:.1f}a5 5 0 0 1 5 5v20a5 5 0 0 1-5 5h{5-w:.1f}z" fill="{BLU}"/>'
        b += text(f'{v:.0f}%' if v >= 1 else '<1%', 752 + w + 12, y + 22, 19, f='b')
    if langs:
        b += f'<path d="M751 174V{180+len(langs)*50-14}" stroke="{INK}" stroke-width="3"/>'
    b += box(66, 370, 1056, 196, 18, WH, 4, 5) + text('Last 12 months', 90, 405, 23)
    b += text('Less', 934, 403, 16, f='b') + text('More', 1098, 403, 16, f='b', anchor='end')
    b += ''.join(f'<rect x="{975+i*16.5}" y="390" width="14" height="14" rx="3" fill="{c}"/>' for i, c in enumerate(RAMP.values()))
    weeks = s['weeks'][-53:] if s else [{'contributionDays': [{'weekday': d, 'contributionLevel': 'NONE'} for d in range(7)]}] * 53
    for w, week in enumerate(weeks):
        for d in week['contributionDays']:
            b += f'<rect x="{90+w*19.1:.1f}" y="{424+d["weekday"]*18.4:.1f}" width="16" height="16" rx="3.5" fill="{RAMP[d["contributionLevel"]]}"/>'
    label = (f"GitHub stats: {s['contrib']} contributions in the past year, {s['repos']} public repos, "
             f"{s['stars']} stars, {s['streak']} day streak.") if s else 'GitHub stats, waiting for the first update.'
    circles = '<circle cx="60" cy="540" r="150"/><circle cx="1150" cy="60" r="130"/>'
    OUT.write_text(svg(1200, 640, page(640, b, circles), label), encoding='utf-8')


if '--empty' in sys.argv:
    draw(None)
elif '--file' in sys.argv:
    draw(summarise(json.loads(Path(sys.argv[-1]).read_text())))
else:
    draw(summarise(ask(os.environ['GH_USER'], os.environ['GITHUB_TOKEN'])))
