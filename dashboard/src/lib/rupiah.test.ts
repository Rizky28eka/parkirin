import { describe, expect, it } from 'vitest';
import { formatRupiah } from './rupiah';

describe('formatRupiah', () => {
	it('memakai titik sebagai pemisah ribuan', () => {
		expect(formatRupiah(15000)).toBe('Rp 15.000');
		expect(formatRupiah(0)).toBe('Rp 0');
	});
	it('menolak pecahan', () => {
		expect(() => formatRupiah(1.5)).toThrow();
	});
});
