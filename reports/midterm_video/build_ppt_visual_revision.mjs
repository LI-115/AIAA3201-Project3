// Author inside artifactSession.run; pass its callback-scoped presentation and host fs.
export async function buildVisualRevision(presentation, {fs,repo,buildDir}) {
  const FONT='Arial', C={navy:'#142D46',teal:'#008C8C',ink:'#263C4D',muted:'#617585',paper:'#F7F9FB',line:'#DCE5EB',coral:'#C76879'};
  const current=presentation.slides.items.length;
  if(current) presentation.slides.delete(Array.from({length:current},(_,i)=>i));
  presentation.theme.defaultFont=FONT;
  const narration=await fs.readFile(repo+'/reports/midterm_video/NARRATION_VISUAL_EN.md','utf8');
  const scripts=narration.split(/^## /m).slice(1,11).map(x=>x.split('\n').slice(1).join('\n').trim());
  const regions=(await fs.readFile(repo+'/results/part3-diagnostics/dev795_20261115/regions.csv','utf8')).trim().split('\n').map(x=>x.replace(/\r$/,'').split(','));
  const headers=regions.shift();const data=regions.map(r=>Object.fromEntries(headers.map((k,i)=>[k,r[i]])));
  const depth=data.filter(r=>r.group.startsWith('depth_'));
  const boundary=data.filter(r=>['gt_boundary_band','gt_nonboundary'].includes(r.group));
  const plain=(slide,name,value,x,y,w,h,size=24,color=C.ink,bold=false)=>{
    const shape=slide.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
    shape.text=value;shape.text.style={fontFamily:FONT,fontSize:size,color,bold,insets:0,verticalAlignment:'top',wrap:'word'};return shape;
  };
  const add=(title,index)=>{const s=presentation.slides.add({width:1280,height:720});s.background.fill='#FFFFFF';plain(s,'slide-title',title,64,46,1152,70,44,C.navy,true);plain(s,'page-number',`${index} / 10`,1150,686,66,20,15,C.muted);return s;};
  const notes=(s,i,source,extra='')=>{s.speakerNotes.text=`Target section: ${['00:00–00:20','00:20–00:50','00:50–01:10','01:10–01:30','01:30–02:00','02:00–02:25','02:25–03:15','03:15–03:55','03:55–04:20','04:20–04:40'][i]}\n\n${scripts[i]}\n\nPresenter cue: ${extra}\n\nSources: ${source}\nOfficial methods: https://github.com/DepthAnything/Depth-Anything-V2 ; https://github.com/DepthAnything/Video-Depth-Anything ; https://github.com/lpiccinelli-eth/UniDepth\nNo new improvement/ablation results are claimed. Future work remains proposed.`;};
  const image=async(s,rel,pos,alt,crop)=>{const absolutePath=rel.startsWith('/')?rel:repo+'/'+rel;return s.images.add({path:absolutePath,contentType:'image/png',alt,fit:'contain',position:pos,...(crop?{crop}:{})});};
  const nativeTable=(s,values,pos,widths)=>{
    const t=s.tables.add({rows:values.length,columns:values[0].length,left:pos.left,top:pos.top,width:pos.width,height:pos.height,columnWidths:widths,values});
    t.borders.assign({style:'solid',fill:C.line,width:.8});
    for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
      const cell=t.getCell(r,c);cell.fill=r===0?C.navy:(r%2===0?'#F3F7F9':'#FFFFFF');
      cell.text.style={fontFamily:FONT,fontSize:r===0?23:23,color:r===0?'#FFFFFF':C.ink,bold:r===0,insets:12};
    }
    return t;
  };
  // 1: Minimal cover, with an existing development example rather than a generated visual.
  let s=presentation.slides.add({width:1280,height:720});s.background.fill=C.paper;
  plain(s,'course','AIAA3201 PROJECT 3',64,65,650,34,23,C.teal,true);
  plain(s,'deck-title','Depth Estimation',64,165,730,84,58,C.navy,true);
  plain(s,'deck-subtitle','Metric accuracy and\ntemporal consistency',64,260,730,135,43,C.navy);
  plain(s,'checkpoint','Midterm checkpoint',64,440,660,40,28,C.ink);
  plain(s,'author-1','KamSeng LEI  50024680',64,505,700,38,27,C.navy,true);
  plain(s,'author-2','Zixiang Zeng  50026535',64,550,700,38,27,C.navy,true);
  plain(s,'current-scope','Baselines and development diagnosis complete',64,618,700,40,23,C.muted);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_666_nyu_1178.png',{left:835,top:190,width:380,height:286.4},'RGB development example NYU1178',{left:9/1920,top:131/540,right:1505/1920,bottom:103/540});
  plain(s,'cover-image-caption','NYU1178 development example',835,510,380,40,18,C.muted);
  plain(s,'page-number','1 / 10',1150,686,66,20,15,C.muted);notes(s,0,'results/part3-diagnostics/dev795_20261115/case_pos_666_nyu_1178.png','State the two evaluation goals. Names/IDs supplied by the user in displayed order; no A/B ownership inferred.');
  // 2: A native table communicates parallel experimental branches.
  s=add('Current Approach',2);
  nativeTable(s,[['Task','Method','Data','Output'],['Stereo','StereoSGBM','Middlebury\n15 scenes','Disparity +\ncalibrated depth'],['Metric depth','UniDepthV2 ViT-S','NYU\n795 dev / 654 test','Depth in meters'],['Video consistency','DAV2-S / VDA-S','Same 70 RGB frames','Relative depth']],{left:64,top:142,width:1152,height:268},[200,310,305,337]);
  const thumbs=[
    ['reports/midterm_video/assets/stereo_shelves.png',{left:6/1260,top:136/772,right:846/1260,bottom:353/772},64,'Stereo input'],
    ['reports/midterm_video/assets/stereo_shelves.png',{left:846/1260,top:136/772,right:6/1260,bottom:353/772},250,'Disparity'],
    ['results/part3-diagnostics/dev795_20261115/case_pos_272_nyu_0452.png',{left:9/1920,top:131/540,right:1505/1920,bottom:103/540},454,'NYU RGB'],
    ['results/part3-diagnostics/dev795_20261115/case_pos_272_nyu_0452.png',{left:1018/1920,top:131/540,right:496/1920,bottom:103/540},640,'Metric depth'],
    ['results/video-comparison70/comparison_035.png',{left:0,top:40/400,right:2/3,bottom:0},844,'Video RGB'],
    ['results/video-comparison70/comparison_035.png',{left:2/3,top:40/400,right:0,bottom:0},1030,'Relative depth']
  ];
  for(let i=0;i<thumbs.length;i++){
    const [path,crop,x,label]=thumbs[i];plain(s,'thumb-label-'+i,label,x,439,178,26,18,C.muted);
    const h=i<2?178*283/408:(i>=4?178*360/640:178*306/406);
    await image(s,path,{left:x,top:473+(133.5-h)/2,width:178,height:h},label,crop);
  }
  plain(s,'implementation-detail','Official pretrained weights. Our work: input checks, evaluation and diagnosis.',64,641,1152,38,25,C.teal,true);
  notes(s,1,'docs/parts/part1a-stereo/README.md; docs/parts/part2a-nyu/README.md; docs/parts/video-comparison.md','The branches are parallel. NYU diagnosis follows only the metric-depth branch. Official pretrained weights, no new network training.');
  // 3: Native crops expose the exact RGB/GT/prediction/mask pixels in the preserved comparison.
  s=add('Stereo Baseline',3);
  const stereo='reports/midterm_video/assets/stereo_adirondack.png';
  const cols=[{x:6,label:'RGB input'},{x:426,label:'GT disparity (px)'},{x:846,label:'SGBM disparity (px)'}];
  for(let i=0;i<cols.length;i++){
    plain(s,'stereo-label-'+i,cols[i].label,64+i*390,147,375,34,24,C.ink,true);
    await image(s,stereo,{left:64+i*390,top:190,width:372,height:265},cols[i].label+' Adirondack',{left:cols[i].x/1260,top:136/786,right:(1260-cols[i].x-408)/1260,bottom:(786-426)/786});
  }
  plain(s,'stereo-caption','Adirondack example. GT and prediction use the same disparity color range.',64,470,1152,30,20,C.muted);
  await image(s,stereo,{left:64,top:520,width:180,height:144},'Invalid predictions: white pixels',{left:51/1260,top:490/786,right:(1260-414)/1260,bottom:6/786});
  plain(s,'invalid-label','Invalid = white',64,669,185,22,17,C.muted);
  plain(s,'all-scenes-label','Across all 15 scenes',278,520,850,32,25,C.teal,true);
  plain(s,'stereo-mae','1.97 px',278,563,390,57,43,C.navy,true);
  plain(s,'stereo-coverage','75.98%',740,563,420,57,43,C.navy,true);
  plain(s,'stereo-mae-caption','Scene-equal MAE',278,629,410,32,22,C.ink);
  plain(s,'stereo-cov-caption','Valid GT coverage',740,629,440,32,22,C.ink);
  notes(s,2,'results/part1a-stereo/summary.json; reports/midterm_video/assets/provenance.json','MAE uses valid prediction/GT intersection. Coverage uses all valid GT. The example scene differs from the global15-scene average. Depth conversion uses supplied calibration including offsets.');
  // Additional stereo gallery: all six original panels, including calibrated depth.
  s=add('Stereo Geometry and Failure Regions',4);
  await image(s,'reports/midterm_video/assets/stereo_motorcyclee.png',{left:64,top:145,width:855,height:522.5},'MotorcycleE preserved six-panel baseline figure');
  plain(s,'gallery-scene','MotorcycleE',954,160,262,38,27,C.teal,true);
  plain(s,'gallery-metric','1.289 px MAE\n77.2% coverage',954,218,262,92,29,C.navy,true);
  plain(s,'gallery-description','Calibration converts\ndisparity to meters.\n\nInvalid regions and\nerror remain visible.',954,347,262,232,25,C.ink);
  plain(s,'gallery-scope','One existing scene example. Color ranges belong to each labelled panel.',64,681,1080,24,17,C.muted);
  notes(s,3,'reports/midterm_video/assets/provenance.json; results/part1a-stereo/scenes/MotorcycleE/metrics.json','All six panels are from the unchanged baseline. Per-scene score differs from15-scene aggregate. This case is chosen for presentation, not a random sample.');
  // 4: Editable results table and the preselected nearest-median development case.
  s=add('Monocular Metric Depth',5);
  nativeTable(s,[['Split','Images','AbsRel','RMSE (m)','Delta1'],['Development','795','0.118','0.430','88.42%'],['Frozen test baseline','654','0.115','0.399','89.23%']],{left:64,top:145,width:1152,height:165},[355,140,210,220,227]);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_784_nyu_1426.png',{left:64,top:333,width:1152,height:324},'RGB filledGT prediction and AbsRel for development NYU1426');
  plain(s,'nyu-caption','Dev NYU1426, nearest median AbsRel. Fixed crop, meters, image-equal metrics, no GT scale alignment.',64,668,1100,28,17,C.muted);
  notes(s,4,'results/part2a-nyu/dev795/summary.json; results/part2a-nyu/test654/summary.json; results/part3-diagnostics/dev795_20261115/cases.json','Read only the main test AbsRel aloud. Tables are the frozen baseline; method selection and diagnosis use dev only. Case error display saturates at0.5 but reported metrics do not.');
  // Additional NYU gallery uses cases already selected by the frozen diagnosis rules.
  s=add('Development Examples',6);
  plain(s,'best-case-title','NYU1178: lowest development AbsRel, 0.017',64,130,1152,34,25,C.teal,true);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_666_nyu_1178.png',{left:64,top:174,width:1081.08,height:225},'Best development case1178 RGB GT prediction and error',{left:0,top:.16,right:0,bottom:.10});
  plain(s,'hard-case-title','NYU0452: second highest development AbsRel, 0.585',64,409,1152,34,25,C.teal,true);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_272_nyu_0452.png',{left:64,top:448,width:1081.08,height:225},'Second highest development AbsRel case0452 RGB GT prediction and error',{left:0,top:.16,right:0,bottom:.10});
  plain(s,'gallery-caption','Fixed case-selection rules. GT/prediction 0–10m. Error display caps at0.5. These are selected cases.',64,682,1090,24,16,C.muted);
  notes(s,5,'results/part3-diagnostics/dev795_20261115/cases.json; analysis_notes.json','No new selection experiment: both cases already belong to the6 preselected dev examples. The wide difference illustrates heterogeneity, not an estimate of average performance.');
  // 5: A poster that will become a native embedded movie in the exported PPTX.
  s=add('Video Depth Comparison',7);
  for(const [x,label] of [[64,'RGB'],[448,'DAV2-S'],[832,'VDA-S']]) plain(s,'video-panel-'+label,label,x,145,350,36,26,C.ink,true);
  await image(s,buildDir+'/media/video_poster.png',{left:64,top:194,width:1152,height:259.2},'EMBED_VIDEO_POSTER depth comparison normal then quarter speed');
  plain(s,'movie-cue','Automatic playback: normal speed, then 0.25x replay',64,475,1152,36,24,C.teal,true);
  plain(s,'human-observation','Human review: VDA changes more smoothly in this clip',64,532,1152,43,30,C.navy,true);
  plain(s,'video-limits','More DAV2 flicker near overlap. Distant tree detail remains limited.\n70 real source frames. Relative depth with fixed mapping per method. Qualitative comparison.',64,594,1152,65,21,C.muted);
  notes(s,6,'results/video-comparison70/summary.json; results/video-comparison70/human_review_20261115.json; presentation media provenance','The embedded movie starts automatically on entering this slide in PowerPoint Slide Show. It contains a normal pass and an explicitly labelled0.25x replay of the same70 source frames. No new predictions or interpolation. One user subjective observation, no video GT or optical-flow quality metric. Do not claim an overall model ranking.');
  // 6: Native editable charts built from the complete literal values in regions.csv.
  s=add('Development Set Diagnosis',8);
  const chart=(categories,values,title,x,w,color)=>s.charts.add('bar',{position:{left:x,top:154,width:w,height:378},title,titleTextStyle:{typeface:FONT,fontSize:26,fill:C.navy,bold:true},categories,series:[{name:'Conditional AbsRel',values,valuesFormatCode:'0.000',fill:color}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{textStyle:{typeface:FONT,fontSize:21,fill:C.ink},line:{fill:C.line,width:1},majorGridlines:null},yAxis:{title:{text:'AbsRel',textStyle:{typeface:FONT,fontSize:19,fill:C.muted}},min:0,max:.22,majorUnit:.05,numberFormatCode:'0.00',textStyle:{typeface:FONT,fontSize:18,fill:C.muted},majorGridlines:{fill:C.line,width:1}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.000',textStyle:{typeface:FONT,fontSize:23,fill:C.navy,bold:true}},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},plotAreaLine:{fill:'none',width:0}});
  chart(['0–2 m','2–4 m','4–6 m','6–10 m'],depth.map(r=>Number(Number(r.abs_rel).toFixed(6))),'GT depth interval',64,554,C.teal);
  chart(['GT boundary band','Other valid pixels'],boundary.map(r=>Number(Number(r.abs_rel).toFixed(6))),'GT discontinuity proxy',662,554,C.coral);
  plain(s,'depth-support','Images per band: 771 / 783 / 538 / 272',64,542,560,28,18,C.muted);
  plain(s,'boundary-support','795 images in both region summaries',662,542,554,28,18,C.muted);
  plain(s,'diagnosis-message','The band contains 15% of valid pixels and 20% of existing AbsRel',64,595,1152,45,29,C.navy,true);
  plain(s,'diagnosis-limits','Conditional image means. Distance groups have different support. GT jumps are a proxy, not semantic labels.',64,663,1100,33,17,C.muted);
  notes(s,7,'results/part3-diagnostics/dev795_20261115/regions.csv; analysis_notes.json; assets/diagnostics/dev795_20261115.json','Chart data use the source CSV rounded to6 decimals for an editable Excel snapshot; raw full-precision values remain in regions.csv. 0.10m four-connected GT jumps, mark both endpoints and dilate radius3; fixed before results. Boundary share20.17% is decomposition of current image-equal AbsRel, not all metrics or causal attribution.');
  // 7: Two preserved diagnostic figures, with explicit case selection and units.
  s=add('Cases and Limitations',9);
  plain(s,'case722','NYU0722: boundary AbsRel 0.522, other pixels 0.098',64,132,1152,34,25,C.teal,true);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_416_nyu_0722.png',{left:64,top:176,width:1081.08,height:225},'Bathroom development case0722, largest boundary gap',{left:0,top:.16,right:0,bottom:.10});
  plain(s,'case458','NYU0458: large background disagreement with filled GT',64,410,1152,34,25,C.teal,true);
  await image(s,'results/part3-diagnostics/dev795_20261115/case_pos_278_nyu_0458.png',{left:64,top:448,width:1081.08,height:225},'Bright entrance development case0458, worst imageAbsRel',{left:0,top:.16,right:0,bottom:.10});
  plain(s,'cases-caption','Selected dev cases. GT/prediction 0–10m. Error display caps at0.5. Physical causes remain uncertain.',64,682,1090,24,16,C.muted);
  notes(s,8,'results/part3-diagnostics/dev795_20261115/cases.json; analysis_notes.json','0722 has the maximum paired boundary gap;0458 is the largest whole-image AbsRel. Fixed selection, not random cases. Source-image crops remove whitespace only and retain data/colorbars. Filled-GT/RGB differences and reflective appearance are case observations, not causal semantic statistics.');
  // 8: Editable future-work text with the checkpoint status clearly separated.
  s=add('Next Stage',10);
  plain(s,'completed-head','Completed at midterm',64,160,510,45,32,C.teal,true);
  plain(s,'completed-body','Baseline implementation\nQuantitative evaluation\nShared video comparison\nDevelopment error diagnosis',64,230,510,250,30,C.ink);
  plain(s,'planned-head','Planned after midterm',658,160,558,45,32,C.teal,true);
  plain(s,'planned-body','Candidate: local edge refinement\nControls: baseline and plain smoothing\nCheck regional and global errors',658,230,558,220,28,C.ink);
  plain(s,'future-freeze','Then freeze the method, evaluate it,\nand build a background blur demo',658,477,558,100,27,C.muted);
  plain(s,'final-message','Baselines and diagnosis are complete',64,605,1152,50,38,C.navy,true);
  notes(s,9,'results/part3-diagnostics/README.md; STATUS.md; reports/midterm_video/DATASET_SCOPE_REVIEW.md','Candidate edge-aware refinement remains a hypothesis. No implementation, tuning, ablation, new test evaluation or application results exist. Keep development/test separation. Actual presentation video is not yet recorded or submitted.');
  // Rendering is performed through the bound session model.
  await fs.mkdir(buildDir+'/previews',{recursive:true});
  for(let i=0;i<presentation.slides.items.length;i++){
    const slide=presentation.slides.items[i];const blob=await presentation.export({slide,format:'png',scale:1});
    await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await blob.arrayBuffer()));
    const layout=await slide.export({format:'layout'});await fs.writeFile(buildDir+`/previews/slide-${String(i+1).padStart(2,'0')}.layout.json`,await layout.text());
  }
  const proto=presentation.toProto();await fs.writeFile(buildDir+'/presentation.proto.json',JSON.stringify(proto));
  return {slideCount:presentation.slides.items.length,draftFile:'candidate_base.pptx',fontFamily:FONT};
}
