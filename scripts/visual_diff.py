#!/usr/bin/env python3
"""Create review-only highlighted Draw.io copies; never alter source diagrams."""
import sys, copy, base64, zlib, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path

def load(path):
    doc=ET.parse(path)
    index={}
    for page in doc.getroot().findall('diagram'):
        model=page.find('mxGraphModel')
        if model is None:
            model=ET.fromstring(urllib.parse.unquote(zlib.decompress(base64.b64decode(page.text.strip()),-15).decode()))
            page.text=None
            page.append(model)
        root=model.find('root')
        for item in root:
            cell=item if item.tag=='mxCell' else item.find('mxCell')
            if cell is None or not (cell.get('vertex')=='1' or cell.get('edge')=='1'): continue
            key=(page.get('id'),item.get('id') or cell.get('id'))
            index[key]=(item,cell)
    return doc,index

def signature(item):
    def canonical(e):
        return (e.tag,tuple(sorted(e.attrib.items())),(e.text or '').strip(),tuple(canonical(c) for c in e))
    return canonical(item)

def paint(cell,color,fill):
    style=dict(x.split('=',1) for x in cell.get('style','').split(';') if '=' in x)
    # Preserve named styles such as swimlane, as well as geometry and shape.
    flags=[x for x in cell.get('style','').split(';') if x and '=' not in x]
    style.update(strokeColor=color,strokeWidth='3',opacity='100',fontColor='#111827')
    if cell.get('edge')!='1':
        style.update(fillColor=fill)
        if 'swimlane' in flags or style.get('shape')=='swimlane':
            style['swimlaneFillColor']='#ffffff'
    cell.set('style',';'.join(flags+[f'{k}={v}' for k,v in style.items()])+';')

before,after,out=map(Path,sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
a,ai=load(before); b,bi=load(after)
added=bi.keys()-ai.keys(); removed=ai.keys()-bi.keys()
modified={k for k in ai.keys()&bi.keys() if signature(ai[k][0])!=signature(bi[k][0])}
for k in removed: paint(ai[k][1],'#dc2626','#fee2e2')
for k in added: paint(bi[k][1],'#15803d','#dcfce7')
for k in modified:
    paint(ai[k][1],'#d97706','#fef3c7')
    paint(bi[k][1],'#d97706','#fef3c7')
a.write(out/'before-highlight.drawio',encoding='utf-8',xml_declaration=True)
b.write(out/'after-highlight.drawio',encoding='utf-8',xml_declaration=True)
print(f'Added: {len(added)} | Removed: {len(removed)} | Modified: {len(modified)}')
