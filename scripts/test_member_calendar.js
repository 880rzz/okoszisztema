#!/usr/bin/env node
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'member-calendar.js'), 'utf8');
const read = file => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const origin = 'https://okoszisztema.kozpontiszovetseg.at/';
const diaspora = 'https://www.diaszporaterkep.hu/data/global-events.json';
const source = 'https://example.org/program';
const map = read('member-event-map.json');
const org = map.memberToDorappId.salzung;
const event = {
  id:'local', country:'at', name:'Helyi forrásból ellenőrizve',
  organizerId:org, startDate:'2026-12-10T18:00+01:00',
  sourceUrl:source, verificationStatus:'verified',
};
const remote = [
  {...event, id:'mirrored', name:'Tükörpéldány', startDate:'2026-12-10T17:00:00Z'},
  {...event, id:'unique', name:'Csak élő forrásban', startDate:'2026-12-11T18:00:00+01:00'},
  {...event, id:'ongoing-vipach', name:'Teszt folyamatban lévő kiállítás', organizerId:'vipach', sourceUrl:'https://example.org/exhibition', startDate:'2026-12-05', endDate:'2026-12-07'},
];
const stamp = '2026-12-06T10:00:00Z';
class TestDate extends Date {
  constructor(...args){ super(...(args.length?args:[stamp])); }
  static now(){ return Date.parse(stamp); }
}
const state = {outage:false,maxAge:'fresh',hasLocal:true,liveStale:false};
const list = {innerHTML:''};
const health = {textContent:''};
const empty = {};
const leads = {replaceChildren(){}, hidden:true};
const scope = {value:'federation',tagName:'SELECT',addEventListener(){}};
const widget = {dataset:{},querySelector(key){ return {'.calendar-events':list,'.calendar-health':health,'.calendar-empty':empty,'.calendar-program-leads':leads,'[data-calendar-scope]':scope}[key]||null; },querySelectorAll(){return [scope];}};
let refresh;
const calls=[];
const response = body=>({ok:true,json:async()=>body});
vm.runInNewContext(script,{
  document:{querySelectorAll(){return [widget];},hidden:false},
  URL,Intl,Date:TestDate,AbortController,setTimeout,clearTimeout,
  setInterval(fn){refresh=fn;},
  async fetch(url,options){
    calls.push({url,options});
    if (url==='member-event-map.json') return response(map);
    if (url==='data/member-event-sources.json') return response(read(url));
    if (url==='data/member-programs.json') return response({schemaVersion:1,sourceRepository:'880rzz/okoszisztema',programCandidates:[],verifiedEvents:state.hasLocal?[event]:[]});
    if (url==='data/austria-events-snapshot.json') return response({schemaVersion:1,sourceRepository:'880rzz/DORAPP',country:'at',count:remote.length,generatedAt:state.maxAge==='fresh'?stamp:'2026-11-17T05:16:32Z',events:remote});
    if (state.outage) throw Error('Unavailable');
    return response({schemaVersion:1,count:remote.length,generatedAt:state.liveStale?'2026-11-17T05:16:32Z':stamp,events:remote});
  }
});
(async()=>{
  await new Promise(resolve=>setImmediate(resolve));
  assert.match(list.innerHTML,/Helyi forrásból ellenőrizve/);
  assert.match(list.innerHTML,/SalzUng/i);
  assert.match(list.innerHTML,/Csak élő forrásban/);
  assert.doesNotMatch(list.innerHTML,/Tükörpéldány/);
  assert.match(health.textContent,/Friss DORAPP-forrás/);
  assert.match(list.innerHTML,/Folyamatban/);
  assert.match(list.innerHTML,/Teszt folyamatban lévő kiállítás/);
  scope.value='members';await refresh();assert.doesNotMatch(list.innerHTML,/Teszt folyamatban lévő kiállítás/);
  scope.value='federation';state.liveStale=true;await refresh();
  assert.match(health.textContent,/Mentett naptáradat/);state.liveStale=false;
  assert.equal(calls.find(x=>x.url===diaspora).options.credentials,'omit');
  assert.equal(calls.find(x=>x.url===diaspora).options.referrerPolicy,'no-referrer');

  state.outage=true;
  await refresh();
  assert.match(health.textContent,/Mentett naptáradat/);
  assert.match(list.innerHTML,/Csak élő forrásban/);

  state.maxAge='expired';
  await refresh();
  assert.doesNotMatch(list.innerHTML,/Csak élő forrásban|Tükörpéldány/);
  assert.match(list.innerHTML,/Helyi forrásból ellenőrizve/);
  assert.match(health.textContent,/korlátozott adatai láthatók/);

  state.hasLocal=false;
  await refresh();
  assert.equal(list.innerHTML,'');
  assert.equal(empty.hidden,false);
  assert.match(health.textContent,/nem érhetők el/);
  assert.doesNotMatch(health.textContent,/Friss DORAPP-forrás/);

  const get=file=>read(file);
  const local=origin+'data/member-programs.json';
  assert.equal(get('ai-entry.json').event_primary_source,local);
  assert.equal(get('machine-manifest.json').eventPrimarySource,local);
  assert.equal(get('authority-router.json').sourceRouting.currentEvents.memberProgramRegistry,local);
  const home=fs.readFileSync(path.join(root,'index.html'),'utf8');
  assert.match(home,/href="https:\/\/programvalaszto\.magyariskola\.at\/" rel="noreferrer"><strong>Magyar gyerek- és családi programok Bécsben<\/strong>/);
  assert.match(home,/href="https:\/\/www\.diaszporaterkep\.hu\/" rel="noreferrer"><strong>Magyar közösségek világszerte<\/strong>/);
  console.log('PASS: calendar local precedence, timestamps, fresh fallback, expired fallback, total outage, third-party fetch privacy and routing parity.');
})().catch(err=>{console.error(err);process.exitCode=1;});
