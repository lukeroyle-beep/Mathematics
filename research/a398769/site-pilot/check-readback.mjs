import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';

const [entry, site] = process.argv.slice(2);
const worker = (await import(pathToFileURL(entry))).default;
const {researchStatus} = await import(pathToFileURL(join(site,'dashboard/research-status.js')));
const owner = {'oai-authenticated-user-id':'staged-owner', 'oai-authenticated-user-email':readFileSync(0,'utf8').trim()};
const other = {'oai-authenticated-user-id':'staged-other','oai-authenticated-user-email':'unrelated-user@example.invalid'};
const call = (path, headers, method, params={}) => worker.fetch(new Request('https://fixture.invalid'+path, method ?
  {method:'POST',headers,body:JSON.stringify({jsonrpc:'2.0',id:1,method,params})} : {headers}));
const tool = {name:'get_research_status',arguments:{}};
for (const headers of [{}, other, {Authorization:'Bearer fixture'}]) {
  for (const [p,method,params] of [['/mcp','server/discover'],['/mcp','tools/list'],['/mcp','tools/call',tool],
      ['/'],['/data/mac-snapshot.json'],['/data/research.json'],['/server/index.js']]) {
    const response=await call(p,headers,method,params);
    assert.equal(response.status,403);
    assert.equal(await response.text(),'Forbidden');
  }
}
const rpc=async(method,params)=>(await (await call('/mcp',owner,method,params)).json()).result;
assert.deepEqual((await rpc('server/discover')).supportedVersions,['2026-07-28']);
assert.deepEqual((await rpc('tools/list')).tools.map(t=>t.name),[tool.name]);
const read=async path=>{
  const response=await call(path,owner);assert.equal(response.status,200);return response.text();
};
const paths = [];
function inventory(folder='') {
  for (const child of readdirSync(join(site,'dashboard',folder),{withFileTypes:true})) {
    const name=join(folder,child.name);
    if (child.isDirectory()) inventory(name); else paths.push(name);
  }
}
inventory();
for (const name of paths) assert.equal(await read('/'+name),readFileSync(join(site,'dashboard',name),'utf8'));
assert.equal(await read('/'),await read('/index.html'));
const original=await read('/data/mac-snapshot.json'), snapshot=JSON.parse(original);
const research=JSON.parse(await read('/data/research.json'));
const observed=Date.now();
for (const now of [observed,observed+48*3600_000]) {
  const clock=Date.now; Date.now=()=>now;
  try {
    const output=JSON.parse((await rpc('tools/call',tool)).content[0].text);
    assert.deepEqual(output,researchStatus(snapshot,research,now));
    assert.equal(await read('/data/mac-snapshot.json'),original);
    if (now===observed) console.log(JSON.stringify({assetCount:paths.length,ownerReadback:output}));
  } finally { Date.now=clock; }
}
assert.equal((await call('/server/index.js',owner)).status,404);
console.log('Packaged owner and denial checks passed.');
