import json,html,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
r=json.loads((root/'data/resume.en.json').read_text()); b=r['basics']; assert all(isinstance(b[k],str) for k in ('name','label','summary'))
lines=['# '+b['name'],b['label'],b['url'],'## Professional summary',b['summary']]
for key,title in [('skills','Technical skills'),('projects','Selected AI engineering projects'),('work','Professional experience'),('internships','Early career & internships'),('education','Education & specialisations'),('languages','Languages')]:
 assert isinstance(r[key],list);lines.append('## '+title)
 for row in r[key]:
  if isinstance(row,str): lines.append('- '+row);continue
  for k,v in row.items():
   if isinstance(v,list): lines.extend('- '+x for x in v)
   else: assert isinstance(v,str);lines.append(v)
out=root/'output';out.mkdir(exist_ok=True);(out/'resume.en.md').write_text('\n\n'.join(lines))
body=''.join(('<h1>'+html.escape(x[2:])+'</h1>' if x.startswith('# ') else '<h2>'+html.escape(x[3:])+'</h2>' if x.startswith('## ') else '<p>'+html.escape(x)+'</p>') for x in lines)
page='<!doctype html><html lang="en"><meta charset="utf-8"><style>body{font:11pt Arial;color:#17283b}h1{font-size:23pt}h2{font-size:14pt;border-bottom:1px solid #bbb;break-after:avoid}p{margin:5pt 0;orphans:2;widows:2}</style>'+body+'</html>'
(out/'resume.en.html').write_text(page)
with sync_playwright() as pw:
 browser=pw.chromium.launch(); tab=browser.new_page();tab.set_content(page);tab.pdf(path=str(out/'resume.en.pdf'),format='A4',margin=dict(top='15mm',bottom='15mm',left='16mm',right='16mm'));browser.close()
