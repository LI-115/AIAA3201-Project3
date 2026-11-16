// Materialize the exact model authored/validated in Artifact Session to a local PPTX.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
import {parseArgs} from 'node:util';
const {values}=parseArgs({options:{proto:{type:'string'},output:{type:'string'},'runtime-node-modules':{type:'string'}}});
for(const key of ['proto','output','runtime-node-modules'])if(!values[key])throw new Error('Missing --'+key);
try{await fs.stat(values.output);throw new Error('Preserve existing output; use a new path');}catch(e){if(e.code!=='ENOENT')throw e;}
const requireFromRuntime=createRequire(path.join(values['runtime-node-modules'],'__runtime__.cjs'));
const {Presentation,PresentationFile}=await import(pathToFileURL(requireFromRuntime.resolve('@oai/artifact-tool')).href);
const proto=JSON.parse(await fs.readFile(values.proto,'utf8'));
// JSON expands Uint8Array into numeric-key objects; restore exact embedded bytes.
for (const resource of proto.images ?? []) {
  if (resource.data && !Array.isArray(resource.data)) resource.data=Uint8Array.from(Object.values(resource.data));
  else if (Array.isArray(resource.data)) resource.data=Uint8Array.from(resource.data);
}
const model=Presentation.load(proto);
await (await PresentationFile.exportPptx(model)).save(values.output);
console.log('PPTX_MATERIALIZED',model.slides.items.length);
