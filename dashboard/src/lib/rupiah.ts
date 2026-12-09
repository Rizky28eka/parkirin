/** Memformat bilangan bulat rupiah, misalnya 15000 menjadi "Rp 15.000". */
export function formatRupiah(amount: number): string {
	if (!Number.isInteger(amount)) throw new Error('Rupiah harus bilangan bulat');
	const sign = amount < 0 ? '-' : '';
	const digits = Math.abs(amount).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
	return `${sign}Rp ${digits}`;
}
