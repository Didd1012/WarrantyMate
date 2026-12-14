import test from 'node:test';
import assert from 'node:assert/strict';
import { addMonths, addDays, parseDate, warrantyInfo, validateProduct, validateBackup, makeBackup, serializeBackup, filterProducts, toCSV, csvCell, demoProducts } from '../src/core.js';

const today = '2026-12-14';
const base = { id: 'example-1', name: 'Laptop', category: 'Digital devices', purchaseDate: '2025-12-20', warrantyMonths: 12, reminderDays: 7, brand: '', channel: '', price: '', notes: '' };

test('calendar-month expiry clamps month ends and leap days', () => {
  assert.equal(addMonths('2025-01-31', 1), '2025-02-28');
  assert.equal(addMonths('2024-01-31', 1), '2024-02-29');
  assert.equal(addMonths('2024-02-29', 12), '2025-02-28');
  assert.equal(addMonths('2026-12-14', 12), '2027-12-14');
  assert.equal(addMonths('2026-12-14', -12), '2025-12-14');
});

test('invalid calendar dates and unsupported years do not normalize silently', () => {
  assert.equal(parseDate('2025-02-29'), null);
  assert.equal(parseDate('2026-04-31'), null);
  assert.equal(parseDate('2026-1-01'), null);
  assert.equal(parseDate('1899-12-31'), null);
  assert.throws(() => addMonths('9999-12-31', 1));
});

test('local calendar day arithmetic is unaffected by DST-sized days', () => {
  assert.equal(addDays('2026-03-08', 1), '2026-03-09');
  assert.equal(addDays('2026-11-01', 1), '2026-11-02');
  assert.equal(warrantyInfo({ ...base, purchaseDate: '2025-03-09' }, '2026-03-08').remainingDays, 1);
});

test('status includes threshold boundary and expiry day, then becomes expired', () => {
  assert.equal(warrantyInfo(base, '2026-12-12').status, 'Active');
  assert.equal(warrantyInfo(base, '2026-12-13').status, 'Expiring Soon');
  assert.equal(warrantyInfo({ ...base, reminderDays: 0 }, '2026-12-20').status, 'Expiring Soon');
  assert.equal(warrantyInfo(base, '2026-12-20').remainingDays, 0);
  assert.equal(warrantyInfo(base, '2026-12-21').status, 'Expired');
});

test('product validation preserves optionality and rejects malformed required values', () => {
  const result = validateProduct({ ...base, name: '  Laptop  ', warrantyMonths: '12', reminderDays: '0' }, { today });
  assert.equal(result.ok, true);
  assert.equal(result.value.name, 'Laptop');
  assert.equal(result.value.reminderDays, 0);
  for (const patch of [{ name: '  ' }, { category: 'Unrecognized' }, { purchaseDate: '2027-01-01' }, { warrantyMonths: 0 }, { warrantyMonths: '1.5' }, { reminderDays: '' }, { price: '-1' }, { notes: 'x'.repeat(2001) }]) {
    assert.equal(validateProduct({ ...base, ...patch }, { today }).ok, false, JSON.stringify(patch));
  }
});

test('JSON backup round trip retains records and normalizes only known fields', () => {
  const source = { ...base, extra: '<script>alert(1)</script>', price: 100 };
  const result = validateBackup(JSON.stringify(makeBackup([source])), { today });
  assert.equal(result.ok, true);
  assert.equal(result.products[0].price, '100');
  assert.equal(result.products[0].extra, undefined);
  assert.equal(result.products[0].name, 'Laptop');
});

test('backup validation is all-or-nothing and does not mutate its input envelope', () => {
  const invalid = makeBackup([structuredClone(base), { ...base, id: 'bad', warrantyMonths: -12 }]);
  const before = JSON.stringify(invalid);
  invalid.products.forEach(Object.freeze);
  Object.freeze(invalid.products);
  Object.freeze(invalid);
  const result = validateBackup(invalid, { today });
  assert.equal(result.ok, false);
  assert.equal(result.products, undefined);
  assert.equal(JSON.stringify(invalid), before);
  assert.equal(validateBackup(makeBackup([base, base]), { today }).ok, false);
  assert.equal(validateBackup('{broken', { today }).ok, false);
  assert.equal(validateBackup({ ...makeBackup([]), schemaVersion: 2 }, { today }).ok, false);
  assert.equal(validateBackup(makeBackup([]), { today }).ok, true);
});

test('export size limit counts UTF-8 bytes and preserves re-importability', () => {
  const records = Array.from({ length: 1000 }, (_, index) => ({ ...base, id: `sample-${index}`, notes: '保'.repeat(2000) }));
  assert.throws(() => serializeBackup(records), /5 MB backup limit/);
  const serialized = serializeBackup(records.slice(0, 20));
  assert.equal(validateBackup(serialized, { today }).ok, true);
  assert.equal(validateBackup(serialized, { today }).products.length, 20);
});

test('search, category, status and sort compose without changing input order', () => {
  const products = demoProducts(today);
  const before = products.map(p => p.id);
  assert.equal(filterProducts(products, { query: '  WIRELESS  ', status: 'Expiring Soon' }, today).length, 1);
  assert.equal(filterProducts(products, { category: 'Home appliances', status: 'Expiring Soon' }, today)[0].id, 'demo-washing-machine');
  assert.equal(filterProducts(products, { query: 'not found' }, today).length, 0);
  const sorted = filterProducts(products, { sort: 'latest' }, today);
  assert.ok(warrantyInfo(sorted[0], today).expiryDate >= warrantyInfo(sorted.at(-1), today).expiryDate);
  assert.deepEqual(products.map(p => p.id), before);
});

test('CSV quotes commas, newlines and double quotes, and neutralizes formulas', () => {
  assert.equal(csvCell('a,"b"\nc'), '"a,""b""\nc"');
  assert.equal(csvCell('=1+1'), '"\'=1+1"');
  assert.equal(csvCell(' @SUM(A1)'), '"\' @SUM(A1)"');
  assert.equal(csvCell(-12), '"-12"');
  const output = toCSV([{ ...base, name: '=HYPERLINK("bad")', notes: 'two\nlines' }], today);
  assert.ok(output.startsWith('\uFEFF"Name"'));
  assert.ok(output.includes('"\'=HYPERLINK(""bad"")"'));
  assert.ok(output.includes('"two\nlines"'));
});

test('demo dataset contains six valid fictional products and all three statuses', () => {
  const demo = demoProducts(today);
  assert.equal(demo.length, 6);
  assert.ok(demo.every(p => validateProduct(p, { today, requireId: true }).ok));
  assert.deepEqual(new Set(demo.map(p => warrantyInfo(p, today).status)), new Set(['Active', 'Expiring Soon', 'Expired']));
});
