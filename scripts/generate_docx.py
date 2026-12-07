import json
from pathlib import Path
from docx import Document
from docx.shared import Mm, Pt, RGBColor

root = Path(__file__).resolve().parents[1]
r = json.loads((root / 'data/resume.en.json').read_text(encoding='utf-8'))
doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Mm(210), Mm(297)
s.top_margin = s.bottom_margin = Mm(16)
s.left_margin = s.right_margin = Mm(18)
for name in ('Normal', 'List Bullet', 'Heading 1', 'Heading 2', 'Title'):
    st = doc.styles[name]
    st.font.name = 'Calibri'
    st.font.size = Pt(11)
    st.font.color.rgb = RGBColor.from_string('17283B')
    st.paragraph_format.space_after = Pt(4)
for name, size in [('Title', 25), ('Heading 1', 15), ('Heading 2', 12)]:
    st = doc.styles[name]
    st.font.size = Pt(size)
    st.font.bold = True
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(9)
b = r['basics']
doc.add_paragraph(b['name'], 'Title')
doc.add_paragraph(b['label'])
doc.add_paragraph(b['url'])
doc.add_heading('Professional summary', 1)
doc.add_paragraph(b['summary'])
for key, title in [('skills','Technical skills'),('projects','Selected AI engineering projects'),('work','Professional experience'),('internships','Early career & internships'),('education','Education & specialisations'),('languages','Languages')]:
    if not r[key]: continue
    doc.add_heading(title, 1)
    for row in r[key]:
        if isinstance(row, str):
            doc.add_paragraph(row, 'List Bullet'); continue
        if key == 'skills':
            p = doc.add_paragraph(); p.add_run(row['name'] + ': ').bold = True; p.add_run(', '.join(row['keywords'])); continue
        if key == 'languages':
            doc.add_paragraph(row['language'] + ' — ' + row['fluency']); continue
        fields = {'work':('position','name','dateLabel'), 'education':('studyType','institution','dateLabel'), 'projects':('name','type')}[key]
        doc.add_heading(' — '.join(row[k] for k in fields[:2] if row.get(k)), 2)
        for k in fields[2:]:
            if row.get(k): doc.add_paragraph(row[k]).paragraph_format.keep_with_next = True
        for k,v in row.items():
            if k in fields: continue
            if isinstance(v,list):
                for item in v: doc.add_paragraph(item,'List Bullet')
            elif v: doc.add_paragraph(v)
out = root / 'output'; out.mkdir(exist_ok=True)
doc.save(out / 'resume.en.docx')
