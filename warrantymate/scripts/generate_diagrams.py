"""Regenerate the report's original diagrams. Requires Graphviz (dot)."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'diagrams'
OUT.mkdir(parents=True, exist_ok=True)
COMMON = '''graph [fontname="DejaVu Sans", bgcolor="white", pad="0.3", nodesep="0.38", ranksep="0.65", dpi=190];
node [shape=box, style="rounded,filled", fontname="DejaVu Sans", fontsize=13, margin="0.17,0.12", fillcolor="#F1F6F4", color="#C5D7D0", fontcolor="#183A35", penwidth=1.1];
edge [fontname="DejaVu Sans", fontsize=10, color="#5E756D", fontcolor="#425D53", arrowsize=0.7, penwidth=1.1];'''
structure = '''digraph Architecture {
rankdir=TB;
''' + COMMON + '''
user [label="Individual user\nKeyboard / pointer / touch", fillcolor="#173F36", fontcolor="white"];
subgraph cluster_browser {
label="WARRANTYMATE · BROWSER APPLICATION"; labelloc="t"; labeljust="l"; color="#ABC4BA"; style="rounded"; fontname="DejaVu Sans"; fontsize=13;
ui [label="Presentation and navigation\nDashboard / products / details\nAdd and edit / backup\nLevel 2 design previews", fillcolor="#E7F1ED"];
interaction [label="Interaction controller\nRoutes and visible state\nSearch / filters / sorting\nConfirmations and feedback"];
core [label="Domain and validation functions\nValidate record and backup\nEstimate date and status\nSerialize JSON / CSV"];
storage [label="Local persistence\nlocalStorage\nSame origin and profile\nReport failed writes", fillcolor="#FFF2D7", color="#DBBF7B"];
ui -> interaction [label="actions / visible state", dir=both];
interaction -> core [label="validate / derive", dir=both];
interaction -> storage [label="load / committed writes", dir=both];
{rank=same; core; storage;}
}
files [label="User-controlled local files\nJSON backup and restore · CSV export", fillcolor="#EAF0F8", color="#BDCDE0"];
user -> ui [label="opens and interacts"];
core -> files [label="JSON import / export\nCSV export", dir=both];
}
'''
behavior = '''digraph Behavior {
rankdir=TB;
''' + COMMON + '''
start [shape=circle, label="", width=.17, fillcolor="#173F36", style=filled];
home [label="Dashboard\\nLoad records and review warnings", fillcolor="#173F36", fontcolor=white];
list [label="My Products\\nSearch / filter / sort", fillcolor="#E7F1ED"];
details [label="Warranty Details\\nDates / status / notes"];
form [label="Add / Edit Product\\nInput and expiry preview"];
delete [label="Confirm deletion\\nName the product", fillcolor="#FFF2D7", color="#DBBF7B"];
backup [label="Backup & Restore\\nChoose file or export", fillcolor="#EAF0F8", color="#BDCDE0"];
review [label="Review valid import\\nCount and replacement warning", fillcolor="#FFF2D7", color="#DBBF7B"];
start -> home [label="open / read local data"];
home -> form [label="add"];
home -> list [label="browse"];
home -> backup [label="backup"];
list -> list [label="change criteria"];
list -> details [label="open"];
details -> form [label="edit"];
form -> form [label="invalid input or\\nwrite failure:\\nretain + explain", color="#A34A33", fontcolor="#A34A33"];
form -> details [label="save committed"];
details -> delete [label="delete"];
delete -> details [label="cancel",style=dashed];
delete -> list [label="delete committed"];
backup -> backup [label="export / invalid file"];
backup -> review [label="validated JSON"];
review -> backup [label="cancel",style=dashed];
review -> list [label="replace committed"];
{rank=same; form; list; backup;}
{rank=same; details; review;}
}
'''
for name, source in [('01-structure',structure),('02-behavior',behavior)]:
    dot = OUT / f'{name}.dot'
    dot.write_text(source,encoding='utf-8')
    for extension in ['svg','png']:
        subprocess.run(['dot',f'-T{extension}',str(dot),'-o',str(OUT / f'{name}.{extension}')],check=True)
    print(name)
(OUT / '01-structure.mmd').write_text('''flowchart TB
  U["Individual user"] --> UI["Pages and navigation"]
  subgraph B["Browser application"]
    UI <--> C["Interaction controller"]
    C <--> D["Validation and date/status functions"]
    C <--> S["localStorage"]
    UI -.-> P["Level 2 design previews"]
  end
  D <--> F["Local JSON and CSV files"]
''',encoding='utf-8')
(OUT / '02-behavior.mmd').write_text('''stateDiagram-v2
  [*] --> Dashboard: Open / load records
  Dashboard --> Products: Browse
  Products --> Products: Search / filter / sort
  Products --> Details: Open
  Details --> Products: Back
  Dashboard --> Form: Add
  Details --> Form: Edit
  Form --> Form: Invalid or write failure / show errors
  Form --> Details: Validate and persist / saved
  Form --> Products: Cancel new record / confirm discard
  Form --> Details: Cancel edit / confirm discard
  Details --> DeleteConfirmation: Delete
  DeleteConfirmation --> Details: Cancel
  DeleteConfirmation --> Products: Confirm and persist
  Dashboard --> Backup: Backup and restore
  Backup --> Backup: Export / download requested
  Backup --> ImportReview: Valid JSON / preview count
  Backup --> Backup: Invalid JSON / preserve records
  ImportReview --> Backup: Cancel
  ImportReview --> Products: Confirm replacement and persist
''',encoding='utf-8')
