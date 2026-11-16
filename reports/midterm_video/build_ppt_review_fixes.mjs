import {buildNarrative} from './build_ppt_narrative.mjs';

// A focused revision of v5. Keep all scientific results and the ten-slide order.
export async function buildReviewFixes(presentation,{fs,repo,buildDir}) {
  await buildNarrative(presentation,{fs,repo,buildDir});
  const slides=presentation.slides.items;
  const C={navy:'#142D46',teal:'#008C8C',ink:'#263C4D',muted:'#617585'};
  const shape=(i,name)=>{const s=slides[i].shapes.items.find(x=>x.name===name);if(!s)throw Error('Missing '+name);return s;};
  const set=(i,name,value)=>{shape(i,name).text=value;};
  const addText=(i,name,value,position,size,color=C.ink,bold=false)=>{
    const s=slides[i].shapes.add({geometry:'textbox',name,position,fill:'none',line:{fill:'none',width:0}});
    s.text=value;s.text.style={fontFamily:'Arial',fontSize:size,color,bold,insets:0,verticalAlignment:'top',wrap:'word'};return s;
  };
  const methods=slides[1].tables.items[0];
  methods.cells.set(0,2,'How it works');
  methods.cells.set(1,2,'Match left/right\nDisparity + calibration');
  methods.cells.set(2,2,'Single RGB image\nPredict distances');
  methods.cells.set(3,2,'DAV2: per frame\nVDA: jointly over time');
  set(1,'thumb-label-0','Stereo: left image');set(1,'thumb-label-1','Stereo: right image');
  for(const [i,side] of [[0,'left'],[1,'right']]){
    const img=slides[1].images.items[i];
    img.replace({path:buildDir+'/media/stereo_'+side+'.png',contentType:'image/png',alt:'Middlebury trainingQ Shelves '+side+' input image',fit:'contain'});
    img.crop={left:0,top:0,right:0,bottom:0};
    const height=178*497/738;img.position={left:i===0?64:250,top:473+(133.5-height)/2,width:178,height};
  }
  const metrics=slides[3].tables.items[0];
  metrics.cells.set(0,2,'AbsRel ↓');metrics.cells.set(0,3,'RMSE (m) ↓');metrics.cells.set(0,4,'δ1 ↑');
  set(3,'nyu-caption','NYU1426: nearest median dev error. Yellow box = evaluation crop. Meters, image-equal metrics, no GT scale alignment.');
  shape(3,'nyu-caption').text.style={fontFamily:'Arial',fontSize:16,color:C.muted,insets:0};
  set(4,'gallery-caption','Yellow box = evaluation crop. Selected dev cases. GT/prediction 0–10 m. Error display caps at 0.5.');
  set(6,'cases-caption','Yellow box = evaluation crop. Selected dev cases. Error display caps at 0.5. Physical causes remain uncertain.');
  set(5,'diagnosis-message','Boundary regions have higher local error,\nbut most error lies elsewhere.');
  shape(5,'diagnosis-message').position={left:64,top:583,width:1152,height:70};
  set(5,'diagnosis-limits','Band: 15% of valid pixels, 20% of existing AbsRel. GT depth jumps are a proxy for boundaries.');
  set(7,'movie-cue','');
  shape(7,'human-observation').position={left:64,top:482,width:1152,height:48};
  shape(7,'video-limits').position={left:64,top:553,width:1152,height:84};
  addText(9,'refinement-target','Target: existing UniDepthV2 depth predictions',{left:64,top:133,width:1152,height:34},27,C.navy,true);
  set(9,'priority-risk','Inputs: corresponding RGB image + frozen depth prediction');
  shape(9,'priority-risk').position={left:64,top:171,width:1152,height:30};shape(9,'priority-risk').text.style={fontFamily:'Arial',fontSize:24,color:C.ink,insets:0};
  set(9,'priority-candidate','Proposed: RGB-guided local depth post-processing');
  shape(9,'priority-candidate').position={left:64,top:207,width:1152,height:36};shape(9,'priority-candidate').text.style={fontFamily:'Arial',fontSize:27,color:C.teal,bold:true,insets:0};
  slides[9].tables.items[0].cells.set(1,2,'Boundary / nonboundary /\nwhole-image errors + runtime');
  const times=['00:00–00:15','00:15–00:55','00:55–01:20','01:20–01:50','01:50–02:02','02:02–02:27','02:27–02:40','02:40–03:25','03:25–04:00','04:00–04:40'];
  const script=await fs.readFile(repo+'/reports/midterm_video/NARRATION_REVIEW_EN.md','utf8');
  const parts=script.split(/^## /m).slice(1,11).map(x=>x.split('\n').slice(1).join('\n').trim());
  if(parts.length!==10)throw Error('Expected ten narration sections');
  const sources=[
    'reports/midterm_video/ppt_narrative_20261117.json',
    'docs/parts/part1a-stereo/README.md; docs/parts/part2a-nyu/README.md; docs/parts/video-comparison.md; Middlebury trainingQ/Shelves/im0.png and im1.png (input SHA in review-fixes manifest)',
    'results/part1a-stereo/summary.json; reports/midterm_video/assets/provenance.json',
    'results/part2a-nyu/dev795/summary.json; results/part2a-nyu/test654/summary.json; scripts/check_nyu_protocol.py',
    'results/part3-diagnostics/dev795_20261115/cases.json',
    'results/part3-diagnostics/dev795_20261115/regions.csv; results/part3-diagnostics/dev795_20261115/analysis_notes.json',
    'results/part3-diagnostics/dev795_20261115/cases.json; results/part3-diagnostics/dev795_20261115/analysis_notes.json',
    'results/video-comparison70/summary.json; results/video-comparison70/human_review_20261115.json',
    'results/part3-diagnostics/dev795_20261115/analysis_notes.json; STATUS.md',
    'docs/parts/part3-improvement/README.md; reports/midterm_video/DATASET_SCOPE_REVIEW.md'
  ];
  const cues=[
    'Names and IDs remain in user-supplied order.',
    'Stereo inputs are the true left and right images of the same Shelves scene. The method table explains principles. NYU and video experiments are parallel.',
    'MAE uses valid prediction/GT intersection, scene-equal; coverage uses all valid GT.',
    'Lower AbsRel/RMSE, higher delta1. Delta1 uses max(pred/GT, GT/pred) <1.25. Yellow box marks the evaluation crop, not an error annotation. Filled GT, meters, fixed crop, prediction clipping and image-equal means remain unchanged.',
    'A quick example only. Both cases follow the already-fixed selection rules; do not read every panel.',
    'Conditional image means with different distance supports. GT jumps are proxies. The 20% describes existing image-equal AbsRel, not expected future gains.',
    'A quick example only. Filled GT/RGB discrepancies do not establish physical causes.',
    'Automatic entry playback: normal then explicitly labelled 0.25x replay of the same 70 frames. This operational cue belongs here, not on the slide. One user observation, relative depth and fixed mapping per method, no video GT or global model ranking.',
    'No measured improvement gains. Boundary statistics motivate a hypothesis, not a promise.',
    'Proposed post-processing of UniDepthV2 output, not network training. RGB and frozen depth are inputs. Only dev795 for selection; check boundary, nonboundary and whole-image error plus added runtime. Freeze before full test654. No improvement/ablation/application has been implemented.'
  ];
  for(let i=0;i<10;i++){
    const slide=slides[i];
    slide.speakerNotes.text=`Target section: ${times[i]}\n\n${parts[i]}\n\nPresenter cue: ${cues[i]}\n\nSources: ${sources[i]}\nOfficial methods: https://github.com/DepthAnything/Depth-Anything-V2 ; https://github.com/DepthAnything/Video-Depth-Anything ; https://github.com/lpiccinelli-eth/UniDepth`;
    const png=await presentation.export({slide,format:'png',scale:1});
    await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await png.arrayBuffer()));
    const layout=await slide.export({format:'layout'});await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.layout.json`,await layout.text());
  }
  await fs.writeFile(buildDir+'/presentation.proto.json',JSON.stringify(presentation.toProto()));
  return {slideCount:10,movieSlide:8,tableSlides:[2,4,9,10],chartSlide:6,plannedSeconds:280,methodsSeconds:40};
}
