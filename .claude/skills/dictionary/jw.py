"""JW.org / WOL helpers for the dictionary skill. Run with: python3 -I jw.py <command> ...

  insight TITLE              print the Insight article URL for TITLE and its HTTP status
  text URL                   print the article text of a jw.org or wol.jw.org page
  search QUERY               print top WOL search hits (title + URL)
  batch COMPOSITE OUTDIR [--from ID | --ids ID,ID,...]
                             save article text for insight entries to OUTDIR/<id>.txt and
                             write OUTDIR/todo.json; default start is the entry marked href 'WIP'
"""
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

UA = 'Mozilla/5.0'
INSIGHT = 'https://www.jw.org/en/library/books/Insight-on-the-Scriptures/{}/'
WOL = 'https://wol.jw.org'
WOL_SEARCH = WOL + '/en/wol/s/r1/lp-e?q={}'


def get(url):
    r = subprocess.run(['curl', '-sL', '-A', UA, '-w', '\n%{http_code}', url],
                       capture_output=True, text=True)
    body, code = r.stdout.rsplit('\n', 1)
    return int(code or 0), body


def article_text(raw):
    a = raw.find('<article id="article"')
    if a < 0:
        return ''
    art = raw[a:raw.find('</article>', a)]
    art = re.sub(r'<(script|style)[\s\S]*?</\1>', '', art)
    art = re.sub(r'</(p|h\d|li|div)>', '\n', art)
    txt = html.unescape(re.sub(r'<[^>]+>', '', art))
    return re.sub(r'\n\s*\n+', '\n\n', txt).strip()


def insight_url(title):
    slug = re.sub(r'[^A-Za-z0-9]+', '-', title).strip('-')
    return INSIGHT.format('-'.join(p[:1].upper() + p[1:] for p in slug.split('-')))


def parse_insights(composite):
    s = open(composite).read()
    ins = s[:s.index('const examples')]
    out = []
    for m in re.finditer(r"\{\s*\n\s*id: '([^']+)',([\s\S]*?)\n\t\}", ins):
        body = m.group(2)

        def f(k):
            mm = re.search(k + r": (['\"])((?:\\.|(?!\1).)*)\1", body)
            return mm.group(2) if mm else ''
        out.append(dict(id=m.group(1), title=f('title'), description=f('description'),
                        source=f('source'), date=f('date'), href=f('href')))
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    if cmd == 'insight':
        url = insight_url(' '.join(argv[2:]))
        code, _ = get(url)
        print(code, url)
    elif cmd == 'text':
        code, raw = get(argv[2])
        if code != 200:
            print(f'HTTP {code}', file=sys.stderr)
            return 1
        print(article_text(raw))
    elif cmd == 'search':
        code, raw = get(WOL_SEARCH.format(urllib.parse.quote_plus(' '.join(argv[2:]))))
        seen = set()
        for href, title in re.findall(r'href="(/en/wol/d/r1/lp-e/[^"]+)"[^>]*>([^<]{1,120})', raw):
            url = WOL + html.unescape(href).split('?')[0]
            if url not in seen:
                seen.add(url)
                print(f'{html.unescape(title).strip()}\t{url}')
            if len(seen) >= 15:
                break
    elif cmd == 'batch':
        composite, outdir = argv[2], argv[3]
        os.makedirs(outdir, exist_ok=True)
        entries = parse_insights(composite)
        if '--ids' in argv:
            want = argv[argv.index('--ids') + 1].split(',')
            todo = [e for e in entries if e['id'] in want]
        else:
            start = argv[argv.index('--from') + 1] if '--from' in argv else \
                next((e['id'] for e in entries if e['href'] == 'WIP'), None)
            if not start:
                print('no WIP marker and no --from given', file=sys.stderr)
                return 1
            i = next(i for i, e in enumerate(entries) if e['id'] == start)
            todo = entries[i:]
        for e in todo:
            out = os.path.join(outdir, e['id'] + '.txt')
            if not (os.path.exists(out) and os.path.getsize(out) > 200):
                code, raw = get(e['source'] or insight_url(e['title']))
                open(out, 'w').write(article_text(raw) if code == 200 else '')
                print(e['id'], code, flush=True)
                time.sleep(0.8)
            e['page'] = out
            e['chars'] = os.path.getsize(out)
        json.dump(todo, open(os.path.join(outdir, 'todo.json'), 'w'), indent=1)
        print('entries', len(todo), 'empty pages', [e['id'] for e in todo if e['chars'] < 200])
        print(json.dumps([e['id'] for e in todo]))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
