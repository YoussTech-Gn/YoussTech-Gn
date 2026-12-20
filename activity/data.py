"""Public GitHub numbers for one user: what any visitor of the profile can see."""
import json
import os
import re
from datetime import date
from urllib.request import Request, urlopen

USER = 'YoussTech-Gn'


def _get(url, headers=None):
    request = Request(url, headers={'User-Agent': 'profile-activity-card', **(headers or {})})
    with urlopen(request, timeout=30) as response:
        return response.read().decode('utf-8')


def _api(path):
    token = os.environ.get('GITHUB_TOKEN')
    headers = {'Authorization': f'Bearer {token}'} if token else {}
    return json.loads(_get(f'https://api.github.com/{path}', headers))


def parse_calendar(page):
    """{date: contributions} from the public contributions page."""
    days = {cell: day for day, cell in re.findall(r'data-date="([\d-]+)" id="([\w-]+)"', page)}
    tips = re.findall(r'<tool-tip[^>]*for="([\w-]+)"[^>]*>\s*([\d,]+|No) contribution', page)
    return {date.fromisoformat(days[c]): 0 if n == 'No' else int(n.replace(',', '')) for c, n in tips if c in days}


def fetch():
    counts = parse_calendar(_get(f'https://github.com/users/{USER}/contributions',
                                 {'X-Requested-With': 'XMLHttpRequest'}))
    # Keep yesterday's card rather than draw a wrong one if GitHub changes the page.
    if len(counts) < 300:
        raise RuntimeError(f'only {len(counts)} days found in the contributions page')
    return {
        'days': counts,
        'pull_requests': _api(f'search/issues?q=author:{USER}+type:pr+is:public&per_page=1')['total_count'],
        'public_repos': _api(f'users/{USER}')['public_repos'],
    }
