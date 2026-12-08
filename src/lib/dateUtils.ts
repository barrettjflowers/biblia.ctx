export function parseYear(dateStr: string | undefined | null): number | null {
	const range = parseDateRange(dateStr);
	return range?.start ?? null;
}

export function parseDateRange(
	dateStr: string | undefined | null
): { start: number; end?: number; circa?: boolean } | null {
	if (!dateStr || typeof dateStr !== 'string') return null;

	let working = dateStr.toLowerCase().replace(/[.\s]/g, '');

	const isBce = working.endsWith('bce');
	const isCe = working.endsWith('ce');

	if (!isBce && !isCe) {
		const yearWordMatch = working.match(/year\s*(\d+)/i);
		if (yearWordMatch) {
			const year = parseInt(yearWordMatch[1], 10);
			return { start: working.includes('bce') ? -year : year };
		}
		return null;
	}

	// Each endpoint carries its own era ("31bce-117ce"); one without a suffix takes the final era.
	const circa = /^c/.test(working);
	const years = working
		.split('-')
		.map((p) => {
			const bce = p.endsWith('bce') || (isBce && !p.endsWith('ce'));
			const n = parseInt(p.replace(/^c+/, ''), 10);
			return isNaN(n) ? null : bce ? -n : n;
		})
		.filter((n): n is number => n !== null);
	if (years.length === 0) return null;

	if (years.length === 1) return { start: years[0], circa };

	const start = years[0];
	const end = years[years.length - 1];
	return { start: Math.min(start, end), end: Math.max(start, end), circa };
}

export function isWithinRange(
	dateStr: string | undefined | null,
	referenceYear: number,
	contextYears: number
): boolean {
	const range = parseDateRange(dateStr);
	if (!range) return false;
	const lo = referenceYear - contextYears;
	const hi = referenceYear + contextYears;
	if (range.end !== undefined) {
		return range.start <= hi && range.end >= lo;
	}
	return range.start >= lo && range.start <= hi;
}
