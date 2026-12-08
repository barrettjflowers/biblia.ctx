// Parse every date in composite.ts with the site's parser and list the ones that fail.
// Run: npx tsx .claude/skills/dictionary/check-dates.ts [id ...]
import { composite } from '../../../src/lib/dataset/composite';
import { parseDateRange } from '../../../src/lib/dateUtils';

const only = new Set(process.argv.slice(2));
let bad = 0;
for (const e of composite) {
	if (only.size && !only.has(e.id)) continue;
	if (!e.date) continue;
	const r = parseDateRange(e.date);
	const mixed = /bce.*-.*\d+\s*ce$/i.test(e.date);
	const wrongEra = mixed && r && !(r.start < 0 && (r.end ?? 0) > 0);
	if (!r || wrongEra) {
		bad++;
		console.log(`${e.id}\t${e.date}\t${r ? 'mixed-era range parses as ' + JSON.stringify(r) : 'unparseable'}`);
	} else if (only.size) {
		console.log(`${e.id}\t${e.date}\t${JSON.stringify(r)}`);
	}
}
console.log(bad ? `${bad} problem date(s)` : 'all dates parse');
