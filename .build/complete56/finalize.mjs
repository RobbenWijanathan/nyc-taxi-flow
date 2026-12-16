import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const workspaceDir=path.resolve('.'),tmp=path.join(workspaceDir,'.build/complete56');
process.env.RUNTIME_NODE_MODULES='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const SKILL=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations');
const {finalizePresentation}=await import(pathToFileURL(SKILL+'/container_tools/artifact_tool_utils.mjs'));
const fontPolicy=JSON.parse(await fs.readFile(path.join(workspaceDir,'.build/font-policy.json'),'utf8'));
const chartSources=JSON.parse(await fs.readFile(path.join(tmp,'chart-sources.json'),'utf8'));
await fs.mkdir(path.join(tmp,'validated'),{recursive:true});
const result=await finalizePresentation({
 workspaceDir,candidatePath:path.join(tmp,'candidate.pptx'),finalPath:path.join(tmp,'validated/sections.pptx'),
 pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
 integrityValidatorPath:SKILL+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:SKILL+'/container_tools/inspect_presentation_layout_geometry.py',
 requestedSlideCount:10,
 layoutArgs:['--expected-slide-size-emu','18288000,10287000','--validate-bullet-geometry','--cover-role','none','--require-native-table-slide','6'],
 coverOmissionRequestQuote:'Create slides only for Sections 05 and 06.',
 requiredNativeChartOwnerSlides:[2,4,5,6,8,9,10],
 requiredNativeTableOwnerSlides:[6],
 nativeChartContracts:['4:1:percent-distribution','9:1:percent-distribution'],
 materializeLiteralChartWorkbooks:true,chartSources,fontPolicy,
 verifyArtifactToolImport:true,
 receiptPath:path.join(tmp,'validation.json')
});
console.log(JSON.stringify({finalPath:result.finalPath,packageStatus:result.packageIntegrity?.status,findings:result.presentationLayout?.findingCount}));
