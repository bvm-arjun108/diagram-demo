#!/usr/bin/env python3
"""Compare draw.io cells by page and ID; handles compressed and plain pages."""
import base64, zlib, urllib.parse, xml.etree.ElementTree as ET, sys, html, re

def cells(path):
    root=ET.parse(path).getroot(); result={}
    for page in root.findall('diagram'):
        model=page.find('mxGraphModel')
        if model is None:
            model=ET.fromstring(urllib.parse.unquote(zlib.decompress(base64.b64decode(page.text.strip()),-15).decode()))
        for c in model.findall('.//mxCell'):
            if c.get('vertex')!='1' and c.get('edge')!='1': continue
            key=(page.get('id'),c.get('id')); result[key]=dict(c.attrib)
            g=c.find('mxGeometry'); result[key]['geometry']=ET.tostring(g,encoding='unicode').strip() if g is not None else ''
    return result

def describe(c, mapping, page):
    def label(i): return mapping.get((page,i),{}).get('value') or i or '?'
    if c.get('edge')=='1': value=f"{label(c.get('source'))} -> {label(c.get('target'))} ({c.get('value','')})"
    else: value=c.get('value') or c.get('id')
    return html.unescape(re.sub('<[^>]+>','',value)).replace('\n',' ')

a,b=map(cells,sys.argv[1:3]); print('# Diagram change summary\n')
for name,keys,m in [('Added',b.keys()-a.keys(),b),('Removed',a.keys()-b.keys(),a),('Modified',{k for k in a.keys()&b.keys() if a[k]!=b[k]},b)]:
    print(f'## {name} ({len(keys)})\n')
    for k in sorted(keys): print('- '+describe(m[k],m,k[0]))
    if not keys: print('- None')
    print()
