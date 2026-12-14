"""Build editable, original static UI design snapshots (not browser captures).

Requires PyMuPDF for raster exports. Every state uses fictional example data,
with an illustrative date of 14 December 2026. Source SVGs remain editable.
"""
from pathlib import Path
from html import escape
import textwrap
import fitz

ROOT=Path(__file__).resolve().parents[1]
SVG=ROOT/'assets'/'design'; PNG=ROOT/'assets'/'screenshots'
SVG.mkdir(parents=True,exist_ok=True); PNG.mkdir(parents=True,exist_ok=True)
C={'bg':'#F7F7F2','ink':'#172F3A','muted':'#64746F','teal':'#186A59','light':'#E8F2ED','line':'#DCE4DE','white':'#FFFFFF','amber':'#8B530E','amberbg':'#FFF1D6','red':'#AE3E3E','redbg':'#FFF0ED','blue':'#EAF0F7'}
class Canvas:
 def __init__(self,w=1440,h=960):
  self.w=w;self.h=h;self.e=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',f'<rect width="{w}" height="{h}" fill="{C["bg"]}"/>']
 def rect(self,x,y,w,h,fill='white',r=14,stroke=None,sw=1):
  self.e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{C.get(fill,fill)}" stroke="{C.get(stroke,stroke) if stroke else "none"}" stroke-width="{sw}"/>')
 def line(self,x1,y1,x2,y2,col='line',sw=1):
  self.e.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{C.get(col,col)}" stroke-width="{sw}"/>')
 def text(self,x,y,t,size=16,color='ink',weight=400,anchor='start'):
  self.e.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{C.get(color,color)}" text-anchor="{anchor}">{escape(str(t))}</text>')
 def para(self,x,y,t,width,size=15,color='muted',leading=23,weight=400):
  lines=textwrap.wrap(t,width=max(8,int(width/(size*.55))))
  for i,l in enumerate(lines): self.text(x,y+i*leading,l,size,color,weight)
  return len(lines)*leading
 def pill(self,x,y,t,kind='active'):
  bg,fg={'active':('light','teal'),'soon':('amberbg','amber'),'expired':('redbg','red'),'neutral':('blue','ink')}[kind]
  w=max(88,len(t)*7.0+28)
  self.rect(x,y,w,30,bg,15);self.text(x+14,y+20,t,12,fg,600)
  return w
 def button(self,x,y,t,w=150,kind='primary'):
  fill='teal' if kind=='primary' else ('red' if kind=='danger' else 'white')
  fg='white' if kind in ['primary','danger'] else 'ink'
  self.rect(x,y,w,44,fill,9,'line' if kind=='secondary' else None)
  self.text(x+w/2,y+28,t,14,fg,600,'middle')
 def field(self,x,y,label,value='',w=600,hint=None,error=None):
  self.text(x,y,label,14,'ink',600)
  self.rect(x,y+12,w,48,'white',8,'red' if error else 'line',1.5 if error else 1)
  self.text(x+15,y+43,value or 'Enter a value',15,'ink' if value else 'muted')
  if hint:self.text(x,y+80,hint,12,'muted')
  if error:self.text(x,y+80,error,12,'red',600)
 def note(self,x,y,w,h,title,body,bg='light'):
  self.rect(x,y,w,h,bg,14)
  self.text(x+22,y+32,title,16,'ink',600)
  self.para(x+22,y+59,body,w-44,14)
 def finish(self,name):
  if self.w>500:
   self.text(270,self.h-20,'STATIC INTERFACE DESIGN  /  Fictional sample data  /  Illustrative date: 14 Dec 2026',11,'muted')
  else:self.text(18,self.h-14,'STATIC DESIGN • 14 DEC 2026',9,'muted')
  self.e.append('</svg>');source='\n'.join(self.e)
  (SVG/f'{name}.svg').write_text(source,encoding='utf-8')
  doc=fitz.open(stream=source.encode(),filetype='svg')
  doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(PNG/f'{name}.png')
  print(name)

def shell(title,subtitle,active='Dashboard',action=None):
 s=Canvas();s.rect(0,0,232,960,'white',0);s.line(232,0,232,960)
 s.rect(25,34,38,42,'teal',12);s.text(44,63,'W',23,'white',700,'middle')
 s.text(75,56,'WarrantyMate',17,'ink',700);s.text(75,77,'A little peace of mind.',10,'muted')
 s.text(25,130,'YOUR WORKSPACE',10,'muted',700)
 for i,(n,tag) in enumerate([('Dashboard','01'),('My Products','02'),('Add Product','+'),('Backup & Restore','03'),('Explore concepts','04')]):
  y=154+i*61
  if n==active:s.rect(16,y,200,49,'light',10)
  s.text(33,y+31,tag,12,'teal' if n==active else 'muted',600)
  s.text(66,y+31,n,13,'teal' if n==active else 'ink',600 if n==active else 400)
 s.note(18,727,196,150,'Local by design','Export a backup to keep a copy of your records.')
 s.text(25,917,'No account. No uploads.',11,'muted')
 s.text(275,52,'PERSONAL WARRANTY WORKSPACE',11,'muted',600)
 s.text(1394,52,'MONDAY, 14 DEC 2026',11,'muted',500,'end')
 s.text(275,116,title,34,'ink',700)
 s.text(275,150,subtitle,15,'muted')
 if action:s.button(1222,88,action,170)
 return s

def productrow(s,y,letter,name,category,days,expiry,reminder=7,w=730,x=297):
 s.rect(x,y,w,90,'white',12,'line');s.rect(x+18,y+18,52,52,'light',12)
 s.text(x+44,y+52,letter,21,'teal',600,'middle')
 s.text(x+86,y+32,name,16,'ink',600);s.text(x+86,y+58,category+'  ·  '+expiry,12,'muted')
 s.pill(x+w-198,y+16,'Expiring Soon','soon');s.text(x+w-61,y+70,f'{days} days left',12,'amber',600,'end')
 s.text(x+w-22,y+49,'›',27,'muted',400,'middle')

def dashboard():
 s=shell('Your warranties, at a glance.','See what needs attention, then get on with your day.',action='+ Add Product')
 for i,(n,num,tip,bg) in enumerate([('Total products','6','Saved in this browser','white'),('Active','2','Coverage ahead','white'),('Expiring Soon','3','Ready for a quick check','amberbg'),('Expired','1','Keep details for reference','white')]):
  x=275+i*284;s.rect(x,190,266,130,bg,14,'line');s.text(x+20,220,n,14,'muted',600);s.text(x+20,270,num,36,'ink',700);s.text(x+20,299,tip,11,'muted')
 s.text(275,372,'Needs your attention',23,'ink',700);s.text(275,399,'Sorted by the nearest estimated deadline.',13,'muted')
 productrow(s,422,'W','Everyday smartwatch','Digital devices',2,'16 Dec 2026',w=748,x=275)
 productrow(s,528,'E','Wireless earbuds','Digital devices',5,'19 Dec 2026',w=748,x=275)
 productrow(s,634,'H','Front-load washing machine','Home appliances',18,'01 Jan 2027',30,w=748,x=275)
 s.note(1050,357,342,180,'A reminder you control','Each product has its own reminder period. The washing machine uses 30 days; digital devices use 7 days.','light')
 s.note(1050,558,342,166,'Open the app to check','Alerts appear here while WarrantyMate is open. Email and background notifications are future features.','white')
 s.rect(275,754,1117,100,'white',14,'line');s.text(297,788,'Keep a copy you control',18,'ink',600);s.text(297,817,'A JSON backup can restore your records in another browser.',14,'muted');s.button(1203,779,'Back up records',167,'secondary')
 s.finish('01-dashboard')

def add(validation=False):
 s=shell('Add a product','Four essentials. Optional details can wait.','Add Product')
 s.rect(275,190,716,690,'white',16,'line');s.text(301,226,'Product essentials',20,'ink',600);s.text(301,254,'Fields marked * are required.',12,'muted')
 s.field(301,295,'Product name *','Wireless earbuds',664)
 s.field(301,387,'Category *','Digital devices                      ▾',664)
 s.field(301,480,'Purchase date *','2026-12-14',320)
 s.field(645,480,'Warranty duration (months) *','0' if validation else '12',320,error='Enter 1–1200 whole months.' if validation else None)
 s.field(301,589,'Remind me before expiry (days)','7',320,hint='Default: 7 days. 0 means on the expiry day.')
 s.rect(301,699,664,50,'bg',8,'line');s.text(319,730,'+  More information',14,'ink',600);s.text(527,730,'Brand, channel, price and notes',12,'muted')
 s.button(301,793,'Save product',176);s.button(493,793,'Cancel',120,'secondary')
 if validation:
  s.note(1017,190,375,167,'Please check your warranty duration','The product has not been saved. Your other entries are retained. Enter a positive whole number of months.','redbg')
 else:
  s.rect(1017,190,375,292,'light',16);s.text(1041,228,'ESTIMATED EXPIRATION',12,'teal',700);s.text(1041,284,'14 Dec 2027',30,'ink',700);s.pill(1041,309,'Active');s.text(1041,375,'365 days remaining',18,'ink',600);s.para(1041,411,'Updates as you change the purchase date or warranty duration.',326,14)
 s.note(1017,511,375,164,'A useful estimate','Warranty dates are calculated in calendar months. Check the retailer or manufacturer terms for actual coverage.','white')
 s.note(1017,698,375,153,'Keep the original receipt','Use notes for an order reference. You do not need to upload an invoice or personal document.','white')
 s.finish('07-validation' if validation else '02-add')

def products(empty=False):
 s=shell('My Products','Find the right record without searching through old orders.','My Products',action='+ Add Product')
 s.rect(275,190,1117,215,'white',16,'line')
 s.field(299,223,'Search by product name','unknown product' if empty else 'Search products…',1069)
 s.field(299,315,'Category','Digital devices        ▾',290);s.field(609,315,'Status','All statuses        ▾',265);s.field(895,315,'Sort by','Nearest expiry         ▾',292)
 s.text(275,432,'0 products found' if empty else '3 of 6 products',14,'ink',600);s.text(1390,432,'Clear search & filters',13,'teal',600,'end')
 if empty:
  s.rect(275,462,1117,350,'white',16,'line');s.rect(765,500,90,90,'light',45);s.text(810,559,'?',40,'teal',600,'middle');s.text(833,638,'No matching products',25,'ink',700,'middle');s.text(833,675,'Try a different name or clear your filters.',15,'muted',400,'middle');s.button(733,714,'Clear search & filters',200)
 else:
  rows=[('W','Everyday smartwatch','16 Dec 2026','Expiring Soon','2 days left','soon'),('E','Wireless earbuds','19 Dec 2026','Expiring Soon','5 days left','soon'),('L','Everyday laptop','11 Aug 2027','Active','240 days left','active')]
  for i,(letter,name,date,status,remaining,kind) in enumerate(rows):
   y=463+i*121;s.rect(275,y,1117,105,'white',12,'line');s.rect(296,y+23,58,58,'light',13);s.text(325,y+60,letter,24,'teal',600,'middle');s.text(376,y+39,name,18,'ink',600);s.text(376,y+68,'Digital devices',13,'muted');s.text(748,y+38,'ESTIMATED EXPIRY',10,'muted',600);s.text(748,y+66,date,15,'ink');s.pill(958,y+20,status,kind);s.text(958,y+74,remaining,13,'amber' if kind=='soon' else 'teal',600);s.button(1223,y+31,'View details',145,'secondary')
 s.finish('08-empty-state' if empty else '03-products')

def details():
 s=shell('Front-load washing machine','Home appliances  /  HomeWorks','My Products')
 s.text(275,182,'‹  Back to My Products',13,'teal',600)
 s.rect(275,209,1117,187,'white',16,'line');s.pill(301,238,'Expiring Soon','soon');s.text(301,314,'18 days left',40,'ink',700);s.text(301,354,'Estimated coverage ends 01 Jan 2027',16,'muted');s.button(1210,252,'Edit product',156)
 s.rect(275,422,692,425,'white',16,'line');s.text(301,460,'Warranty details',20,'ink',600)
 for i,(label,value) in enumerate([('Purchase date','01 Jan 2025'),('Warranty duration','24 months'),('Estimated expiration','01 Jan 2027'),('Purchase channel','Appliance store'),('Price (your currency)','3299.00')]):
  y=507+i*46;s.text(301,y,label,14,'muted');s.text(938,y,value,15,'ink',500,'end');s.line(301,y+17,939,y+17)
 s.text(301,758,'NOTES',11,'muted',600);s.para(301,786,'Fictional demo record. After-sales contact: see the original retailer receipt.',626,14,'ink')
 s.rect(991,422,401,239,'light',16);s.text(1015,459,'Your reminder period',20,'ink',600);s.text(1015,499,'30 days before expiry',23,'ink',700);s.para(1015,536,'Change the reminder period through Edit product. Status updates immediately after saving.',352,14);s.button(1015,595,'Edit reminder',175,'secondary')
 s.note(991,683,401,164,'Estimated, not guaranteed','The seller or manufacturer determines eligibility. Keep your purchase evidence and review the original warranty terms.','white')
 s.text(275,893,'Delete product',13,'red',600);s.text(408,893,'You will be asked to confirm.',12,'muted')
 s.finish('04-details')

def backup():
 s=shell('Backup & Restore','Keep a portable copy of the records saved in this browser.','Backup & Restore')
 s.note(275,190,1117,89,'Local saving is different from backup','Clearing browser data or switching devices can remove access to local records. A JSON backup lets you restore them.','light')
 s.rect(275,302,540,240,'white',16,'line');s.text(301,342,'Export your records',22,'ink',600);s.text(301,375,'6 products ready to export',14,'muted');s.button(301,416,'Export JSON backup',218);s.button(536,416,'Export CSV',172,'secondary');s.para(301,497,'JSON restores records. CSV is for spreadsheet viewing.',485,13)
 s.rect(841,302,551,240,'white',16,'line');s.text(867,342,'Restore a JSON backup',22,'ink',600);s.para(867,375,'Select a WarrantyMate backup. You can review it before replacing anything.',495,14);s.button(867,431,'Choose JSON file',218,'secondary');s.text(867,507,'JSON only · maximum 5 MB · up to 2,000 products',12,'muted')
 s.rect(275,572,1117,294,'white',16,'line');s.pill(301,596,'Ready to review','active');s.text(301,655,'Replace 6 current products with 6 imported products?',23,'ink',700);s.text(301,693,'Selected file: example-backup.json  ·  Validation successful',14,'muted');s.para(301,733,'Import replaces the current collection; it does not merge. Export a backup first if you want to keep the current records.',1010,15)
 s.button(301,797,'Cancel',126,'secondary');s.button(443,797,'Replace current records',247,'danger');s.text(1380,899,'Illustrative import review state',11,'muted',400,'end')
 s.finish('05-backup')

def mobile():
 s=Canvas(414,960);s.rect(0,0,414,82,'white',0);s.rect(18,21,36,39,'teal',10);s.text(36,48,'W',21,'white',700,'middle');s.text(66,45,'WarrantyMate',19,'ink',700);s.text(66,65,'Saved on this device',10,'muted')
 s.text(18,122,'Your warranties,',27,'ink',700);s.text(18,157,'at a glance.',27,'ink',700);s.text(18,188,'Monday, 14 December 2026',13,'muted')
 s.button(18,212,'+ Add Product',378)
 for i,(n,v,bg) in enumerate([('Total','6','white'),('Active','2','white'),('Expiring','3','amberbg'),('Expired','1','white')]):
  x=18+(i%2)*197;y=278+(i//2)*99;s.rect(x,y,181,83,bg,11,'line');s.text(x+16,y+27,n,13,'muted');s.text(x+16,y+65,v,29,'ink',700)
 s.text(18,505,'Needs your attention',22,'ink',700)
 for i,(name,days,date) in enumerate([('Everyday smartwatch','2 days left','16 Dec 2026'),('Wireless earbuds','5 days left','19 Dec 2026')]):
  y=528+i*140;s.rect(18,y,378,124,'white',12,'line');s.text(34,y+30,name,17,'ink',600);s.text(34,y+55,date,13,'muted');s.pill(34,y+75,'Expiring Soon','soon');s.text(377,y+98,days,13,'amber',600,'end')
 s.text(18,821,'In-app reminders only. Back up your records.',11,'muted')
 s.rect(0,850,414,80,'white',0);s.line(0,850,414,850)
 for x,short,mark in [(41,'Dashboard','01'),(124,'My products','02'),(207,'Add','+'),(290,'Backups','03'),(373,'Previews','04')]:
  s.text(x,880,mark,14,'teal' if x==41 else 'muted',600,'middle');s.text(x,906,short,11,'teal' if x==41 else 'muted',600,'middle')
 s.finish('06-mobile')

def explore():
 s=shell('Explore concepts','Level 2 previews · These concepts are not complete production workflows.','Explore concepts')
 s.pill(275,188,'DESIGN PREVIEW','neutral');s.text(275,253,'Category-aware forms',22,'ink',700)
 for x,title,body in [(275,'Digital devices','A compact form for a phone, laptop or accessory. Brand stays optional.'),(845,'Home appliances','Optional after-sales contact guidance sits beside purchase and warranty details.')]:
  s.rect(x,278,547,200,'white',14,'line');s.text(x+24,316,title,19,'ink',600);s.para(x+24,350,body,495,14);s.rect(x+24,405,495,47,'bg',8,'line');s.text(x+39,435,'Optional notes / contact information',13,'muted')
 s.rect(275,504,1117,208,'white',14,'line');s.text(301,544,'Upcoming warranty timeline',22,'ink',600);s.text(301,575,'Illustrative dates and layout. Full timeline navigation is a future iteration.',13,'muted');s.line(334,627,1338,627,'line',4)
 for x,n,d in [(374,'Smartwatch','16 Dec'),(746,'Earbuds','19 Dec'),(1218,'Washing machine','01 Jan')]:
  s.rect(x-6,621,12,12,'teal',6);s.text(x,608,d,12,'teal',600,'middle');s.text(x,664,n,13,'ink',500,'middle')
 s.note(275,740,1117,128,'First-use guidance','1. Add the four essentials.  2. Review estimated dates.  3. Export a JSON backup. This helper is a static introductory concept; it is not a stateful onboarding tour.','light')
 s.finish('09-explore')

def alternative_table():
 s=Canvas();s.rect(0,0,1440,92,'white',0);s.text(38,57,'WarrantyMate',24,'ink',700);s.text(1403,54,'ALTERNATIVE A  /  NOT SELECTED',13,'red',600,'end')
 s.text(38,151,'All records',33,'ink',700);s.text(38,183,'Table-first management with inline editing and bulk actions.',15,'muted');s.button(1213,123,'+ New record',189)
 s.rect(38,216,1364,75,'white',12,'line');s.text(61,258,'Search records…',15,'muted');s.text(635,258,'All categories  ▾',14);s.text(892,258,'All statuses  ▾',14);s.text(1222,258,'Bulk delete',14,'red')
 xs=[62,93,330,518,688,846,1007,1157,1293]
 headers=['','Product','Category','Purchase','Months','Expiry','Days','Status','Actions']
 s.rect(38,315,1364,47,'light',6)
 for x,t in zip(xs,headers):s.text(x,345,t,12,'ink',600)
 rows=[['□','Everyday smartwatch','Digital','16 Dec 2025','12','16 Dec 2026','2','Expiring','Edit  /  ×'],['□','Wireless earbuds','Digital','19 Dec 2025','12','19 Dec 2026','5','Expiring','Edit  /  ×'],['□','Washing machine','Appliance','01 Jan 2025','24','01 Jan 2027','18','Expiring','Edit  /  ×'],['□','Electric kettle','Appliance','02 Dec 2025','12','02 Dec 2026','-12','Expired','Edit  /  ×'],['□','Mirrorless camera','Personal','14 Mar 2026','12','14 Mar 2027','90','Active','Edit  /  ×'],['□','Everyday laptop','Digital','11 Aug 2025','24','11 Aug 2027','240','Active','Edit  /  ×']]
 for i,row in enumerate(rows):
  y=362+i*62;s.rect(38,y,1364,62,'white' if i%2==0 else '#FAFBF9',0);s.line(38,y+62,1402,y+62)
  for x,t in zip(xs,row):s.text(x,y+38,t,12,'ink')
 s.note(38,779,654,111,'What this alternative does well','Supports scanning many records and repeated edits on a wide desktop screen.','light')
 s.note(714,779,688,111,'Reason it was not selected','Dense columns compete with urgent reminders; narrow screens need a different arrangement. Bulk actions add recovery demands.','amberbg')
 s.finish('10-alternative-table')

def alternative_wizard():
 s=Canvas();s.rect(0,0,1440,92,'white',0);s.text(38,57,'WarrantyMate',24,'ink',700);s.text(1403,54,'ALTERNATIVE B  /  NOT SELECTED',13,'red',600,'end')
 s.text(161,156,'Register a new product',34,'ink',700);s.text(161,188,'A mandatory multi-step wizard with final review.',15,'muted')
 for i,(n,label) in enumerate([('1','Product'),('2','Warranty'),('3','Details'),('4','Review')]):
  x=194+i*278
  if i<3:s.line(x+27,251,x+250,251,'line',3)
  s.rect(x-21,230,42,42,'teal' if i<2 else 'white',21,'teal' if i<2 else 'line');s.text(x,258,n,16,'white' if i<2 else 'muted',600,'middle');s.text(x,302,label,14,'ink' if i<2 else 'muted',600,'middle')
 s.rect(161,344,1118,379,'white',16,'line');s.text(192,387,'Step 2 of 4 · Warranty dates',23,'ink',700);s.field(192,442,'Purchase date *','2026-12-14',500);s.field(734,442,'Warranty duration (months) *','12',515);s.text(192,558,'Estimated expiration: 14 Dec 2027',17,'teal',600);s.text(192,590,'You will review all details before saving.',13,'muted');s.button(192,643,'Back',128,'secondary');s.button(1061,643,'Next: Details',187)
 s.note(161,755,542,135,'What this alternative does well','Reduces simultaneous fields and provides a guided sequence for unfamiliar users.','light');s.note(725,755,554,135,'Reason it was not selected','Four simple required fields do not need four steps. Revisiting earlier inputs adds navigation and separates the date preview from the full record.','amberbg')
 s.finish('11-alternative-wizard')

if __name__=='__main__':
 dashboard();add();products();details();backup();mobile();add(True);products(True);explore();alternative_table();alternative_wizard()
