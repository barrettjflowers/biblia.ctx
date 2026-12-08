---
name: dictionary
description: Add, update or audit entries and dates in the Bible dictionary (src/lib/dataset/composite.ts). Use when the user says "add <thing>" (a person, place, book, event or artifact such as the Rosetta Stone), asks to fix or check an entry's date, or to continue / resume the dictionary date audit. Sources in order: Insight on the Scriptures (jw.org), Watchtower Online Library, then secular scholarship as a cross-check.
---

# Dictionary entries

Read `.claude/skills/dictionary/rules.md` first. It holds the source order, chronology,
date format, entry shape and which array an entry goes in.

Helpers (run from the repo root, scratch files in the session scratchpad):

| Command | Does |
|---|---|
| `python3 -I .claude/skills/dictionary/jw.py insight "<Title>"` | Insight URL + HTTP status |
| `python3 -I .claude/skills/dictionary/jw.py text <url>` | article text of a jw.org / wol page |
| `python3 -I .claude/skills/dictionary/jw.py search "<query>"` | top WOL search hits |
| `python3 -I .claude/skills/dictionary/jw.py batch src/lib/dataset/composite.ts <dir> [--from id \| --ids a,b]` | page text + `todo.json` for audit |
| `python3 -I .claude/skills/dictionary/apply.py src/lib/dataset/composite.ts changes.json [--wip next-id]` | write reviewed dates/descriptions |
| `npx tsx .claude/skills/dictionary/check-dates.ts [id ...]` | parse dates with the site's parser |

## Add or update one entry ("add the Rosetta Stone")

1. `grep -n -i "<id or title>" src/lib/dataset/composite.ts`: an existing entry is updated in
   place, never duplicated.
2. `jw.py insight "<Title>"`. On 200, save `jw.py text <url>` to the scratchpad and find
   every dated statement about the subject.
3. No article, or no date for the subject: `jw.py search "<query>"`, then `jw.py text` the 2–3
   most relevant hits (follow `it-1`/`it-2` index refs to the Insight article they cite).
4. Cross-check with WebSearch (Wikipedia, Britannica, museum pages). Note the mainstream date.
5. Pick the date and write the description per `rules.md`. JW year wins when one exists.
6. Insert or update the entry in the array `rules.md` names; `source` = page the date came from.
7. `npx tsx .claude/skills/dictionary/check-dates.ts <id>`: must parse.
8. Report one table row: id, date, source used, mainstream date, note.
   Commit only when asked (AGENTS.md: bump the footer date in the same commit).

## Audit many entries (continue the audit)

1. `grep -n "href: 'WIP'" src/lib/dataset/composite.ts`: the marked entry is where the last
   audit stopped. Tell the user which entry that is.
2. `jw.py batch src/lib/dataset/composite.ts <scratchpad>/pages` (add `--from id` or `--ids`
   to scope). It prints the id list as JSON on its last line.
3. Run the saved workflow (this skill is the user's opt-in):
   `Workflow({name: 'audit-insight-dates', args: {ids: [...], workdir: '<scratchpad>/pages'}})`.
   It extracts from Insight (WOL fallback), then verifies against secular sources, 5 entries
   per agent. Over ~200 entries, run it in slices.
4. From the result build `changes.json` (`{id: {date, description}}`) with only real changes.
   Show the user a table: id | old | new | basis | mainstream | note. List `disputed`
   and low-confidence entries separately for a decision.
5. After approval: `apply.py ... changes.json`, plus `--wip <next-id>` if the audit is partial.
6. `npx tsx .claude/skills/dictionary/check-dates.ts` and `npm run check`.
7. Commit only when asked, in the style "validate dates <first> through <last> against Insight
   sources", with the footer date bumped.
