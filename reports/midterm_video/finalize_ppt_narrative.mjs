// Validate a new candidate and publish a separate PPTX. Pass bundled runtime paths.
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {parseArgs} from 'node:util';
const {values:v}=parseArgs({options:Object.fromEntries(['workspace','candidate','output','skill-dir','python','receipt','runtime-node-modules'].map(k=>[k,{type:'string'}]))});
for(const k of ['workspace','candidate','output','skill-dir','python','receipt','runtime-node-modules'])if(!v[k])throw new Error('Missing --'+k);
process.env.RUNTIME_NODE_MODULES=path.resolve(v['runtime-node-modules']);
const skill=path.resolve(v['skill-dir']);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const r=await finalizePresentation({
  workspaceDir:path.resolve(v.workspace),candidatePath:path.resolve(v.candidate),finalPath:path.resolve(v.output),
  pythonExecutable:path.resolve(v.python),
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','2','--require-native-table-slide','4','--require-native-table-slide','9','--require-native-table-slide','10'],
  explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[2,4,9,10],requiredNativeChartOwnerSlides:[6],
  materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,
  receiptPath:path.resolve(v.receipt)
});
console.log(JSON.stringify({finalPath:r.finalPath}));
