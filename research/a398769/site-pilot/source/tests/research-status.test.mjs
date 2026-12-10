import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {researchStatus} from '../dashboard/research-status.js';
import {freshness, progress} from '../dashboard/core.js';
import {makeSite} from '../worker/handler.js';

const fixture = name => JSON.parse(readFileSync(new URL('../dashboard/data/' + name, import.meta.url)));
const base = fixture('mac-snapshot.json'), assessment = fixture('research.json');
const revision = 'a'.repeat(40);
const url = 'https://github.com/lukeroyle-beep/Mathematics/blob/' + revision + '/research/a398769/reviews/demo/proof.md';
const reviewed = {findingId:'fixture-reviewed',sourceCommit:revision,completedAt:'2026-01-01T08:05:00Z',proofLinks:[url],supplement:null};
const publication = {version:4,publishedAt:'2026-01-01T08:10:00Z'};
function sample() {
  const s = structuredClone(base);
  s.producedAt='2026-01-01T08:15:00Z'; s.importedAt='2026-01-01T08:16:00Z';
  s.autonomy={state:'scheduled',observedAt:s.producedAt,cadenceSeconds:s.publicationCadenceSeconds,
    lastStartedAt:null,lastCompletedAt:null,nextReviewAt:null,findings:[
      {id:reviewed.findingId,title:'Reviewed fixture',summary:'Finite check',sourceRevision:revision,
        status:'reviewed',evidence:[{label:'Proof',url}]}]};
  s.latestCompletedRun={completedAt:'2026-01-01T08:06:00Z',reviewStatus:'verified'};
  s.verifiedReview=structuredClone(reviewed);s.verifiedPublication=structuredClone(publication);
  return s;
}
test('freshness uses the dashboard observation clock through the inclusive 45-minute boundary', () => {
  const s=sample(), origin=Date.parse(s.producedAt);
  for (const seconds of [0, 2700, 2701, 86400]) {
    const now=origin+seconds*1000, out=researchStatus(s,assessment,now);
    assert.equal(out.freshness,freshness(s,now).kind);
    assert.equal(out.snapshotAgeSeconds,seconds);
    assert.deepEqual(out.lastVerifiedReview,reviewed);
    assert.deepEqual(out.latestVerifiedSitePublication,publication);
    assert.equal(out.verifiedMilestoneCount,progress(assessment).count);
  }
});
test('missing or malformed evidence has field-scoped unknowns', () => {
  const s=sample(), now=Date.parse(s.importedAt);
  for (const bad of [null, {}, {...s,counts:{}}, {...s,cadenceSeconds:1}]) {
    const out=researchStatus(bad,null,now);
    assert.deepEqual(out,{observedAt:null,snapshotAgeSeconds:null,freshness:'unknown',latestCompletedRun:null,lastVerifiedReview:null,
      verifiedMilestoneCount:null,latestVerifiedSitePublication:null});
  }
  for (const bad of [{}, {...reviewed,proofLinks:['file:///bad']}, {...reviewed,completedAt:'tomorrow'},
      {...reviewed,sourceCommit:'b'.repeat(40)}]) {
    assert.equal(researchStatus({...s,verifiedReview:bad},assessment,now).lastVerifiedReview,null);
  }
  assert.equal(researchStatus({...s,verifiedPublication:{version:1,publishedAt:'2099-01-01T00:00:00Z'}},assessment,now).latestVerifiedSitePublication,null);
  assert.equal(researchStatus(s,{milestones:[]},now).verifiedMilestoneCount,null);
});
test('active or scheduled work and a newer commit cannot advance a receipt', () => {
  const s=sample(), now=Date.parse(s.importedAt), before=researchStatus(s,assessment,now);
  s.autonomy.state='running'; s.autonomy.lastStartedAt=s.producedAt; s.autonomy.nextReviewAt='2026-01-01T20:00:00Z';
  s.autonomy.findings.push({...s.autonomy.findings[0],id:'new',sourceRevision:'c'.repeat(40),status:'under_review'});
  s.canonicalRevision='d'.repeat(40);
  assert.deepEqual(researchStatus(s,assessment,now),before);
  delete s.verifiedReview;
  for (const state of ['scheduled','running']) {
    s.autonomy.state=state; assert.equal(researchStatus(s,assessment,now).lastVerifiedReview,null);
  }
});
const address='owner@example.invalid';
const owner={'oai-authenticated-user-email':address,'oai-authenticated-user-id':'site-scoped-owner'};
function handler() {
  const s=sample(), before=JSON.stringify(s);
  const assets={'/data/mac-snapshot.json':['application/json',before],
    '/data/research.json':['application/json',JSON.stringify(assessment)],'/index.html':['text/html','dashboard']};
  return {s,before,site:makeSite(assets,createHash('sha256').update(address).digest('hex'),researchStatus)};
}
const request=(site,path,headers={},rpc) => site.fetch(new Request('https://example.invalid'+path,
  rpc ? {method:'POST',headers,body:JSON.stringify(rpc)} : {headers}));
const message=(method,params={})=>({jsonrpc:'2.0',id:1,method,params});
test('missing identity, service-only caller and different user cannot read any route or list/call', async () => {
  const {site}=handler();
  for (const identity of [{},{'oai-authenticated-user-id':'someone'},
      {'oai-authenticated-user-email':address},{Authorization:'Bearer fixture'},
      {'oai-authenticated-user-id':'other','oai-authenticated-user-email':'other@example.invalid'}]) {
    for (const [path,rpc] of [['/mcp',message('server/discover')],['/mcp',message('tools/list')],
        ['/mcp',message('tools/call',{name:'get_research_status',arguments:{}})],['/data/mac-snapshot.json'],
        ['/data/research.json'],['/'],['/reviews/2026-01-01/proof.txt'],['/server/index.js']]) {
      const res=await request(site,path,identity,rpc);
      assert.equal(res.status,403);assert.equal(await res.text(),'Forbidden');
      assert.match(res.headers.get('cache-control'),/no-store/);
    }
  }
});
test('owner can list and call exactly one read-only tool; arguments cannot select files or operations',async()=>{
  const {site,before}=handler();
  const run=async(method,params)=>(await (await request(site,'/mcp',owner,message(method,params))).json());
  assert.deepEqual((await run('server/discover')).result.supportedVersions,['2026-07-28']);
  const list=(await run('tools/list')).result.tools;
  assert.deepEqual(list.map(t=>t.name),['get_research_status']);
  assert.deepEqual(list[0].inputSchema,{type:'object',properties:{},additionalProperties:false});
  for(const args of [null, [], {path:'anything'}, {operation:'refresh'}])
    assert.equal((await run('tools/call',{name:list[0].name,arguments:args})).result.isError,true);
  assert.ok((await run('tools/call',{name:'refresh'})).error);
  for(let i=0;i<2;i++) {
    const status=JSON.parse((await run('tools/call',{name:list[0].name,arguments:{}})).result.content[0].text);
    assert.equal(status.lastVerifiedReview.completedAt,reviewed.completedAt);
    assert.equal(status.observedAt,JSON.parse(before).producedAt);
    assert.deepEqual(status.latestVerifiedSitePublication,publication);
    assert.deepEqual(Object.keys(status).sort(),['freshness','lastVerifiedReview','latestCompletedRun','latestVerifiedSitePublication',
      'observedAt','snapshotAgeSeconds','verifiedMilestoneCount'].sort());
    assert.equal(await (await request(site,'/data/mac-snapshot.json',owner)).text(),before);
  }
  assert.equal((await request(site,'/server/index.js',owner)).status,404);
});

test('extra receipt and snapshot fields never enter the tool response',()=>{
  const s=sample(), now=Date.parse(s.importedAt);
  const expected=researchStatus(s,assessment,now);
  s.rawLog='private-value'; s.verifiedReview.privatePath='private-value';
  s.verifiedPublication.token='private-value'; s.autonomy.findings[0].summary='private-value';
  assert.deepEqual(researchStatus(s,assessment,now),expected);
  assert.ok(!JSON.stringify(expected).includes('private-value'));
});

test('newer unverified completion and older verified evidence have independent dates',()=>{
  const s=sample(), now=Date.parse(s.importedAt);
  s.latestCompletedRun={completedAt:'2026-01-01T08:14:00Z',reviewStatus:'unverified'};
  s.autonomy.findings=[];
  const out=researchStatus(s,assessment,now);
  assert.deepEqual(out.latestCompletedRun,s.latestCompletedRun);
  assert.deepEqual(out.lastVerifiedReview,reviewed);
});
