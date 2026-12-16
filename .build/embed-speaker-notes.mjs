import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const runtime='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {PresentationFile,FileBlob}=await import(pathToFileURL(runtime+'/@oai/artifact-tool/dist/artifact_tool.mjs'));
const root=path.resolve('.'),tmp=path.join(root,'.build');
const p=await PresentationFile.importPptx(await FileBlob.load(path.join(tmp,'source-for-notes.pptx')));
const content=JSON.parse(await fs.readFile(path.join(tmp,'prep-speaker-content.json'),'utf8'));
const heading=t=>({spaceBefore:600,spaceAfter:200,runs:[{run:t,style:{bold:true,fontSize:'12pt',typeface:'Arial'}}]});
const para=t=>({spaceAfter:400,runs:[{run:t,style:{fontSize:'11pt',typeface:'Arial'}}]});
for(const v of content){
 const slide=p.slides.getItem(v.slide-1);
 const sources=await p.inspect({select:`$.slides[${v.slide-1}].notes`,include:['text']});
 const old=sources.records[0]?.text||'';
 const originalSources=old.includes('Sources')?old.split('Sources').slice(1).join('Sources').trim():old;
 slide.speakerNotes.text=[
  heading(`Slide ${v.slide}: ${v.title}`),para(`Aim for about ${v.seconds} seconds, including the transition. Memory cue: ${v.memory}.`),
  heading('What to highlight'),para(v.visual),
  heading('Talk track'),...v.script.map(para),
  heading('Transition'),para(v.transition),
  heading('Keep in mind'),para(v.boundary),
  {runs:[]},{runs:[]},heading('Sources'),para(originalSources),
 ];
}
await (await PresentationFile.exportPptx(p)).save(path.join(tmp,'authored-speaker-notes.pptx'));
console.log('Authored native speaker notes for',content.length,'slides');
