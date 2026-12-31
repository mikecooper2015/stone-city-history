#!/usr/bin/env python3
"""Build the public site into site/ from data/entries.json.

An entry is shown only when both are true:
  - "checked_against_scan" is true
  - its "publish_at" time has passed (ISO 8601 with a UTC offset, for example
    "2027-01-01T08:00:00-06:00")
Entries whose time has not come are left out of the page entirely, and their
clippings are not copied, so nothing reaches the website early.

Netlify runs this on every deploy:  python3 tools/build.py
Set BUILD_NOW to an ISO time to preview the site as of that moment.
"""
import datetime as d, html, json, os, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.stonecityschoolhouse.com/"
LABEL = {'school': 'School', 'quarry': 'Quarries', 'church': 'Church', 'rail': 'Railroad',
         'sport': 'Sports', 'civic': 'Civic', 'social': 'Village life'}
MABBR = ['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MID = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
MNAME = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
         'October', 'November', 'December']
h = html.escape

OUT = ROOT / 'site'

def now():
    v = os.environ.get('BUILD_NOW')
    t = d.datetime.fromisoformat(v) if v else d.datetime.now(d.timezone.utc)
    return t if t.tzinfo else t.replace(tzinfo=d.timezone.utc)

def load(at):
    """Return (live entries, next release time or None)."""
    raw = json.loads((ROOT / 'data' / 'entries.json').read_text(encoding='utf-8'))
    out, waiting = [], []
    for i, e in enumerate(raw):
        try:
            if not e.get('checked_against_scan'):
                continue
            due = d.datetime.fromisoformat(e['publish_at'])
            if due.tzinfo is None:
                raise ValueError('publish_at needs a UTC offset')
            if due > at:
                waiting.append(due)
                continue
            e = dict(e, date=d.date.fromisoformat(e['date']))
            e['md'] = e['date'].strftime('%m%d')
            e['full'] = f"{MNAME[e['date'].month - 1]} {e['date'].day}, {e['date'].year}"
            for k in ('paper', 'page', 'summary', 'source', 'tags'):
                e[k]
            out.append(e)
        except Exception as err:
            print(f'skipped entry {i}: {err!r}')
    return sorted(out, key=lambda e: (e['md'], e['date'])), (min(waiting) if waiting else None)

def src(e, attr=''):
    return (f'<p class="src"{attr}><cite>{h(e["paper"])}</cite>, page {e["page"]}. '
            f'<a href="{h(e["source"])}">See the original page</a></p>')

def item(e):
    dd = e['date']
    clip = ''
    if e.get('clipping'):
        alt = f'Clipping from {e["paper"]}, {e["full"]}, page {e["page"]}'
        clip = (f'<figure class="clip"><a href="{h(e["clipping"])}"><img loading="lazy" '
                f'src="{h(e["clipping"])}" alt="{h(alt)}"></a></figure>')
    return (f'<li class="item" data-md="{e["md"]}" data-year="{dd.year}" data-tags="{" ".join(e["tags"])}" '
            f'data-full="{e["full"]}"><div class="when"><span class="d">{MABBR[dd.month - 1]} {dd.day}</span>'
            f'<span class="y">{dd.year}</span></div><div class="what"><p class="txt">{h(e["summary"])}</p>'
            f'{src(e)}{clip}</div></li>')

ABOUT = ('<section class="about" aria-label="About this archive">'
         '<div><h3>From the county papers</h3><p>Every entry comes from a newspaper that covered the village, '
         'chiefly The Anamosa Eureka and The Anamosa Journal, in the years around 1900.</p></div>'
         '<div><h3>Matched to the day</h3><p>Each calendar date is paired with an issue printed on that exact '
         'date, so a January 1 entry comes from a January 1 paper.</p></div>'
         '<div><h3>Shown with its source</h3><p>Each entry carries its clipping and a link to the full scanned '
         "page in the Jones County Genealogical Society's digital archive.</p></div></section>")

def build():
    at = now()
    E, next_due = load(at)
    t = (ROOT / 'tools' / 'template.html').read_text(encoding='utf-8')
    n = len(E)
    count = f'{n} day{"" if n == 1 else "s"} on file' if n else 'First pages in preparation'
    folio = (f'<p class="folio"><span><a href="{SITE}">Stone City Schoolhouse</a></span>'
             f'<span>Jones County, Iowa</span><span>{count}</span></p>')
    if not E:
        hero = ('<section class="today wrap" aria-labelledby="today-date"><div>'
                '<p class="kicker">Now in preparation</p>'
                '<h2 class="dateline" id="today-date"><span>365 days of Stone City</span></h2></div><div>'
                '<p class="lede">One entry for every day of the year, each drawn from a Jones County newspaper '
                'printed on that same date. Entries appear here as each one is checked against the original page.</p>'
                f'<p class="src">Follow the daily posts from the <a href="{SITE}">Stone City Schoolhouse</a>.</p>'
                '</div></section>')
        tools = ''
        main = f'<main class="wrap" id="timeline">{ABOUT}</main>'
    else:
        f = E[0]
        hero = ('<section class="today wrap" aria-labelledby="today-date"><div>'
                '<p class="kicker" id="today-kicker">From the file</p>'
                f'<h2 class="dateline" id="today-date"><span>{f["full"]}</span></h2></div><div>'
                f'<p class="lede" id="today-text">{h(f["summary"])}</p>'
                + src(f, ' id="today-src"') + '</div></section>')
        years = sorted({e['date'].year for e in E})
        used = [k for k in LABEL if any(k in e['tags'] for e in E)]
        months = sorted({e['date'].month for e in E})
        tools = ('<section class="tools wrap" aria-label="Filter the archive">'
                 '<div class="find"><label for="q">Search</label><input id="q" type="search" '
                 'placeholder="A name, a place, an event" autocomplete="off">'
                 f'<p id="count" aria-live="polite">{n} {"entry" if n == 1 else "entries"}</p></div>'
                 '<div class="chips" role="group" aria-label="Topic"><span>Topic</span>'
                 + ''.join(f'<button class="chip" type="button" data-tag="{k}" aria-pressed="false">{LABEL[k]}</button>' for k in used)
                 + '</div><div class="chips" role="group" aria-label="Year"><span>Year</span>'
                 + ''.join(f'<button class="chip" type="button" data-year="{y}" aria-pressed="false">{y}</button>' for y in years)
                 + '</div></section><nav class="months" aria-label="Jump to a month"><div class="wrap">'
                 + ''.join(f'<a href="#{MID[m - 1]}">{MABBR[m - 1].rstrip(".")}</a>' for m in months)
                 + '</div></nav>')
        secs = []
        for m in months:
            es = [e for e in E if e['date'].month == m]
            secs.append(f'<section class="month" id="{MID[m - 1]}"><h2><span>{MNAME[m - 1]}</span>'
                        f'<small>{len(es)} {"entry" if len(es) == 1 else "entries"}</small></h2>'
                        f'<ol class="items">{"".join(item(e) for e in es)}</ol></section>')
        main = ('<main class="wrap" id="timeline">' + ''.join(secs)
                + '<p class="none" id="none" hidden>Nothing on file matches that. Try a shorter search or clear a filter.</p>'
                + ABOUT + '</main>')
    page = (t.replace('%%FOLIO%%', folio).replace('%%HERO%%', hero)
             .replace('%%TOOLS%%', tools).replace('%%MAIN%%', main))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'data').mkdir(parents=True)
    (OUT / 'index.html').write_text(page, encoding='utf-8')
    for e in E:
        c = e.get('clipping')
        if c and not c.startswith('http'):
            src_file = (ROOT / c).resolve()
            if ROOT in src_file.parents and src_file.is_file():
                dst = OUT / c
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src_file, dst)
            else:
                print(f'missing clipping file: {c}')
    status = {'built_at': at.astimezone(d.timezone.utc).isoformat(timespec='seconds'),
              'live': n,
              'next_due': next_due.astimezone(d.timezone.utc).isoformat(timespec='seconds') if next_due else None}
    (OUT / 'data' / 'status.json').write_text(json.dumps(status) + '\n', encoding='utf-8')
    print(f'built site/ with {n} entries; next release: {status["next_due"]}')

if __name__ == '__main__':
    build()
