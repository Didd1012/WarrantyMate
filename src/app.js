import { CATEGORIES, STORAGE_KEY, MAX_PRODUCTS, MAX_BACKUP_BYTES, localDate, parseDate, warrantyInfo, validateProduct, validateBackup, serializeBackup, filterProducts, toCSV, demoProducts } from './core.js';

const app = document.querySelector('#app');
const toast = document.querySelector('#toast');
const dialog = document.querySelector('#confirm-dialog');
let products = [];
let storageSnapshot = null;
let storageProblem = '';
let corruptStorage = false;
let dirty = false;
let today = localDate();
let toastTimer;
let pendingImport = null;
let importSequence = 0;
let filters = { query: '', category: '', status: '', sort: 'nearest' };
let renderedHash = location.hash || '#dashboard';

const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const icons = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  box: '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="M3 8v9l9 5 9-5V8M12 13v9M7.5 5.5l9 5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  shield: '<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  warning: '<path d="m12 3 10 18H2L12 3Z"/><path d="M12 9v5M12 17h.01"/>',
  archive: '<rect x="3" y="4" width="18" height="4" rx="1"/><path d="M5 8v12h14V8M10 12h4"/>',
  spark: '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z"/>',
  arrow: '<path d="M5 12h14m-5-5 5 5-5 5"/>',
  chevron: '<path d="m9 5 7 7-7 7"/>',
  back: '<path d="M19 12H5m5-5-5 5 5 5"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
  laptop: '<rect x="5" y="4" width="14" height="12" rx="2"/><path d="m5 16-3 4h20l-3-4M10 20h4"/>',
  home: '<path d="m3 11 9-8 9 8M5 9v12h14V9M9 21v-7h6v7"/>',
  bag: '<rect x="4" y="7" width="16" height="14" rx="2"/><path d="M9 7V5a3 3 0 0 1 6 0v2"/>',
  bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 7 3 9H3c0-2 3-2 3-9ZM10 21h4"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
  upload: '<path d="M12 16V4m-5 5 5-5 5 5M4 16v5h16v-5"/>',
  file: '<path d="M14 2H5v20h14V7l-5-5Z"/><path d="M14 2v6h5M8 13h8M8 17h6"/>',
  edit: '<path d="m14 5 5 5M4 20l5-1L21 7l-5-5L4 14v6Z"/>',
  trash: '<path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/>',
  lock: '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M7 14h2M12 14h2M7 18h2"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>'
};
const icon = (name, cls = '') => `<svg class="icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name] ?? icons.box}</svg>`;
const categoryIcon = category => ({ 'Digital devices': 'laptop', 'Home appliances': 'home', 'Personal items': 'bag', 'Other': 'box' }[category] ?? 'box');
const statusClass = status => ({ Active: 'active', 'Expiring Soon': 'soon', Expired: 'expired' }[status]);
function badge(status) { return `<span class="status-badge ${statusClass(status)}"><span class="status-dot" aria-hidden="true"></span>${escapeHTML(status)}</span>`; }
function dateLabel(value, short = false) {
  const p = parseDate(value);
  if (!p) return '—';
  return new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: short ? 'short' : 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(Date.UTC(p.year, p.month - 1, p.day)));
}
function daysLabel(days) { return days < 0 ? `${Math.abs(days)} ${Math.abs(days) === 1 ? 'day' : 'days'} ago` : days === 0 ? 'Expires today' : `${days} ${days === 1 ? 'day' : 'days'} left`; }
function productIcon(product, large = false) { return `<span class="product-icon ${large ? 'large' : ''} ${product.category === 'Home appliances' ? 'appliance' : product.category === 'Personal items' ? 'personal' : ''}">${icon(categoryIcon(product.category))}</span>`; }

function loadStorage() {
  try {
    storageSnapshot = localStorage.getItem(STORAGE_KEY);
    if (storageSnapshot === null) { products = []; return; }
    const result = validateBackup(storageSnapshot, { today });
    if (!result.ok) { corruptStorage = true; storageProblem = 'Saved data could not be read. Your existing browser data has been left untouched. Restore a valid JSON backup to replace it.'; return; }
    products = result.products;
  } catch { storageProblem = 'Browser storage is unavailable. Changes cannot be saved here. Check browser privacy settings or open this app in a regular browser window.'; }
}

function persist(next, { replace = false } = {}) {
  if (corruptStorage && !replace) throw new Error('Existing browser data could not be read. Restore a valid backup before adding or changing records.');
  const serialized = serializeBackup(next);
  try {
    const current = localStorage.getItem(STORAGE_KEY);
    if (!replace && current !== storageSnapshot) throw new Error('CONCURRENT_EDIT');
    localStorage.setItem(STORAGE_KEY, serialized);
  } catch (error) {
    if (error.message === 'CONCURRENT_EDIT') throw new Error('Records changed in another tab. Export your current records if needed, then reload before saving. Your entries are still here.');
    throw new Error('This browser could not save the change. Storage may be blocked or full. Your existing records were not replaced; export a backup before changing browser settings.');
  }
  storageSnapshot = serialized;
  products = next;
  corruptStorage = false;
  storageProblem = '';
}

function notify(message, isError = false) {
  clearTimeout(toastTimer);
  toast.className = `toast visible ${isError ? 'error' : ''}`;
  toast.textContent = message;
  toastTimer = setTimeout(() => { toast.className = 'toast'; toast.textContent = ''; }, isError ? 12000 : 6500);
}

async function confirmAction({ title, message, detail = '', confirmLabel = 'Confirm', danger = true }) {
  if (dialog.open) return false;
  document.querySelector('#dialog-content').innerHTML = `<span class="dialog-icon ${danger ? 'danger' : ''}">${icon(danger ? 'warning' : 'upload')}</span><h2 id="dialog-title">${escapeHTML(title)}</h2><p id="dialog-description">${escapeHTML(message)}</p>${detail ? `<div class="dialog-detail">${detail}</div>` : ''}`;
  const confirm = document.querySelector('#dialog-confirm');
  confirm.textContent = confirmLabel;
  confirm.className = `button ${danger ? 'button-danger' : 'button-primary'}`;
  dialog.returnValue = '';
  dialog.showModal();
  dialog.querySelector('[value="cancel"]').focus();
  return new Promise(resolve => dialog.addEventListener('close', () => resolve(dialog.returnValue === 'confirm'), { once: true }));
}

function navItem(route, label, name, active, suffix = '') {
  return `<a class="nav-link ${active ? 'selected' : ''}" href="#${route}" ${active ? 'aria-current="page"' : ''}>${icon(name)}<span>${label}</span>${suffix}</a>`;
}

function shell(active, content) {
  app.innerHTML = `<div class="app-shell">
    <aside class="sidebar" aria-label="Application navigation">
      <a class="brand" href="#dashboard" aria-label="WarrantyMate dashboard"><span class="brand-mark">W<span></span></span><span><strong>WarrantyMate</strong><small>Less to remember.</small></span></a>
      <div class="nav-label">YOUR WORKSPACE</div>
      <nav class="main-nav" aria-label="Main navigation">
        ${navItem('dashboard', 'Dashboard', 'grid', active === 'dashboard')}
        ${navItem('products', 'My products', 'box', active === 'products')}
        ${navItem('add', 'Add product', 'plus', active === 'add')}
        <div class="nav-divider"></div>
        ${navItem('backup', 'Backups & data', 'archive', active === 'backup')}
        ${navItem('explore', 'Design previews', 'spark', active === 'explore', '<span class="nav-tag">L2</span>')}
      </nav>
      <div class="sidebar-bottom"><div class="local-card">${icon('lock')}<strong>Local by design.</strong><p>Your records stay in this browser. A backup keeps them within reach.</p><a href="#backup">Manage your data ${icon('arrow')}</a></div><p class="sidebar-version">A little peace of mind. <span>v1.0</span></p></div>
    </aside>
    <div class="workspace"><header class="topbar"><div class="workspace-label"><span class="mobile-brand">WarrantyMate</span><span class="desktop-workspace">${icon('shield')} Personal workspace</span></div><span class="local-indicator ${storageProblem ? 'storage-warning' : ''}"><span></span> ${storageProblem ? 'Storage needs attention' : 'Browser-only records'}</span></header>
      <main id="main" tabindex="-1">${storageProblem ? `<div class="notice error-notice" role="alert">${icon('warning')}<p>${escapeHTML(storageProblem)}</p></div>` : ''}${content}</main>
      <footer class="page-footer"><span>Designed around your everyday.</span><span>In-app reminders · Estimated warranty dates</span></footer>
    </div>
  </div>`;
  bindGlobal();
}

function heading(eyebrow, title, description, action = '') {
  return `<div class="page-heading"><div><p class="eyebrow">${eyebrow}</p><h1 tabindex="-1">${title}</h1><p class="page-description">${description}</p></div>${action}</div>`;
}

function metrics() {
  const counts = { Active: 0, 'Expiring Soon': 0, Expired: 0 };
  products.forEach(p => counts[warrantyInfo(p, today).status]++);
  return `<div class="metrics-grid" aria-label="Warranty overview">
    <button class="metric" data-filter="all"><span class="metric-label">All products ${icon('box')}</span><strong>${products.length}<span>records</span></strong><span class="metric-caption">Everything in one place ${icon('arrow')}</span></button>
    <button class="metric" data-filter="Active"><span class="metric-label">Active ${icon('shield')}</span><strong>${counts.Active}<span>products</span></strong><span class="metric-caption">Beyond the reminder window ${icon('arrow')}</span></button>
    <button class="metric attention" data-filter="Expiring Soon"><span class="metric-label">Expiring Soon ${icon('clock')}</span><strong>${counts['Expiring Soon']}<span>products</span></strong><span class="metric-caption">Worth a closer look ${icon('arrow')}</span></button>
    <button class="metric" data-filter="Expired"><span class="metric-label">Expired ${icon('archive')}</span><strong>${counts.Expired}<span>products</span></strong><span class="metric-caption">Keep the details handy ${icon('arrow')}</span></button>
  </div>`;
}

function emptyIllustration() {
  return `<div class="empty-illustration" aria-hidden="true"><div class="paper paper-back"></div><div class="paper paper-front"><span class="paper-icon">${icon('shield')}</span><span class="paper-line wide"></span><span class="paper-line"></span><span class="paper-check">${icon('check')}</span></div><span class="floating-dot one"></span><span class="floating-dot two"></span><span class="floating-star">✦</span></div>`;
}

function renderDashboard() {
  const expiring = filterProducts(products, { status: 'Expiring Soon', sort: 'nearest' }, today);
  shell('dashboard', `${heading('YOUR EVERYDAY, ORGANIZED', 'Your warranties, in one place.', 'A clear view of what you own, and what needs your attention.', `<a href="#add" class="button button-primary">${icon('plus')} Add product</a>`)}
    ${metrics()}
    ${products.length ? `<div class="dashboard-grid"><section class="panel priorities"><div class="panel-heading"><div><p class="eyebrow">A TIMELY HEADS-UP</p><h2>Coming up soon <span class="count-badge">${expiring.length}</span></h2></div><a href="#products" class="text-link" data-status-link="Expiring Soon">View all ${icon('arrow')}</a></div>
      ${expiring.length ? `<div class="priority-list">${expiring.slice(0, 5).map(p => { const info = warrantyInfo(p, today); return `<a class="priority-row" href="#product/${p.id}">${productIcon(p)}<div class="priority-info"><strong>${escapeHTML(p.name)}</strong><span>${escapeHTML(p.category)} · ${dateLabel(info.expiryDate, true)}</span><div class="priority-status">${badge(info.status)}</div></div><div class="priority-deadline"><strong>${info.remainingDays === 0 ? 'Today' : info.remainingDays}</strong><span>${info.remainingDays === 0 ? 'expiry day' : 'days left'}</span></div>${icon('chevron')}</a>`; }).join('')}</div>` : `<div class="small-empty">${icon('check')}<h3>No approaching deadlines.</h3><p>Nothing is inside its reminder window today. Your other records are ready in My products.</p></div>`}
      <div class="panel-footnote">${icon('info')} Each product uses its own reminder window.</div></section>
      <aside class="dashboard-aside"><section class="quiet-card"><span class="large-icon">${icon('bell')}</span><p class="eyebrow">ON YOUR TERMS</p><h2>A reminder that<br>fits the product.</h2><p>Seven days for your headphones. Thirty for the washing machine. Set a window that works for you.</p><a class="text-link" href="#products">Review your products ${icon('arrow')}</a></section><a class="backup-nudge" href="#backup"><span class="nudge-icon">${icon('download')}</span><span><strong>A backup is a good habit.</strong><small>Take a copy of your records.</small></span>${icon('arrow')}</a></aside></div>
      <section class="panel recent-panel"><div class="panel-heading"><div><p class="eyebrow">YOUR COLLECTION</p><h2>All the essentials, within reach.</h2></div><a class="text-link" href="#products">My products ${icon('arrow')}</a></div><div class="mini-collection">${products.slice(0, 3).map(p => `<a href="#product/${p.id}" class="mini-product">${productIcon(p)}<div><strong>${escapeHTML(p.name)}</strong>${badge(warrantyInfo(p, today).status)}</div>${icon('chevron')}</a>`).join('')}</div></section>` : `<section class="panel first-use">${emptyIllustration()}<p class="eyebrow">A FRESH START</p><h2>One less thing to keep in your head.</h2><p>Add your first product to see its estimated warranty end date.<br>Four essentials are all you need to begin.</p><div class="empty-actions"><a class="button button-primary" href="#add">${icon('plus')} Add your first product</a><button class="button button-secondary" data-action="demo">Load demo records</button></div><p class="demo-note">Demo records are fictional and load only when you choose.</p></section><div class="getting-started"><div><span>01</span><strong>Add the essentials.</strong><p>A name, category, date and duration.</p></div><div><span>02</span><strong>See what is coming up.</strong><p>Readable dates and personal reminders.</p></div><div><span>03</span><strong>Keep a copy.</strong><p>Export a backup whenever you need.</p></div></div>`}`);
}

function productsTable(list) {
  if (!list.length) return `<div class="no-results">${icon('search')}<h2>No matching products.</h2><p>Try a different product name, or clear your search and filters.</p><button class="button button-secondary" data-action="clear-filters">Clear search & filters</button></div>`;
  return `<table class="products-table"><caption class="sr-only">Warranty product records</caption><thead><tr><th scope="col">PRODUCT</th><th scope="col">ESTIMATED EXPIRY</th><th scope="col">STATUS</th><th scope="col">TIME REMAINING</th><th scope="col"><span class="sr-only">Open record</span></th></tr></thead><tbody>${list.map(p => { const info = warrantyInfo(p, today); return `<tr><td><div class="table-product">${productIcon(p)}<div><a class="product-name" href="#product/${p.id}">${escapeHTML(p.name)}</a><span>${escapeHTML(p.category)}</span></div></div></td><td data-label="Estimated expiry">${dateLabel(info.expiryDate, true)}</td><td data-label="Status">${badge(info.status)}</td><td data-label="Time remaining"><span class="remaining-text ${statusClass(info.status)}">${info.remainingDays < 0 ? 'Expired ' : ''}${daysLabel(info.remainingDays)}</span></td><td class="row-action"><a href="#product/${p.id}" class="icon-button" aria-label="View details for ${escapeHTML(p.name)}">${icon('chevron')}</a></td></tr>`; }).join('')}</tbody></table>`;
}

function renderProducts() {
  shell('products', `${heading('YOUR COLLECTION', 'My products', 'Find a record, check a date, and pick up where you left off.', `<a href="#add" class="button button-primary">${icon('plus')} Add product</a>`)}
    ${!products.length ? `<section class="panel first-use">${emptyIllustration()}<h2>Your collection starts here.</h2><p>Keep the essentials for each product in one easy-to-find place.</p><div class="empty-actions"><a href="#add" class="button button-primary">${icon('plus')} Add your first product</a><button class="button button-secondary" data-action="demo">Load demo records</button></div><p class="demo-note">Demo records are fictional and optional.</p></section>` : `<section class="panel products-panel"><div class="filter-bar"><div class="search-field">${icon('search')}<label for="product-search" class="sr-only">Search by product name</label><input id="product-search" type="search" value="${escapeHTML(filters.query)}" placeholder="Search by product name" autocomplete="off"></div><div class="filter-select"><label for="category-filter">Category</label><select id="category-filter"><option value="">All categories</option>${CATEGORIES.map(c => `<option ${filters.category === c ? 'selected' : ''}>${c}</option>`).join('')}</select></div><div class="filter-select"><label for="status-filter">Status</label><select id="status-filter"><option value="">All statuses</option>${['Active', 'Expiring Soon', 'Expired'].map(s => `<option ${filters.status === s ? 'selected' : ''}>${s}</option>`).join('')}</select></div></div><div class="results-toolbar"><div class="results-summary"><p id="results-count" role="status" aria-live="polite"></p><button class="text-button" id="reset-filters" type="button" hidden>Clear search & filters</button></div><div class="sort-field"><label for="sort-order">Sort by</label><select id="sort-order"><option value="nearest" ${filters.sort === 'nearest' ? 'selected' : ''}>Nearest expiry</option><option value="latest" ${filters.sort === 'latest' ? 'selected' : ''}>Latest expiry</option><option value="name" ${filters.sort === 'name' ? 'selected' : ''}>Product name</option></select></div></div><div id="product-results"></div></section><p class="understated-note">${icon('info')} Dates are estimates based on your entries. Check the seller or manufacturer terms for actual coverage.</p>`}`);
  if (!products.length) return;
  const update = () => {
    const result = filterProducts(products, filters, today);
    document.querySelector('#results-count').textContent = `${result.length} of ${products.length} ${products.length === 1 ? 'product' : 'products'}`;
    document.querySelector('#reset-filters').hidden = !(filters.query || filters.category || filters.status || filters.sort !== 'nearest');
    document.querySelector('#product-results').innerHTML = productsTable(result);
    document.querySelector('[data-action="clear-filters"]')?.addEventListener('click', () => { filters = { query: '', category: '', status: '', sort: 'nearest' }; renderProducts(); document.querySelector('#product-search')?.focus(); });
  };
  document.querySelector('#reset-filters').addEventListener('click', () => { filters = { query: '', category: '', status: '', sort: 'nearest' }; renderProducts(); document.querySelector('#product-search')?.focus(); });
  for (const [id, key, event] of [['product-search', 'query', 'input'], ['category-filter', 'category', 'change'], ['status-filter', 'status', 'change'], ['sort-order', 'sort', 'change']]) {
    document.getElementById(id).addEventListener(event, e => { filters[key] = e.target.value; update(); });
  }
  update();
}

function field(id, label, control, helper = '', wide = false) {
  return `<div class="field ${wide ? 'full-width' : ''}"><label for="${id}">${label}</label>${control}<span id="${id}-error" class="field-error"></span>${helper ? `<span id="${id}-help" class="field-help">${helper}</span>` : ''}</div>`;
}

function renderForm(id, focusReminder = false) {
  const existing = id ? products.find(p => p.id === id) : null;
  if (id && !existing) return renderNotFound();
  const p = existing ?? { name: '', category: '', purchaseDate: today, warrantyMonths: 12, reminderDays: 7, brand: '', channel: '', price: '', notes: '' };
  shell(id ? 'products' : 'add', `<a class="back-link" href="${id ? `#product/${id}` : '#products'}">${icon('back')} ${id ? 'Back to product' : 'Back to My products'}</a>${heading(id ? 'KEEP YOUR RECORD CURRENT' : 'MAKE IT EASY TO REMEMBER', id ? 'Edit product' : 'Add a product', 'Start with four essentials. Add more detail only when it helps.')}
    <div class="form-layout"><form id="product-form" class="panel product-form" novalidate><div id="form-errors" class="form-error-summary" role="alert" tabindex="-1" hidden></div><div class="form-section-heading"><span>01</span><div><h2>The essentials</h2><p>Fields marked <span aria-hidden="true">*</span> are required.</p></div></div><div class="fields-grid">
    ${field('name', 'Product name <span aria-hidden="true">*</span>', `<input id="name" name="name" value="${escapeHTML(p.name)}" maxlength="100" required autocomplete="off" placeholder="e.g. Wireless headphones" aria-describedby="name-error">`, '', true)}
    ${field('category', 'Category <span aria-hidden="true">*</span>', `<select id="category" name="category" required aria-describedby="category-error"><option value="">Choose a category</option>${CATEGORIES.map(c => `<option ${c === p.category ? 'selected' : ''}>${c}</option>`).join('')}</select>`)}
    ${field('purchaseDate', 'Purchase date <span aria-hidden="true">*</span>', `<input id="purchaseDate" name="purchaseDate" type="date" min="1900-01-01" max="${today}" value="${escapeHTML(p.purchaseDate)}" required aria-describedby="purchaseDate-error">`)}
    ${field('warrantyMonths', 'Warranty duration (months) <span aria-hidden="true">*</span>', `<div class="input-unit"><input id="warrantyMonths" name="warrantyMonths" type="number" min="1" max="1200" step="1" value="${p.warrantyMonths}" required aria-describedby="warrantyMonths-error warrantyMonths-help"><span>months</span></div>`, 'Use calendar months: 1 year = 12 months.', true)}
    </div><section class="reminder-form-section"><div class="section-icon">${icon('bell')}</div><div><h3>A heads-up that suits you</h3><p>Show an in-app reminder before this product expires.</p><div class="reminder-input">${field('reminderDays', 'Remind me before expiry', `<div class="input-unit"><input id="reminderDays" name="reminderDays" type="number" min="0" max="3650" step="1" value="${p.reminderDays}" required aria-describedby="reminderDays-error reminderDays-help"><span>days</span></div>`, 'Default: 7 days. Use 0 for the expiry day only.')}</div></div></section>
    <details class="optional-fields"><summary><span>${icon('plus')}<strong>More information</strong><small>Optional</small></span><span class="summary-help">Brand, purchase channel, price & notes ${icon('down')}</span></summary><div class="fields-grid">
    ${field('brand', 'Brand', `<input id="brand" name="brand" value="${escapeHTML(p.brand)}" maxlength="100" aria-describedby="brand-error" placeholder="e.g. Northstar">`)}
    ${field('channel', 'Purchase channel', `<input id="channel" name="channel" value="${escapeHTML(p.channel)}" maxlength="100" aria-describedby="channel-error" placeholder="e.g. Brand website">`)}
    ${field('price', 'Purchase price', `<input id="price" name="price" type="number" min="0" max="999999999" step="0.01" value="${escapeHTML(p.price)}" aria-describedby="price-error price-help" placeholder="0.00">`, 'Amount in your own currency. No conversion is applied.', true)}
    ${field('notes', 'Notes & after-sales contact', `<textarea id="notes" name="notes" rows="4" maxlength="2000" aria-describedby="notes-error notes-help" placeholder="A receipt reference, after-sales number, or anything useful…">${escapeHTML(p.notes)}</textarea>`, 'Keep original receipts separately. Do not add passwords or payment details.', true)}
    </div></details><div class="form-actions"><button class="button button-primary" type="submit">${icon('check')} ${id ? 'Save changes' : 'Save product'}</button><button class="button button-secondary" type="button" id="cancel-form">Cancel</button><span>Saved in this browser.</span></div></form>
    <aside class="form-aside"><section class="preview-card"><p class="eyebrow">A LITTLE PREVIEW</p><h2>Your estimated warranty</h2><div id="warranty-preview" aria-live="polite" aria-atomic="true"></div></section><div class="form-guidance">${icon('info')}<div><strong>Simple dates. Clear expectations.</strong><p>We add the warranty duration to your purchase date. Month-end dates are adjusted to the last valid day.</p><p>Actual coverage depends on seller or manufacturer terms.</p></div></div><div class="form-guidance muted-guidance">${icon('lock')}<div><strong>No account. No uploads.</strong><p>Your product record stays in this browser. Export a JSON backup to keep a copy.</p></div></div></aside></div>`);
  const form = document.querySelector('#product-form');
  const preview = () => {
    const purchase = form.elements.purchaseDate.value;
    const wholeNumber = value => /^\d+$/.test(value.trim()) ? Number(value.trim()) : NaN;
    const duration = wholeNumber(form.elements.warrantyMonths.value);
    const reminder = wholeNumber(form.elements.reminderDays.value);
    let content = `<div class="preview-placeholder">${icon('calendar')}<p>Enter a valid purchase date and warranty duration to see the estimate.</p></div>`;
    if (parseDate(purchase) && purchase <= today && Number.isInteger(duration) && duration >= 1 && duration <= 1200 && Number.isInteger(reminder) && reminder >= 0 && reminder <= 3650) {
      try {
        const info = warrantyInfo({ purchaseDate: purchase, warrantyMonths: duration, reminderDays: reminder }, today);
        content = `<div class="preview-status">${badge(info.status)}</div><span class="preview-label">Estimated expiration</span><strong class="preview-date">${dateLabel(info.expiryDate)}</strong><p class="preview-remaining">${info.remainingDays < 0 ? 'Expired ' : ''}${daysLabel(info.remainingDays)}</p><div class="preview-rule"></div><dl class="preview-breakdown"><div><dt>Purchased</dt><dd>${dateLabel(purchase, true)}</dd></div><div><dt>Warranty period</dt><dd>${duration} months</dd></div><div><dt>Reminder window</dt><dd>${reminder} days before</dd></div></dl><p class="preview-footnote">${icon('spark')} Calculated automatically as you type.</p>`;
      } catch { /* Keep the instructive placeholder. */ }
    }
    document.querySelector('#warranty-preview').innerHTML = content;
  };
  form.addEventListener('input', e => {
    dirty = true;
    const error = document.getElementById(`${e.target.id}-error`);
    if (error) { error.textContent = ''; e.target.removeAttribute('aria-invalid'); }
    if (['purchaseDate', 'warrantyMonths', 'reminderDays'].includes(e.target.name)) preview();
  });
  form.addEventListener('change', () => { dirty = true; preview(); });
  form.addEventListener('submit', e => {
    e.preventDefault();
    const input = Object.fromEntries(new FormData(form));
    const result = validateProduct({ ...input, ...(existing ? { id: existing.id, createdAt: existing.createdAt } : {}) }, { today });
    const summary = document.querySelector('#form-errors');
    form.querySelectorAll('.field-error').forEach(el => { el.textContent = ''; });
    form.querySelectorAll('[aria-invalid]').forEach(el => el.removeAttribute('aria-invalid'));
    if (!result.ok) {
      for (const [fieldName, message] of Object.entries(result.errors)) {
        const inputEl = form.elements[fieldName];
        const errorEl = document.getElementById(`${fieldName}-error`);
        if (inputEl) inputEl.setAttribute('aria-invalid', 'true');
        if (errorEl) errorEl.textContent = message;
        if (['brand', 'channel', 'price', 'notes'].includes(fieldName)) form.querySelector('details').open = true;
      }
      summary.hidden = false;
      summary.innerHTML = `<strong>Please check ${Object.keys(result.errors).length === 1 ? 'this field' : 'the highlighted fields'}.</strong><ul>${Object.entries(result.errors).map(([key, message]) => `<li><a href="#${key}" data-error-field="${key}">${escapeHTML(message)}</a></li>`).join('')}</ul>`;
      summary.querySelectorAll('[data-error-field]').forEach(a => a.addEventListener('click', event => { event.preventDefault(); document.getElementById(a.dataset.errorField)?.focus(); }));
      summary.focus();
      return;
    }
    if (!existing && products.length >= MAX_PRODUCTS) { summary.hidden = false; summary.textContent = `This prototype supports up to ${MAX_PRODUCTS} products. Export a backup before removing older records.`; summary.focus(); return; }
    const record = { ...result.value, id: existing?.id ?? (globalThis.crypto?.randomUUID?.() ?? `product-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`), updatedAt: new Date().toISOString() };
    try { persist(existing ? products.map(item => item.id === existing.id ? record : item) : [...products, record]); }
    catch (error) { summary.hidden = false; summary.textContent = error.message; summary.focus(); return; }
    dirty = false;
    location.hash = `#product/${record.id}`;
    notify(existing ? 'Changes saved. Your warranty details are up to date.' : 'Product saved. The details are ready when you need them.');
  });
  document.querySelector('#cancel-form').addEventListener('click', async () => {
    if (dirty && !await confirmAction({ title: 'Discard your changes?', message: 'The changes in this form have not been saved.', confirmLabel: 'Discard changes' })) return;
    dirty = false;
    location.hash = existing ? `#product/${existing.id}` : '#products';
  });
  preview();
  if (focusReminder) requestAnimationFrame(() => document.querySelector('#reminderDays').focus());
}

function renderDetails(id) {
  const p = products.find(product => product.id === id);
  if (!p) return renderNotFound();
  const info = warrantyInfo(p, today);
  const totalDays = parseDate(info.expiryDate).ordinal - parseDate(p.purchaseDate).ordinal;
  const progress = Math.min(100, Math.max(0, ((totalDays - info.remainingDays) / Math.max(totalDays, 1)) * 100));
  const optional = [['Brand', p.brand], ['Purchase channel', p.channel], ['Purchase price', p.price === '' ? '' : `${p.price} (your currency)`]].filter(([, value]) => value);
  shell('products', `<a class="back-link" href="#products">${icon('back')} Back to My products</a><div class="page-heading detail-heading"><div class="product-title">${productIcon(p, true)}<div><p class="eyebrow">WARRANTY DETAILS</p><h1 tabindex="-1">${escapeHTML(p.name)}</h1><p class="page-description">${escapeHTML(p.category)}${p.brand ? ` · ${escapeHTML(p.brand)}` : ''}</p></div></div><a href="#edit/${p.id}" class="button button-primary">${icon('edit')} Edit product</a></div>
    <div class="details-layout"><div><section class="panel warranty-panel"><div class="warranty-panel-top">${badge(info.status)}<span class="estimate-label">${icon('info')} Estimated warranty period</span></div><div class="warranty-overview"><div><span class="detail-label">${info.remainingDays < 0 ? 'SINCE EXPIRATION' : 'TIME REMAINING'}</span><div class="big-days ${statusClass(info.status)}">${Math.abs(info.remainingDays)}<span>${Math.abs(info.remainingDays) === 1 ? 'day' : 'days'}</span></div><p>${info.remainingDays < 0 ? 'This estimated warranty period has ended.' : info.remainingDays === 0 ? 'Today is the estimated expiry day.' : 'A little time to plan your next step.'}</p></div><div class="expiration-block"><span class="detail-label">ESTIMATED EXPIRATION</span><strong>${dateLabel(info.expiryDate)}</strong><span>Based on your purchase date and duration.</span></div></div><div class="warranty-track" role="img" aria-label="${Math.round(progress)} percent of the estimated warranty period has elapsed"><span style="width:${progress}%"></span></div><div class="track-dates"><span>Purchased ${dateLabel(p.purchaseDate, true)}</span><span>${dateLabel(info.expiryDate, true)}</span></div><div class="record-facts"><div><span>Purchase date</span><strong>${dateLabel(p.purchaseDate, true)}</strong></div><div><span>Warranty duration</span><strong>${p.warrantyMonths} months</strong></div><div><span>Reminder window</span><strong>${p.reminderDays} days before</strong></div></div><div class="panel-footnote">${icon('info')} Always confirm actual coverage with the seller or manufacturer.</div></section>
    <section class="panel optional-details"><div class="panel-heading"><div><p class="eyebrow">THE USEFUL EXTRAS</p><h2>Product information</h2></div></div>${optional.length ? `<dl class="optional-record-grid">${optional.map(([label, value]) => `<div><dt>${label}</dt><dd>${escapeHTML(value)}</dd></div>`).join('')}</dl>` : ''}${p.notes ? `<div class="notes-block"><h3>Notes & after-sales contact</h3><p>${escapeHTML(p.notes)}</p></div>` : `<p class="muted">No notes added. You can add a receipt reference or after-sales contact when you edit this product.</p>`}</section></div>
    <aside class="detail-aside"><section class="quiet-card reminder-card"><span class="large-icon">${icon('bell')}</span><p class="eyebrow">YOUR PERSONAL HEADS-UP</p><h2>${p.reminderDays === 0 ? 'On the expiry day.' : `${p.reminderDays} days before.`}</h2><p>This product appears in Expiring Soon when it enters your reminder window.</p><a href="#edit/${p.id}/reminder" class="button button-secondary">Adjust reminder ${icon('arrow')}</a><p class="small-note">Visible while WarrantyMate is open. No email or background notification is sent.</p></section><section class="delete-card"><h3>Remove this record</h3><p>Keep a backup if you may need the details later.</p><button class="button button-danger-outline" data-action="delete" data-id="${p.id}">${icon('trash')} Delete product</button></section></aside></div>`);
}

function renderBackup() {
  importSequence++;
  pendingImport = null;
  shell('backup', `${heading('A COPY FOR PEACE OF MIND', 'Backups & data', 'Keep your records within reach, even when you change browsers.')}<div class="notice">${icon('lock')}<div><strong>Your records are stored in this browser only.</strong><p>Clearing browser data or switching devices can remove access. Download a JSON backup before you make a change. Nothing is uploaded by this app.</p></div></div><div class="backup-summary"><span>${icon('box')} <strong>${products.length}</strong> ${products.length === 1 ? 'product' : 'products'} ready to export</span><span>${icon('check')} No account required</span></div><div class="export-grid"><section class="panel export-card"><div class="export-symbol">${icon('archive')}</div><span class="file-type">.JSON</span><h2>A complete backup</h2><p>Save every product and reminder setting. Use this file to restore your collection in WarrantyMate.</p><button class="button button-primary" data-action="export-json">${icon('download')} Download JSON backup</button><span class="export-note">The file to keep for restoring your records.</span></section><section class="panel export-card"><div class="export-symbol csv">${icon('file')}</div><span class="file-type">.CSV</span><h2>A spreadsheet-friendly copy</h2><p>Review your records in a spreadsheet, including estimated expiration dates and current status.</p><button class="button button-secondary" data-action="export-csv">${icon('download')} Download CSV</button><span class="export-note">For viewing and analysis. Restore uses JSON.</span></section></div><section class="panel restore-panel"><div class="panel-heading"><div><p class="eyebrow">BRING YOUR RECORDS BACK</p><h2>Restore from a backup</h2></div>${icon('upload')}</div><p>Choose a WarrantyMate JSON backup. We validate every record before asking you to replace the current collection.</p><div class="upload-zone"><span class="upload-icon">${icon('upload')}</span><div><strong>Choose your backup file</strong><p>WarrantyMate JSON · Up to 5 MB · Up to 2,000 records</p></div><label class="button button-secondary file-picker">Choose JSON backup<input id="backup-file" type="file" accept=".json,application/json" aria-label="Choose JSON backup"></label></div><div id="import-error" class="form-error-summary" role="alert" hidden></div><div id="import-preview" aria-live="polite"></div><p class="restore-note">${icon('info')} Restore replaces all existing records after your confirmation. It does not merge collections.</p></section>`);
  document.querySelector('#backup-file').addEventListener('change', async event => {
    const sequence = ++importSequence;
    const file = event.target.files?.[0];
    pendingImport = null;
    const errorEl = document.querySelector('#import-error');
    const preview = document.querySelector('#import-preview');
    errorEl.hidden = true;
    preview.innerHTML = '';
    if (!file) return;
    const error = message => { errorEl.hidden = false; errorEl.textContent = message; };
    if (file.size > MAX_BACKUP_BYTES) { error('The file is larger than 5 MB. No records have been changed.'); return; }
    try {
      const content = await file.text();
      if (sequence !== importSequence || location.hash !== '#backup') return;
      const result = validateBackup(content, { today });
      if (!result.ok) { error(`${result.errors.slice(0, 3).join(' ')} No records have been changed.`); return; }
      pendingImport = result.products;
      preview.innerHTML = `<div class="import-preview"><span class="import-check">${icon('check')}</span><div><strong>Backup checked. Ready for review.</strong><p>${escapeHTML(file.name)} · ${result.products.length} ${result.products.length === 1 ? 'product' : 'products'}${result.exportedAt ? ` · Exported ${escapeHTML(new Date(result.exportedAt).toLocaleDateString('en-GB'))}` : ''}</p><p>Your current ${products.length} ${products.length === 1 ? 'record will' : 'records will'} be replaced only after confirmation.</p></div><button class="button button-primary" id="review-restore">Review restore ${icon('arrow')}</button></div>`;
      document.querySelector('#review-restore').addEventListener('click', async () => {
        if (!pendingImport) return;
        const replacement = pendingImport;
        const accepted = await confirmAction({ title: 'Replace your current records?', message: `This will replace ${products.length} existing ${products.length === 1 ? 'record' : 'records'} with ${replacement.length} ${replacement.length === 1 ? 'product' : 'products'} from the backup.`, detail: '<p>Download a current JSON backup first if you need to keep both collections. This action does not merge records.</p>', confirmLabel: 'Replace all records', danger: true });
        if (!accepted) return;
        try { persist(replacement, { replace: true }); }
        catch (err) { error(err.message); return; }
        pendingImport = null;
        filters = { query: '', category: '', status: '', sort: 'nearest' };
        location.hash = '#products';
        notify(`Backup restored. ${replacement.length} ${replacement.length === 1 ? 'product is' : 'products are'} ready.`);
      });
    } catch { error('The file could not be read. Choose a readable JSON backup. No records have been changed.'); }
  });
}

function renderExplore() {
  const samples = demoProducts(today).filter(p => warrantyInfo(p, today).status === 'Expiring Soon').sort((a, b) => warrantyInfo(a, today).remainingDays - warrantyInfo(b, today).remainingDays);
  shell('explore', `${heading('DESIGN EXPLORATION', 'A look at what could come next.', 'Interface studies for the next stage of WarrantyMate.')}<div class="notice preview-notice">${icon('spark')}<div><strong>Level 2 · Visual examples only</strong><p>These examples do not save records or provide full navigation. They show directions considered in the design report.</p></div></div><section class="panel preview-section"><div class="panel-heading"><div><p class="eyebrow">FR-L2-01</p><h2>A form that fits the product</h2></div><span class="preview-tag">Design preview</span></div><p>Both examples keep the four required fields. Extra information changes with the product context.</p><div class="template-grid"><div class="template-example"><span class="template-title">${icon('laptop')} Digital device</span><div class="preview-field"><span>Product name</span><strong>Everyday laptop</strong></div><div class="preview-field"><span>Category</span><strong>Digital devices</strong></div><div class="preview-field"><span>Purchase date / duration</span><strong>${dateLabel(today, true)} / 12 months</strong></div><div class="preview-field optional"><span>Order reference · optional</span><strong>Original retailer order link</strong></div></div><div class="template-example"><span class="template-title">${icon('home')} Household appliance</span><div class="preview-field"><span>Product name</span><strong>Front-load washing machine</strong></div><div class="preview-field"><span>Category</span><strong>Home appliances</strong></div><div class="preview-field"><span>Purchase date / duration</span><strong>${dateLabel(today, true)} / 24 months</strong></div><div class="preview-field optional"><span>After-sales contact · optional</span><strong>Retailer contact reference</strong></div></div></div><p class="small-note">Illustrative layouts. The working Add product form uses one shared set of optional fields.</p></section><div class="explore-grid"><section class="panel preview-section"><p class="eyebrow">FR-L2-02</p><h2>A timeline of approaching dates</h2><p class="small-note">Fictional sample records · not linked to your collection</p><ol class="sample-timeline">${samples.map(p => `<li><span class="timeline-dot"></span><time>${dateLabel(warrantyInfo(p, today).expiryDate, true)}</time><strong>${escapeHTML(p.name)}</strong><span>${daysLabel(warrantyInfo(p, today).remainingDays)}</span></li>`).join('')}</ol><span class="preview-tag">Static timeline example</span></section><section class="panel preview-section"><p class="eyebrow">FR-L2-03</p><h2>A gentle first introduction</h2><p>Contextual guidance without a long setup process.</p><ol class="onboarding-preview"><li><span>1</span><div><strong>Add four essentials.</strong><p>Start with one product you use every day.</p></div></li><li><span>2</span><div><strong>Choose your heads-up.</strong><p>Use a reminder window that fits.</p></div></li><li><span>3</span><div><strong>Make a backup.</strong><p>Keep a copy outside this browser.</p></div></li></ol><span class="preview-tag">Guidance example · no tutorial tracking</span></section></div><section class="future-note"><h2>Further ahead · Level 3</h2><p>Email reminders, screenshot recognition and optional cross-device sync remain future ideas. They are outside this prototype.</p></section>`);
}

function renderNotFound() {
  shell('products', `${heading('LET’S FIND YOUR WAY BACK', 'This record is not here.', 'It may have been deleted, or the link may belong to a different browser.')}<a href="#products" class="button button-primary">${icon('back')} Back to My products</a>`);
}

function download(content, filename, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}

function bindGlobal() {
  app.querySelectorAll('[data-filter]').forEach(button => button.addEventListener('click', () => { filters = { query: '', category: '', status: button.dataset.filter === 'all' ? '' : button.dataset.filter, sort: 'nearest' }; location.hash = '#products'; }));
  app.querySelectorAll('[data-status-link]').forEach(link => link.addEventListener('click', () => { filters = { query: '', category: '', status: link.dataset.statusLink, sort: 'nearest' }; }));
  app.querySelectorAll('[data-action="demo"]').forEach(button => button.addEventListener('click', () => {
    if (products.length) return;
    try { persist(demoProducts(today)); }
    catch (error) { notify(error.message, true); return; }
    renderRoute();
    notify('Six fictional demo records loaded. You can edit or delete them.');
  }));
  app.querySelector('[data-action="delete"]')?.addEventListener('click', async event => {
    const p = products.find(item => item.id === event.currentTarget.dataset.id);
    if (!p) return;
    if (!await confirmAction({ title: `Delete ${p.name}?`, message: 'This removes the product and its reminder setting from this browser. It cannot be undone in the app.', detail: '<p>A previously exported JSON backup can restore the record.</p>', confirmLabel: 'Delete product' })) return;
    try { persist(products.filter(item => item.id !== p.id)); }
    catch (error) { notify(error.message, true); return; }
    location.hash = '#products';
    notify('Product deleted. Your other records are unchanged.');
  });
  app.querySelector('[data-action="export-json"]')?.addEventListener('click', () => { try { download(serializeBackup(products), `warrantymate-backup-${today}.json`, 'application/json;charset=utf-8'); notify('JSON download requested. Check your browser downloads.'); } catch (error) { notify(error.message, true); } });
  app.querySelector('[data-action="export-csv"]')?.addEventListener('click', () => { try { download(toCSV(products, today), `warrantymate-products-${today}.csv`, 'text/csv;charset=utf-8'); notify('CSV download requested. Check your browser downloads.'); } catch { notify('The CSV download could not start. Your saved records have not changed. Try another browser or export JSON.', true); } });
}

function renderRoute({ focus = false } = {}) {
  today = localDate();
  dirty = false;
  renderedHash = location.hash || '#dashboard';
  const [view = 'dashboard', id, action] = location.hash.replace(/^#/, '').split('/');
  if (view === 'add') renderForm();
  else if (view === 'edit') renderForm(id, action === 'reminder');
  else if (view === 'product') renderDetails(id);
  else if (view === 'products') renderProducts();
  else if (view === 'backup') renderBackup();
  else if (view === 'explore') renderExplore();
  else renderDashboard();
  const title = document.querySelector('h1')?.textContent ?? 'Dashboard';
  document.title = `${title} · WarrantyMate`;
  if (focus && action !== 'reminder') document.querySelector('h1')?.focus({ preventScroll: true });
  window.scrollTo({ top: 0, behavior: 'instant' });
}

document.addEventListener('click', async event => {
  const link = event.target.closest('a[href^="#"]');
  if (!link || event.defaultPrevented) return;
  if (link.classList.contains('skip-link')) { event.preventDefault(); document.querySelector('#main')?.focus(); return; }
  if (link.dataset.errorField) return;
  const target = link.getAttribute('href');
  if (dirty && target !== location.hash) {
    event.preventDefault();
    if (await confirmAction({ title: 'Leave without saving?', message: 'Your changes in this form have not been saved.', confirmLabel: 'Discard changes' })) { dirty = false; location.hash = target; }
  }
});
window.addEventListener('hashchange', async () => {
  if (dirty) {
    const requestedHash = location.hash || '#dashboard';
    // Back/Forward changes the URL before this event. Keep the untouched form in
    // place while restoring its URL; replaceState does not fire hashchange.
    history.replaceState(null, '', `${location.pathname}${location.search}${renderedHash}`);
    if (!await confirmAction({ title: 'Leave without saving?', message: 'Your changes in this form have not been saved.', confirmLabel: 'Discard changes' })) return;
    dirty = false;
    history.replaceState(null, '', `${location.pathname}${location.search}${requestedHash}`);
  }
  renderRoute({ focus: true });
});
window.addEventListener('beforeunload', event => { if (dirty) { event.preventDefault(); event.returnValue = ''; } });
window.addEventListener('storage', event => {
  if (event.key !== STORAGE_KEY) return;
  if (dirty) { notify('Records changed in another tab. Finish reviewing your entries before reloading.', true); return; }
  products = []; storageProblem = ''; corruptStorage = false;
  loadStorage(); renderRoute(); notify('Records refreshed from another tab.');
});
const refreshDay = () => { if (today !== localDate() && !dirty) renderRoute(); };
window.addEventListener('focus', refreshDay);
document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshDay(); });
setInterval(refreshDay, 60000);
loadStorage();
renderRoute();
