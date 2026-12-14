/** WarrantyMate's framework-free domain layer. Dates are calendar dates, not instants. */
export const CATEGORIES = Object.freeze(['Digital devices', 'Home appliances', 'Personal items', 'Other']);
export const STORAGE_KEY = 'warrantymate.v1';
export const MAX_PRODUCTS = 2000;
export const MAX_BACKUP_BYTES = 5 * 1024 * 1024;
const DAY = 86400000;

export function localDate(date = new Date()) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}

export function parseDate(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return null;
  const [year, month, day] = value.split('-').map(Number);
  if (year < 1900 || year > 9999 || month < 1 || month > 12 || day < 1) return null;
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return { year, month, day, ordinal: date.getTime() / DAY };
}

/** Add calendar months, clamping 31 January + 1 month to the last day of February. */
export function addMonths(value, months) {
  const parsed = parseDate(value);
  if (!parsed || !Number.isInteger(months)) throw new Error('A valid date and whole calendar months are required.');
  const target = new Date(Date.UTC(parsed.year, parsed.month - 1 + months, 1));
  const year = target.getUTCFullYear();
  if (year < 1900 || year > 9999) throw new Error('Calculated expiration must be between 1900 and 9999.');
  const month = target.getUTCMonth();
  const lastDay = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  return `${year}-${String(month + 1).padStart(2, '0')}-${String(Math.min(parsed.day, lastDay)).padStart(2, '0')}`;
}

export function addDays(value, days) {
  const parsed = parseDate(value);
  if (!parsed || !Number.isInteger(days)) throw new Error('A valid date and whole days are required.');
  const date = new Date((parsed.ordinal + days) * DAY);
  return `${date.getUTCFullYear()}-${String(date.getUTCMonth() + 1).padStart(2, '0')}-${String(date.getUTCDate()).padStart(2, '0')}`;
}

export function warrantyInfo(product, today = localDate()) {
  const expiryDate = addMonths(product.purchaseDate, product.warrantyMonths);
  const now = parseDate(today);
  if (!now) throw new Error('Today must be a valid calendar date.');
  const remainingDays = parseDate(expiryDate).ordinal - now.ordinal;
  const status = remainingDays < 0 ? 'Expired' : remainingDays <= product.reminderDays ? 'Expiring Soon' : 'Active';
  return { expiryDate, remainingDays, status };
}

function integer(value) {
  if (typeof value === 'number') return Number.isInteger(value) ? value : NaN;
  if (typeof value !== 'string' || !/^\d+$/.test(value.trim())) return NaN;
  return Number(value.trim());
}

function validTimestamp(value) {
  return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}T/.test(value) && Number.isFinite(Date.parse(value));
}

/** Return sanitized known fields only. Do not use this function to mutate existing data. */
export function validateProduct(input, { today = localDate(), requireId = false } = {}) {
  const errors = {};
  if (!input || typeof input !== 'object' || Array.isArray(input)) return { ok: false, errors: { record: 'A product must be an object.' } };
  const name = typeof input.name === 'string' ? input.name.trim() : '';
  if (!name || name.length > 100) errors.name = 'Enter a product name between 1 and 100 characters.';
  const category = input.category;
  if (!CATEGORIES.includes(category)) errors.category = 'Choose a product category.';
  const purchaseDate = input.purchaseDate;
  const parsed = parseDate(purchaseDate);
  if (!parsed) errors.purchaseDate = 'Enter a valid purchase date (1900 or later).';
  else if (purchaseDate > today) errors.purchaseDate = 'The purchase date cannot be in the future.';
  const warrantyMonths = integer(input.warrantyMonths);
  if (!Number.isInteger(warrantyMonths) || warrantyMonths < 1 || warrantyMonths > 1200) errors.warrantyMonths = 'Enter 1–1200 whole months.';
  else if (parsed) {
    try { addMonths(purchaseDate, warrantyMonths); } catch { errors.warrantyMonths = 'The calculated expiration date is outside the supported range.'; }
  }
  const reminderDays = input.reminderDays === undefined ? 7 : integer(input.reminderDays);
  if (!Number.isInteger(reminderDays) || reminderDays < 0 || reminderDays > 3650) errors.reminderDays = 'Enter 0–3650 whole days. Use 0 for a reminder on the expiry day.';
  const optional = {};
  for (const [field, max] of [['brand', 100], ['channel', 100], ['notes', 2000]]) {
    const raw = input[field] ?? '';
    optional[field] = typeof raw === 'string' ? raw.trim() : '';
    if (typeof raw !== 'string' || optional[field].length > max) errors[field] = `Use text up to ${max} characters.`;
  }
  const rawPrice = input.price ?? '';
  const price = typeof rawPrice === 'number' ? String(rawPrice) : typeof rawPrice === 'string' ? rawPrice.trim() : '';
  if ((typeof rawPrice !== 'number' && typeof rawPrice !== 'string') || (price !== '' && (!/^\d+(\.\d{1,2})?$/.test(price) || !Number.isFinite(Number(price)) || Number(price) > 999999999))) {
    errors.price = 'Enter a nonnegative amount with up to two decimal places, or leave it blank.';
  }
  const id = input.id;
  if ((requireId || id !== undefined) && (typeof id !== 'string' || !/^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$/.test(id))) errors.id = 'The product ID is missing or invalid.';
  for (const field of ['createdAt', 'updatedAt']) {
    if (input[field] !== undefined && !validTimestamp(input[field])) errors[field] = 'The record timestamp is invalid.';
  }
  const now = new Date().toISOString();
  return {
    ok: Object.keys(errors).length === 0,
    errors,
    value: { id, name, category, purchaseDate, warrantyMonths, reminderDays, ...optional, price, createdAt: input.createdAt ?? now, updatedAt: input.updatedAt ?? now }
  };
}

export function makeBackup(products, date = new Date()) {
  return { format: 'warrantymate-backup', schemaVersion: 1, exportedAt: date.toISOString(), products };
}

/** Every committed collection must also fit the import limit in its exported format. */
export function serializeBackup(products, date = new Date()) {
  const serialized = JSON.stringify(makeBackup(products, date), null, 2);
  if (new TextEncoder().encode(serialized).byteLength > MAX_BACKUP_BYTES) {
    throw new Error('This collection would exceed the 5 MB backup limit. No changes were saved. Shorten long notes or export and remove older records before adding more.');
  }
  return serialized;
}

export function validateBackup(source, { today = localDate() } = {}) {
  let envelope;
  if (typeof source === 'string' && new TextEncoder().encode(source).byteLength > MAX_BACKUP_BYTES) return { ok: false, errors: ['The backup exceeds the 5 MB size limit.'] };
  try { envelope = typeof source === 'string' ? JSON.parse(source) : source; }
  catch { return { ok: false, errors: ['This file is not valid JSON. Choose a WarrantyMate JSON backup.'] }; }
  if (!envelope || typeof envelope !== 'object' || Array.isArray(envelope) || envelope.format !== 'warrantymate-backup' || envelope.schemaVersion !== 1 || !Array.isArray(envelope.products)) {
    return { ok: false, errors: ['The file must be a WarrantyMate backup with format “warrantymate-backup”, schemaVersion 1, and a products array.'] };
  }
  if (envelope.products.length > MAX_PRODUCTS) return { ok: false, errors: [`A backup can contain at most ${MAX_PRODUCTS} products.`] };
  if (envelope.exportedAt !== undefined && !validTimestamp(envelope.exportedAt)) return { ok: false, errors: ['The backup export timestamp is invalid.'] };
  const products = [];
  const errors = [];
  const seen = new Set();
  envelope.products.forEach((record, index) => {
    const result = validateProduct(record, { today, requireId: true });
    if (!result.ok) errors.push(`Record ${index + 1}: ${Object.values(result.errors).join(' ')}`);
    else if (seen.has(result.value.id)) errors.push(`Record ${index + 1}: Duplicate product ID.`);
    else { seen.add(result.value.id); products.push(result.value); }
  });
  return errors.length ? { ok: false, errors } : { ok: true, errors: [], products, exportedAt: envelope.exportedAt ?? null };
}

export function filterProducts(products, { query = '', category = '', status = '', sort = 'nearest' } = {}, today = localDate()) {
  const normalized = query.trim().toLocaleLowerCase();
  return products.filter(product =>
    (!normalized || product.name.toLocaleLowerCase().includes(normalized)) &&
    (!category || product.category === category) &&
    (!status || warrantyInfo(product, today).status === status)
  ).sort((a, b) => {
    if (sort === 'name') return a.name.localeCompare(b.name) || a.id.localeCompare(b.id);
    const difference = warrantyInfo(a, today).expiryDate.localeCompare(warrantyInfo(b, today).expiryDate);
    return (sort === 'latest' ? -difference : difference) || a.name.localeCompare(b.name);
  });
}

export function csvCell(value) {
  let text = String(value ?? '');
  // Text beginning with spreadsheet formula operators must stay text on opening.
  if (!(typeof value === 'number' && Number.isFinite(value)) && (/^[\s]*[=+\-@]/.test(text) || /^[\t\r\n]/.test(text))) text = `'${text}`;
  return `"${text.replaceAll('"', '""')}"`;
}

export function toCSV(products, today = localDate()) {
  const columns = ['Name', 'Category', 'Purchase date', 'Warranty months', 'Estimated expiry', 'Status', 'Remaining days', 'Reminder days', 'Brand', 'Purchase channel', 'Price (user currency)', 'Notes'];
  const rows = products.map(product => {
    const info = warrantyInfo(product, today);
    return [product.name, product.category, product.purchaseDate, product.warrantyMonths, info.expiryDate, info.status, info.remainingDays, product.reminderDays, product.brand, product.channel, product.price, product.notes].map(csvCell).join(',');
  });
  return '\uFEFF' + [columns.map(csvCell).join(','), ...rows].join('\r\n') + '\r\n';
}

export function demoProducts(today = localDate()) {
  const now = new Date().toISOString();
  const examples = [
    ['demo-earbuds', 'Wireless earbuds', 'Digital devices', 5, 12, 7, 'Sound Studio', 'Online store', '799.00', 'Fictional demo record. Order reference: DEMO-001.'],
    ['demo-washing-machine', 'Front-load washing machine', 'Home appliances', 18, 24, 30, 'HomeWorks', 'Appliance store', '3299.00', 'Fictional demo record. After-sales contact: see the original retailer receipt.'],
    ['demo-laptop', 'Everyday laptop', 'Digital devices', 240, 24, 7, 'Northstar', 'Brand website', '6799.00', 'Fictional demo record. Keep your original purchase receipt separately.'],
    ['demo-camera', 'Mirrorless camera', 'Personal items', 90, 12, 7, 'Fieldcraft', 'Camera store', '4499.00', 'Fictional demo record.'],
    ['demo-kettle', 'Electric kettle', 'Home appliances', -12, 12, 7, 'HomeWorks', 'Department store', '199.00', 'Fictional demo record.'],
    ['demo-watch', 'Everyday smartwatch', 'Digital devices', 2, 12, 7, 'Northstar', 'Online store', '1299.00', 'Fictional demo record.']
  ];
  return examples.map(([id, name, category, days, warrantyMonths, reminderDays, brand, channel, price, notes]) => ({ id, name, category, purchaseDate: addMonths(addDays(today, days), -warrantyMonths), warrantyMonths, reminderDays, brand, channel, price, notes, createdAt: now, updatedAt: now }));
}
