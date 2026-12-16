import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/@oai/artifact-tool/dist/artifact_tool.mjs'));
const p=await PresentationFile.importPptx(await FileBlob.load(path.join(process.env.USERPROFILE,'Downloads','NYC Taxi Flow .pptx')));
const s=p.slides.getItem(8).duplicate();s.moveTo(p.slides.items.length-1);
console.log('s',s.toSnapshot().aid,s.shapes.items.map(x=>({name:x.name,pos:x.position,text:String(x.text),aid:x.toSnapshot().aid})));
console.log((await p.inspect({select:'$.slides[11].elements[*]',include:['id','kind','text','position']})).ndjson);
