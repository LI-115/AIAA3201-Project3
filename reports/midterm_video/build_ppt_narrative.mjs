import {buildVisualRevision} from './build_ppt_visual_revision.mjs';

// Reuse the illustrated source slides, then group evidence by evaluation question.
export async function buildNarrative(presentation,{fs,repo,buildDir}) {
  await buildVisualRevision(presentation,{fs,repo,buildDir});
  const original=await presentation.inspect({select:'$.slides[*]',include:['id']});
  const order=[0,1,2,4,5,7,8,6];
  presentation.slides.keep(order);
  presentation.slides.reorder(order.map(i=>original.records[i].id));
  const C={navy:'#142D46',teal:'#008C8C',ink:'#263C4D',muted:'#617585',line:'#DCE5EB'};
  const text=(s,name,value,x,y,w,h,size=24,color=C.ink,bold=false)=>{
    const sh=s.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
    sh.text=value;sh.text.style={fontFamily:'Arial',fontSize:size,color,bold,insets:0,verticalAlignment:'top',wrap:'word'};return sh;
  };
  const set=(s,name,value)=>{const sh=s.shapes.items.find(x=>x.name===name);if(!sh)throw Error('Missing shape '+name);sh.text=value;};
  const titles=['Depth Estimation','Approach and Evaluation','Stereo Geometry Baseline','Metric Depth: Quantitative Baseline','Metric Depth: Variation Across Images','Metric Depth: Error Diagnosis','Metric Depth: Remaining Errors','Video Depth: Temporal Stability'];
  const groups=['','RESEARCH QUESTIONS','FOUNDATION','METRIC ACCURACY','METRIC ACCURACY','METRIC ACCURACY','METRIC ACCURACY','TEMPORAL STABILITY'];
  for(let i=0;i<8;i++){
    const s=presentation.slides.items[i];set(s,'page-number',`${i+1} / 10`);
    if(i){set(s,'slide-title',titles[i]);text(s,'section-label',groups[i],64,18,1152,22,16,C.teal,true);}
  }
  const intro=presentation.slides.items[1];
  text(intro,'evaluation-goals','Goals: accurate distances on NYU and stable relative depth across video frames',64,115,1152,27,21,C.ink);
  // Four concise limitations distinguish observed model errors from evidence gaps.
  const add=(title,number)=>{const s=presentation.slides.add({width:1280,height:720});s.background.fill='#FFFFFF';text(s,'section-label','LIMITATIONS AND NEXT STEPS',64,18,1152,22,16,C.teal,true);text(s,'slide-title',title,64,46,1152,70,44,C.navy,true);text(s,'page-number',`${number} / 10`,1150,686,66,20,15,C.muted);return s;};
  const table=(s,values,pos,widths)=>{
    const t=s.tables.add({rows:values.length,columns:values[0].length,...pos,columnWidths:widths,values});
    t.borders.assign({style:'solid',fill:C.line,width:.8});
    for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
      const cell=t.getCell(r,c);cell.fill=r===0?C.navy:(r%2===0?'#F3F7F9':'#FFFFFF');
      cell.text.style={fontFamily:'Arial',fontSize:23,color:r===0?'#FFFFFF':C.ink,bold:r===0,insets:12};
    }
    return t;
  };
  let s=add('Current Limitations',9);
  table(s,[['Limitation','Current evidence','What remains unresolved'],
    ['Local depth errors','Boundary AbsRel 0.146\nOther valid pixels 0.113','Boundary improvement\nis still untested'],
    ['Errors beyond edges','Boundary band contributes 20%\nof existing total AbsRel','Most existing error lies\noutside the band'],
    ['Video evidence','One 70-frame clip\nNo depth ground truth','Limited generalization\nand accuracy evidence'],
    ['Unfinished validation','No improvement, ablation\nor application experiment','Next-stage benefits\nremain unknown']
  ],{left:64,top:154,width:1152,height:430},[260,475,417]);
  text(s,'limitations-takeaway','Verified baselines provide a starting point. Improvement gains remain unmeasured.',64,622,1152,54,27,C.teal,true);
  s=add('Future Optimization and Validation',10);
  text(s,'priority-candidate','Priority candidate: RGB-guided local edge refinement',64,143,1152,45,30,C.teal,true);
  text(s,'priority-risk','Test local gains while checking for global and nonboundary errors',64,197,1152,36,26,C.ink);
  table(s,[['Stage','Proposed experiment','Acceptance check'],
    ['Dev795','Baseline vs ordinary smoothing\nvs RGB-guided refinement','Global and boundary\ndepth errors'],
    ['Ablation','Remove RGB guidance\nwith the same smoothing settings','Separate guidance benefits\nfrom smoothing effects'],
    ['Freeze and test','Freeze first, then full test654\nand a fixed-setting blur demo','Report accuracy, cost\nand failure cases']
  ],{left:64,top:252,width:1152,height:312},[235,510,407]);
  text(s,'later-extension','Later: qualitative video stress tests on the provided BMX/tennis clips',64,605,1152,35,25,C.ink);
  text(s,'future-scope','All optimization and application work is proposed. Extra clips have no metric depth labels.',64,656,1120,28,18,C.muted);

  const times=['00:00–00:15','00:15–00:40','00:40–01:05','01:05–01:35','01:35–01:55','01:55–02:20','02:20–02:40','02:40–03:25','03:25–04:00','04:00–04:40'];
  const narration=await fs.readFile(repo+'/reports/midterm_video/NARRATION_STORY_EN.md','utf8');
  const parts=narration.split(/^## /m).slice(1,11).map(x=>x.split('\n').slice(1).join('\n').trim());
  const evidence=[
    'reports/midterm_video/ppt_visual_revision_20261116.json',
    'docs/parts/part1a-stereo/README.md; docs/parts/part2a-nyu/README.md; docs/parts/video-comparison.md',
    'results/part1a-stereo/summary.json; reports/midterm_video/assets/provenance.json',
    'results/part2a-nyu/dev795/summary.json; results/part2a-nyu/test654/summary.json',
    'results/part3-diagnostics/dev795_20261115/cases.json',
    'results/part3-diagnostics/dev795_20261115/regions.csv; analysis_notes.json',
    'results/part3-diagnostics/dev795_20261115/cases.json; analysis_notes.json',
    'results/video-comparison70/summary.json; human_review_20261115.json',
    'results/part3-diagnostics/dev795_20261115/analysis_notes.json; results/video-comparison70/human_review_20261115.json; STATUS.md',
    'docs/parts/part3-improvement/README.md; reports/midterm_video/DATASET_SCOPE_REVIEW.md'
  ];
  const cues=[
    'Introduce both names. State the accuracy and stability goals.',
    'Stereo is a geometry foundation. Metric and video evaluation are parallel questions. Official pretrained weights remain frozen.',
    'MAE is scene-equal on the valid prediction/GT intersection; coverage uses valid GT. Keep both numbers visible.',
    'Test rows are the unchanged frozen baseline. The displayed dining room comes from development data, nearest median AbsRel.',
    'Both examples come from the6 previously fixed cases. Their variation does not estimate average performance.',
    'Values are conditional image means with different support. GT jumps are proxies. The20% is a contribution to existing image-equal AbsRel.',
    'These are selected cases. Physical causes remain uncertain, including filled-GT/RGB discrepancies.',
    'Movie auto-starts on entry: normal then explicitly labelled0.25x. Same70 real frames, fixed mapping per method, no GT or numerical ranking. One user observation.',
    'Separate model limitations, evidence limitations and unfinished work. The band statistic does not prove a refinement will help.',
    'One primary candidate, not an implemented method. Onlydev795 for selection. Freeze beforetest654. Extra clips are later qualitative extensions, not a new labelled training set.'
  ];
  if(parts.length!==10)throw Error('Expected10 narration sections');
  for(let i=0;i<10;i++){
    const slide=presentation.slides.items[i];
    slide.speakerNotes.text=`Target section: ${times[i]}\n\n${parts[i]}\n\nPresenter cue: ${cues[i]}\n\nSources: ${evidence[i]}\nOfficial methods: https://github.com/DepthAnything/Depth-Anything-V2 ; https://github.com/DepthAnything/Video-Depth-Anything ; https://github.com/lpiccinelli-eth/UniDepth`;
    const png=await presentation.export({slide,format:'png',scale:1});
    await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await png.arrayBuffer()));
    const layout=await slide.export({format:'layout'});await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.layout.json`,await layout.text());
  }
  await fs.writeFile(buildDir+'/presentation.proto.json',JSON.stringify(presentation.toProto()));
  return {slideCount:10,movieSlide:8,chartSlide:6,tableSlides:[2,4,9,10],plannedSeconds:280};
}
