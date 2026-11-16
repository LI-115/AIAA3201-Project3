"""Add native movie relationships to the single poster on slide8; preserve all layouts.
Primary schema reference:
https://learn.microsoft.com/en-us/office/open-xml/presentation/how-to-add-a-video-to-a-slide-in-a-presentation
https://learn.microsoft.com/en-us/openspecs/office_standards/ms-pptx/5e1b21c6-979f-45c5-8a46-fbef53a6e80a
"""
import argparse,zipfile,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--movie',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists()
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','p14':'http://schemas.microsoft.com/office/powerpoint/2010/main','mc':'http://schemas.openxmlformats.org/markup-compatibility/2006'}
for prefix,uri in ns.items():E.register_namespace(prefix,uri)
def q(prefix,name):return '{'+ns[prefix]+'}'+name
with zipfile.ZipFile(a.input) as z: parts={n:z.read(n) for n in z.namelist()}
slide=E.fromstring(parts['ppt/slides/slide8.xml']);pics=slide.findall('.//p:pic',ns);assert len(pics)==1
pic=pics[0];nv=pic.find('p:nvPicPr',ns);cnv=nv.find('p:cNvPr',ns);cnv.set('name','Depth comparison movie');cnv.set('descr','Presentation replay of the same70 source frames, normal then0.25x')
E.SubElement(cnv,q('a','hlinkClick'),{'action':'ppaction://media'})
rels=E.fromstring(parts['ppt/slides/_rels/slide8.xml.rels']);rel_ns='http://schemas.openxmlformats.org/package/2006/relationships'
ids={r.attrib['Id'] for r in rels};new_ids=[]
for kind,uri in [('Video','http://schemas.openxmlformats.org/officeDocument/2006/relationships/video'),('Media','http://schemas.microsoft.com/office/2007/relationships/media')]:
 rid='rIdMovie'+kind;assert rid not in ids;new_ids.append(rid)
 E.SubElement(rels,'{'+rel_ns+'}Relationship',{'Id':rid,'Type':uri,'Target':'../media/midterm_depth_demo.mp4'})
app=nv.find('p:nvPr',ns)
E.SubElement(app,q('a','videoFile'),{q('r','link'):new_ids[0]})
exts=E.SubElement(app,q('p','extLst'));ext=E.SubElement(exts,q('p','ext'),{'uri':'{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}'})
E.SubElement(ext,q('p14','media'),{q('r','embed'):new_ids[1]})
slide.set(q('mc','Ignorable'),'p14')
# Native media starts on slide entry; verified in macOS PowerPoint.
assert slide.find('p:timing',ns) is None
timing=E.SubElement(slide,q('p','timing'));tn=E.SubElement(timing,q('p','tnLst'));par=E.SubElement(tn,q('p','par'))
root=E.SubElement(par,q('p','cTn'),{'id':'1','dur':'indefinite','restart':'never','nodeType':'tmRoot'})
children=E.SubElement(root,q('p','childTnLst'));video=E.SubElement(children,q('p','video'))
media=E.SubElement(video,q('p','cMediaNode'),{'vol':'80000'});node=E.SubElement(media,q('p','cTn'),{'id':'2','fill':'hold','display':'0'})
conds=E.SubElement(node,q('p','stCondLst'));E.SubElement(conds,q('p','cond'),{'delay':'0'})
target=E.SubElement(media,q('p','tgtEl'));E.SubElement(target,q('p','spTgt'),{'spid':cnv.attrib['id']})
ct=E.fromstring(parts['[Content_Types].xml']);ctns='http://schemas.openxmlformats.org/package/2006/content-types'
if not any(e.attrib.get('Extension')=='mp4' for e in ct):E.SubElement(ct,'{'+ctns+'}Default',{'Extension':'mp4','ContentType':'video/mp4'})
E.register_namespace('',ctns)
for name,tree in [('ppt/slides/slide8.xml',slide),('ppt/slides/_rels/slide8.xml.rels',rels),('[Content_Types].xml',ct)]:parts[name]=E.tostring(tree,encoding='utf-8',xml_declaration=True)
parts['ppt/media/midterm_depth_demo.mp4']=a.movie.read_bytes()
with zipfile.ZipFile(a.output,'w',zipfile.ZIP_DEFLATED) as z:
 for name,blob in parts.items():z.writestr(name,blob)
print('NATIVE_MOVIE_EMBEDDED',len(parts['ppt/media/midterm_depth_demo.mp4']),'bytes')
