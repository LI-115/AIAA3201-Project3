from pathlib import Path
import json,hashlib,argparse
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--prior-audit',type=Path,required=True);p.add_argument('--course-pdf',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
root=a.input;repo=Path(__file__).resolve().parents[2]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
old=json.loads(a.prior_audit.read_text())
files={}
for rel in ['nyu_depth_v2_labeled.mat','redownload/nyu_depth_v2_labeled_redownload.mat','splits.mat','davis_rollercoaster.mp4','MiddEval3-data-Q.zip','MiddEval3-GT0-Q.zip']:
 p=root/rel;files[rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
seqs=[]
for name in ['bmx-trees','tennis']:
 frames=sorted(p for p in (root/'dynamic_clips'/name).iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png'});masks=sorted((root/'dynamic_clips'/(name+'_mask')).glob('*.png'))
 assert frames and masks
 vals=set();h=hashlib.sha256();bad=[]
 old_rec=next(s for s in old['dynamic_sequences'] if s['name']==name);expected={x['name']:x['sha256'] for x in old_rec['files']}
 for p in frames:
  d=sha(p);h.update((p.name+' '+d+'\n').encode())
  if expected.get(p.name)!=d:bad.append(p.name)
 for p in masks:vals.update(int(x) for x in np.unique(np.asarray(Image.open(p))))
 assert len(frames)==old_rec['frames']
 seqs.append({'name':name,'rgb_frames':len(frames),'masks':len(masks),'mask_unique_values':sorted(vals),'has_metric_depth_files':bool(list((root/'dynamic_clips').glob(name+'*/*.pfm'))+list((root/'dynamic_clips').glob(name+'*/*.npy'))),'rgb_file_list_sha256':h.hexdigest(),'matches_prior_20261105_rgb_hashes':not bad,'matching_rgb_mask_stems':[p.stem for p in frames]==[p.stem for p in masks]})
parts={}
for part in ['trainingQ','testQ']:
 d=root/'MiddEval3'/part
 parts[part]={'scenes':len([x for x in d.iterdir() if x.is_dir()]),'im0_files':len(list(d.glob('*/im0.png'))),'gt0_files':len(list(d.glob('*/disp0GT.pfm')))}
expected_nyu='2d724b0c0ab358aa1ce5df855e5bd14a2279ab7202efe22f32a30d612dcb86aa'
pdf=a.course_pdf
out={'date':'2026-11-16','scope':'local copy inventory, file SHA and mask value audit; no server login, model inference, new full GT scan or training','announcement_provenance':'user-relayed shared course assets grouped by project; not an instruction dedicating a new dataset to Part3','course_pdf_sha256':sha(pdf),'course_pdf_pages':{'dataset_scope':2,'part3':4,'downloads':4,'protocol':5},'files':files,'middlebury':parts,'dynamic_sequences':seqs,'original_nyu_matches_verified_good':files['nyu_depth_v2_labeled.mat']['sha256']==expected_nyu,'redownload_nyu_matches_verified_good':files['redownload/nyu_depth_v2_labeled_redownload.mat']['sha256']==expected_nyu,'interpretation':'Shared project materials already supply the completed baselines. Additional RGB+binary-mask clips support optional qualitative/segmentation/application diagnostics, not a second supervised metric-depth training set. No extra data use or training activated.'}
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['files','course_pdf_pages']},indent=2))
