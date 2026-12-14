"""Optional browser integration checks in a fresh, disposable browser profile.

Install: python -m pip install playwright && python -m playwright install chromium
Run:     python scripts/verify_ui.py [--capture] [--browser-path /path/to/chrome]

This script was syntax checked during preparation, but could not be run because
this build environment had no permitted Chromium binary. It creates its own local
HTTP server and uses fictional data. It never connects to your normal browser.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading, argparse, json, re, sys, datetime

ROOT=Path(__file__).resolve().parents[1]
FIXED_DATE='2026-12-14T12:00:00.000Z'
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--capture',action='store_true');parser.add_argument('--browser-path');args=parser.parse_args()
 from playwright.sync_api import sync_playwright,expect
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT)))
 thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 base=f'http://127.0.0.1:{server.server_port}'
 output=ROOT/'test-results';output.mkdir(exist_ok=True)
 passed=[];errors=[];browser=None
 def ok(name):passed.append(name);print('PASS',name)
 try:
  with sync_playwright() as pw:
   launch={'headless':True}
   if args.browser_path:launch['executable_path']=args.browser_path
   browser=pw.chromium.launch(**launch)
   context=browser.new_context(viewport={'width':1440,'height':1000},timezone_id='UTC',accept_downloads=True)
   context.add_init_script("""(() => { const OriginalDate=Date; const fixed=Date.parse('2026-12-14T12:00:00.000Z'); class FixedDate extends OriginalDate { constructor(...args){super(...(args.length?args:[fixed]));} static now(){return fixed;} } window.Date=FixedDate; })();""")
   page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
   page.goto(base);expect(page.locator('h1')).to_contain_text('Your warranties')
   expect(page.get_by_role('button',name='Load demo records')).to_be_visible()
   ok('Fresh installation is empty; demo data requires an explicit action')
   page.get_by_role('button',name='Load demo records').click()
   expect(page.locator('.priority-row')).to_have_count(3)
   expect(page.locator('.metric[data-filter="all"] strong')).to_contain_text('6')
   ok('Demo contains six records and three prioritized warnings')
   if args.capture:page.screenshot(path=str(output/'01-dashboard-browser.png'),full_page=True)
   page.locator('a[href="#add"]').first.click()
   page.locator('#name').fill('Test portable projector')
   page.locator('#category').select_option('Other')
   page.locator('#purchaseDate').fill('2026-12-01')
   page.locator('#warrantyMonths').fill('0')
   page.get_by_role('button',name='Save product',exact=True).click()
   expect(page.locator('#warrantyMonths')).to_have_attribute('aria-invalid','true')
   expect(page.locator('#name')).to_have_value('Test portable projector')
   ok('Invalid duration gives field feedback and preserves the draft')
   if args.capture:page.screenshot(path=str(output/'02-validation-browser.png'),full_page=True)
   page.locator('#warrantyMonths').fill('12')
   expect(page.locator('#warranty-preview')).to_contain_text('1 December 2027')
   page.get_by_role('button',name='Save product',exact=True).click()
   expect(page).to_have_url(re.compile(r'#product/'))
   expect(page.locator('h1')).to_have_text('Test portable projector')
   record_url=page.url
   page.reload();expect(page.locator('h1')).to_have_text('Test portable projector')
   ok('Creation persists across reload and leads to the saved record')
   page.get_by_role('link',name=re.compile('Adjust reminder')).click()
   expect(page.locator('#reminderDays')).to_be_focused()
   page.locator('#reminderDays').fill('30')
   page.get_by_role('button',name='Save changes',exact=True).click()
   expect(page.locator('.reminder-card h2')).to_contain_text('30 days before')
   ok('Reminder editing updates the selected record')
   page.locator('a[href="#products"]').first.click()
   page.locator('#product-search').fill('NO_SUCH_PRODUCT_987')
   expect(page.get_by_role('heading',name='No matching products.')).to_be_visible()
   page.get_by_role('button',name='Clear search & filters',exact=True).first.click()
   expect(page.locator('.products-table tbody tr')).to_have_count(7)
   page.locator('#category-filter').select_option('Digital devices')
   page.locator('#status-filter').select_option('Expiring Soon')
   expect(page.locator('.products-table tbody tr')).to_have_count(2)
   page.get_by_role('button',name='Clear search & filters',exact=True).first.click()
   expect(page.locator('.products-table tbody tr')).to_have_count(7)
   ok('Search and combined filters recover without losing products')
   page.locator('a[href="#backup"]').first.click()
   with page.expect_download() as waiting:page.get_by_role('button',name='Download JSON backup',exact=True).click()
   exported=output/'ui-backup.json';waiting.value.save_as(exported)
   assert len(json.loads(exported.read_text())['products'])==7
   with page.expect_download() as waiting:page.get_by_role('button',name='Download CSV',exact=True).click()
   csv_path=output/'ui-products.csv';waiting.value.save_as(csv_path)
   assert 'Estimated expiry' in csv_path.read_text(encoding='utf-8-sig')
   ok('JSON and CSV downloads contain the current collection')
   page.locator('#backup-file').set_input_files(str(ROOT/'data/invalid-backup.json'))
   expect(page.locator('#import-error')).to_contain_text('No records have been changed')
   page.locator('#backup-file').set_input_files(str(ROOT/'data/example-backup.json'))
   expect(page.locator('#import-preview')).to_contain_text('6 products')
   page.get_by_role('button',name=re.compile('Review restore')).click()
   expect(page.locator('#confirm-dialog')).to_be_visible()
   expect(page.locator('#confirm-dialog [value="cancel"]')).to_be_focused()
   page.locator('#confirm-dialog [value="cancel"]').click()
   expect(page.locator('.backup-summary')).to_contain_text('7')
   page.get_by_role('button',name=re.compile('Review restore')).click()
   page.locator('#dialog-confirm').click()
   expect(page).to_have_url(re.compile(r'#products$'))
   expect(page.locator('.products-table tbody tr')).to_have_count(6)
   ok('Invalid import and Cancel preserve records; confirmed restore replaces them')
   page.locator('a[href="#product/demo-earbuds"]').first.click()
   page.get_by_role('button',name='Delete product',exact=True).click()
   page.locator('#confirm-dialog [value="cancel"]').click()
   expect(page.locator('h1')).to_have_text('Wireless earbuds')
   page.get_by_role('button',name='Delete product',exact=True).click()
   page.locator('#dialog-confirm').click()
   expect(page.locator('.products-table tbody tr')).to_have_count(5)
   ok('Deletion requires confirmation; Cancel leaves the record available')
   page.locator('a[href="#add"]').first.click();page.locator('#name').fill('Unsaved draft')
   page.locator('a[href="#dashboard"]').first.click()
   expect(page.locator('#confirm-dialog')).to_be_visible()
   page.locator('#confirm-dialog [value="cancel"]').click()
   expect(page.locator('#name')).to_have_value('Unsaved draft')
   page.get_by_role('button',name='Cancel',exact=True).click()
   page.locator('#dialog-confirm').click()
   ok('Navigation can be cancelled without discarding the unsaved draft')
   page.set_viewport_size({'width':390,'height':844})
   page.locator('a[href="#dashboard"]').first.click()
   assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
   expect(page.locator('nav[aria-label="Main navigation"]')).to_be_visible()
   if args.capture:page.screenshot(path=str(output/'03-mobile-browser.png'),full_page=True)
   ok('390 px layout avoids horizontal page overflow')
   page.locator('a[href="#explore"]').first.click()
   expect(page.locator('.preview-notice')).to_contain_text('Visual examples only')
   ok('Level 2 concepts remain explicitly labelled as previews')
   assert not errors,errors
   ok('No uncaught JavaScript errors during the exercised workflows')
   context.close();browser.close();browser=None
 except Exception as error:
  result={'status':'not-completed','passed_checks':passed,'error':str(error),'page_errors':errors,'date':datetime.date.today().isoformat()}
  (output/'ui-results.json').write_text(json.dumps(result,indent=2))
  print('Browser checks did not complete:',error,file=sys.stderr)
  return 1
 finally:server.shutdown();server.server_close()
 result={'status':'passed','checks':passed,'reference_date':FIXED_DATE,'date':datetime.date.today().isoformat(),'scope':'Chromium smoke checks; not full accessibility or user testing'}
 (output/'ui-results.json').write_text(json.dumps(result,indent=2));print(f'{len(passed)} browser checks passed. See test-results/ui-results.json.')
 return 0

if __name__=='__main__':sys.exit(main())
