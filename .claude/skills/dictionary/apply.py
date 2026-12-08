"""Apply reviewed date/description changes to entries in composite.ts.

  python3 -I apply.py src/lib/dataset/composite.ts changes.json [--wip NEXT_ID]

changes.json: {"<id>": {"date": "c.50ce-56ce", "description": "..."}}
  date: new value ("" clears it); omit or null to keep.
  description: new value; omit, null or "" to keep.
Clears any href 'WIP' on changed entries. --wip NEXT_ID marks the next entry to audit.
"""
import json
import re
import sys


def esc(v):
    return "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"


def block(src, id_):
    return re.search(r"\{\s*\n\s*id: '" + re.escape(id_) + r"',[\s\S]*?\n\t\}", src)


def main(argv):
    path, changes = argv[1], json.load(open(argv[2]))
    s = open(path).read()
    changed, missing = 0, []
    for id_, c in changes.items():
        m = block(s, id_)
        if not m:
            missing.append(id_)
            continue
        old = m.group(0)
        new = old
        if c.get('date') is not None:
            new = re.sub(r"date: '[^']*'", lambda _: 'date: ' + esc(c['date']), new, count=1)
        if c.get('description'):
            new = re.sub(r"description: (['\"])(?:\\.|(?!\1).)*\1",
                         lambda _: 'description: ' + esc(c['description']), new, count=1)
        new = new.replace("href: 'WIP'", "href: ''")
        if new != old:
            changed += 1
            s = s[:m.start()] + new + s[m.end():]
    if '--wip' in argv:
        nxt = argv[argv.index('--wip') + 1]
        m = block(s, nxt)
        if m:
            s = s[:m.start()] + re.sub(r"href: '[^']*'", "href: 'WIP'", m.group(0), count=1) + s[m.end():]
        else:
            missing.append(nxt)
    open(path, 'w').write(s)
    print('changed', changed, 'missing', missing)
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
