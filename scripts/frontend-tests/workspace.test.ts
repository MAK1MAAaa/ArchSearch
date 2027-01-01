import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { setImmediate } from 'node:timers/promises';
import { createContext, runInContext } from 'node:vm';
import ts from 'typescript';

class Element extends EventTarget {
  hidden = false; open = false; tabIndex = 0; isConnected = true; blocked = false; dataset: Record<string,string> = {};
  textContent = ''; title = ''; value = ''; selectedOptions: Element[] = []; summary: Element|null = null;
  attributes = new Map<string,string>(); values = new Map<string,string>(); captures = new Set<number>(); classes = new Set<string>();
  scrolls: {block?:string;behavior?:string}[] = [];
  contained = new Set<Element>();
  style = { setProperty: (key:string,value:string) => this.values.set(key,value) };
  classList = {
    add: (key:string) => this.classes.add(key), remove: (key:string) => this.classes.delete(key),
    contains: (key:string) => this.classes.has(key),
    toggle: (key:string, enabled:boolean) => enabled ? this.classes.add(key) : this.classes.delete(key),
  };
  querySelectorAll(): Element[] { return []; }
  replaceChildren(...children: Element[]) { this.contained = new Set(children); }
  bounds = { left:0,top:180,width:1400,right:1400,bottom:1000,height:820 };
  queuedClose = false; closeEvents: (()=>void)[] = [];
  onFocus = () => undefined;
  setAttribute(key:string,value:string) { this.attributes.set(key,value); }
  getBoundingClientRect() { return this.bounds; }
  querySelector(_selector:string):Element|null { return this.summary; }
  focus() { this.onFocus(); }
  scrollIntoView(options:{block?:string;behavior?:string}) { this.scrolls.push({...options}); }
  closest(_selector:string): Element|null { return this.blocked ? this : null; }
  contains(other: Element|null):boolean { return other === this || other !== null && [...this.contained].some(child=>child.contains(other)); }
  setPointerCapture(id:number) { this.captures.add(id); }
  hasPointerCapture(id:number) { return this.captures.has(id); }
  releasePointerCapture(id:number) { this.captures.delete(id); this.fire('lostpointercapture',{pointerId:id}); }
  autofocusTarget?: Element;
  showModal() { this.open=true; this.autofocusTarget?.focus(); }
  close() { if(this.open) { this.open=false; const dispatch=()=>this.dispatchEvent(new Event('close')); if(this.queuedClose)this.closeEvents.push(dispatch);else dispatch(); } }
  flushCloseEvents() { for(const dispatch of this.closeEvents.splice(0))dispatch(); }
  fire(type:string,properties:Record<string,unknown>={}) { const event=new Event(type,{cancelable:true}); for(const[key,value]of Object.entries(properties))Object.defineProperty(event,key,{value}); this.dispatchEvent(event); return event; }
  pressEscape() { const event=this.fire('cancel'); if(!event.defaultPrevented)this.close(); }
}
interface Helper {
  activateResults(options?:{focus?:boolean}):void;
  openDetail(opener?:Element|null):void;
  closeDetail(options?:{restoreFocus?:boolean}):void;
  layoutWidth(value:unknown,available:number):number;
  setSidebarCollapsed(collapsed:boolean,options?:{focus?:boolean}):void;
  isSidebarCollapsed():boolean;
  setSearchResultCount(count:number):void;
  revealMaps():void;
  measure():void;
}
const compiled=ts.transpileModule(readFileSync('src/archsearch/frontend/workspace.ts','utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.None}}).outputText;
function setup(options:{saved?:string;small?:boolean;storageFails?:boolean;hidden?:boolean}={}) {
  const ids=['workspace','workspace-divider','workspace-sidebar','workspace-toggle-sidebar','workspace-toggle-sidebar-label','workspace-results-view','detail-dialog','detail-panel','close-detail','workspace-examples','llm-settings','map-tools','close-map-tools'];
  const nodes=new Map(ids.map(id=>[id,new Element()]));
  nodes.get('detail-dialog')!.autofocusTarget=nodes.get('detail-panel')!;
  nodes.get('workspace')!.hidden=options.hidden??false;
  nodes.get('workspace-sidebar')!.contained.add(nodes.get('workspace-results-view')!);
  nodes.get('map-tools')!.contained.add(nodes.get('close-map-tools')!);
  const document=new EventTarget() as EventTarget&{activeElement:Element|null;getElementById(id:string):Element|undefined;querySelector(selector:string):Element};
  const search=new Element();search.bounds={left:0,top:0,width:1400,right:1400,bottom:111,height:111};
  document.activeElement=null; document.getElementById=id=>nodes.get(id); document.querySelector=()=>search;
  for(const id of ['workspace-examples','map-tools']) {
    const menu=nodes.get(id)!,summary=new Element();summary.bounds={left:0,top:200,width:200,right:200,bottom:244,height:44};summary.onFocus=()=>{document.activeElement=summary;};menu.summary=summary;menu.contained.add(summary);
  }
  for(const node of nodes.values())node.onFocus=()=>{document.activeElement=node;};
  const window=new EventTarget() as EventTarget&{innerHeight:number;scrollY:number;matchMedia(query:string):{matches:boolean}};
  window.innerHeight=1000; window.scrollY=0; window.matchMedia=()=>({matches:options.small??false});
  const writes:{key:string;value:string}[]=[]; let changes=0,closed=0;
  window.addEventListener('archsearch:workspacechange',()=>changes++);window.addEventListener('archsearch:detailclose',()=>closed++);
  const context=createContext({window,document,HTMLElement:Element,Event,localStorage:{getItem:()=>{if(options.storageFails)throw new Error('blocked');return options.saved??null;},setItem:(key:string,value:string)=>{if(options.storageFails)throw new Error('blocked');writes.push({key,value});}}});
  const helper=runInContext(compiled+'\nArchSearchWorkspace;',context) as Helper;
  return{helper,document,window,search,writes,nodes,node:(id:string)=>nodes.get(id)!,changes:()=>changes,closed:()=>closed};
}

test('research rounds link only available evidence and keep older traces readable', () => {
  class Item extends Element {
    tag: string;
    constructor(tag: string, text = '') { super(); this.tag = tag; this.textContent = text; }
    append(...children: (Item | string)[]) {
      for (const child of children) this.contained.add(typeof child === 'string' ? new Item('text', child) : child);
    }
    nodes(): Item[] {
      return [this, ...Array.from(this.contained, child => (child as Item).nodes()).flat()];
    }
  }
  const pane = new Item('section');
  const document = { createElement: (tag: string) => new Item(tag), createTextNode: (text: string) => new Item('text', text) };
  // Run the renderer with its real DOM helpers, without booting the map and search controllers.
  const src = ts.createSourceFile('app.ts', readFileSync('src/archsearch/frontend/app.ts', 'utf8'), ts.ScriptTarget.ES2022);
  const declarations: string[] = [];
  function collect(node: ts.Node): void {
    if (ts.isFunctionDeclaration(node) && node.name && ['element', 'safeLink', 'renderExperiment'].includes(node.name.text)) {
      declarations.push(node.getText(src));
    } else ts.forEachChild(node, collect);
  }
  collect(src);
  const code = ts.transpileModule(declarations.join('\n'), { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
  const render = runInContext(code + '\nrenderExperiment;', createContext({ document, URL, ui: { researchResult: pane } })) as (trace: object) => void;
  const text = () => pane.nodes().map(node => node.textContent).join('');
  const base = { method: 'agentic', attempts: 3, model: 'local', local: true, route_reason: 'comparison' };
  const first = { queries: ['<script>'], elapsed_ms: 7, verification_ms: 4, gaps: ['<missing>'] };
  render({ ...base, answer: '有原文〔E1〕，缺失〔E9〕', stop_reason: 'sufficient',
    evidence: [{ id: 'E1', title: '资料', excerpt: '<img>', source_id: 'sample', uri: 'javascript:alert(1)' }],
    rounds: [
      { ...first, verified_ids: [], decision: 'follow_up' },
      { ...first, queries: ['补查城墙'], gaps: [], verified_ids: ['E1'], decision: 'sufficient' },
    ],
  });
  assert.match(text(), /比较问题.*第 1 轮 · 继续补查.*<script>.*累计核验通过 · 暂无.*待核实 · <missing>/u);
  assert.match(text(), /第 2 轮 · 模型判断证据充分.*补查城墙.*累计核验通过 · 〔E1〕/u);
  assert.ok(!pane.nodes().some(node => ['a', 'script', 'img'].includes(node.tag)));
  const links = pane.nodes().filter(node => node.attributes.has('aria-label'));
  assert.deepEqual(links.map(node => node.textContent), ['〔E1〕', '〔E1〕']);
  const source = pane.nodes().find(node => node.tag === 'details')!;
  for (const link of links) {
    source.open = false;
    link.fire('click');
    assert.equal(source.open, true);
  }
  render({ ...base, stop_reason: 'no_evidence', rounds: [first] });
  assert.match(text(), /现有证据不足，暂不作答.*第 1 轮.*待核实 · <missing>/u);
  assert.doesNotMatch(text(), /累计核验通过|〔E1〕|undefined/u);
});

test('the workspace opens results without changing search state',()=>{
  const h=setup();assert.equal(h.node('workspace-results-view').hidden,false);assert.equal(h.writes.length,0);
});

test('workspace measurements wait for visibility and can run synchronously before map setup', () => {
  const h = setup({hidden: true, saved: '{"sidebar_width":500}'});
  const grid = h.node('workspace');
  h.window.dispatchEvent(new Event('resize'));
  assert.equal(grid.values.get('--workspace-height'), undefined);
  assert.equal(grid.values.get('--sidebar-width'), undefined);

  grid.hidden = false;
  grid.bounds.top = 164;
  h.helper.measure();
  assert.equal(grid.values.get('--workspace-height'), '822px');
  assert.equal(grid.values.get('--sidebar-width'), '500px');
  assert.equal(h.writes.length, 0);
});

test('search progress, cancellation and retry are reachable outside the collapsible sidebar', () => {
  const html = readFileSync('src/archsearch/static/index.html','utf8');
  const form = html.match(/<form id="search-form"[^>]*>([\s\S]*?)<\/form>/)?.[1];
  assert.ok(form);
  assert.match(form, /<div id="search-progress"[^>]*\bhidden\b/);
  assert.match(form, /<p id="search-progress-label"[^>]*tabindex="-1"/);
  assert.match(form, /<button id="cancel-search"[^>]*type="button"/);
  const sidebar = html.indexOf('id="workspace-sidebar"');
  const error = html.indexOf('id="request-error"');
  const retry = html.indexOf('id="retry-search"');
  assert.ok(error > 0 && error < retry && retry < sidebar);
  for (const id of ['search-progress','search-progress-label','cancel-search','retry-panel','retry-search']) {
    assert.equal(html.split(`id="${id}"`).length, 2, id);
  }
});

test('cancelling an initial linked search drops the pending site and leaves the start screen ready', async () => {
  const { document, window, helper, nodes, node } = setup({ hidden: true });
  const location = new URL('http://localhost/explore?q=石窟&site=wd%3AQ43286&phase=wd-Q43286-1');
  document.getElementById = id => {
    if (!nodes.has(id)) {
      const control = new Element();
      control.onFocus = () => { document.activeElement = control; };
      nodes.set(id, control);
    }
    return node(id);
  };
  const body = new Element();
  body.classes.add('workbench-idle');
  node('workspace-examples').open = true;
  Object.assign(document, { body, querySelectorAll: () => [], createElement: () => new Element() });
  Object.assign(window, { location, clearTimeout, matchMedia: () => ({ matches: true }),
    history: { replaceState: (_state: unknown, _title: string, url: string) => { location.href = url; } } });
  let finishSearch!: (response: Response) => void;
  const search = new Promise<Response>(resolve => { finishSearch = resolve; });
  const requests: string[] = [];
  const context = createContext({
    window, document, URL, Headers, AbortController, ArchSearchWorkspace: helper,
    HTMLElement: Element, HTMLInputElement: Element, HTMLButtonElement: Element, HTMLFormElement: Element,
    HTMLHeadingElement: Element, HTMLDListElement: Element, HTMLOListElement: Element, HTMLSpanElement: Element,
    HTMLDivElement: Element, HTMLParagraphElement: Element, HTMLDialogElement: Element, HTMLDetailsElement: Element,
    ArchSearchLlm: { create: () => ({
      enabled: () => false, requestOptions: () => ({}), load() {}, setRequested() {}, setServiceStatus() {},
    }) },
    fetch: (path: string) => {
      requests.push(path);
      if (path === '/api/search') return search;
      if (path === '/api/status') return Response.json({ corpus: { count: 1 }, semantic: { ready: true } });
      return Response.json({ types: [] });
    },
  });
  for (const module of ['research', 'app']) {
    const source = readFileSync(`src/archsearch/frontend/${module}.ts`, 'utf8');
    runInContext(ts.transpileModule(source, { compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.None } }).outputText, context);
  }
  await setImmediate();
  assert.ok(requests.includes('/api/search'));
  const cancel = node('cancel-search');
  node('search-progress').contained.add(cancel);
  cancel.focus();
  cancel.fire('click');
  // A response may already be in flight when the browser aborts the request.
  finishSearch(Response.json({ query: '石窟', mode: 'semantic', results: [] }));
  await setImmediate();
  assert.equal(requests.some(path => path.startsWith('/api/sites/')), false);
  assert.ok(node('workspace').hidden && node('workspace-examples').open);
  assert.ok(node('search-progress').hidden);
  assert.equal(node('query').value, '石窟');
  assert.equal(document.activeElement, node('query'));
  assert.equal(location.search, '');
});

test('programmatic result activation can retain the current query focus',()=>{
  const h=setup();const input=new Element();h.document.activeElement=input;
  h.helper.activateResults({focus:false});assert.equal(h.document.activeElement,input);assert.equal(h.node('workspace-results-view').hidden,false);
  h.helper.activateResults({focus:true});assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
});

test('a folded results panel exposes the result count without changing focus or layout preference',()=>{
  const h=setup({small:true}),toggle=h.node('workspace-toggle-sidebar'),label=h.node('workspace-toggle-sidebar-label');
  const input=new Element();h.document.activeElement=input;
  assert.equal(label.textContent,'展开资料');
  h.helper.setSearchResultCount(10);
  assert.equal(label.textContent,'结果 10');
  assert.equal(toggle.attributes.get('aria-label'),'查看检索结果，共 10 条');
  assert.equal(h.node('workspace-sidebar').hidden,true);
  assert.equal(h.document.activeElement,input);
  assert.equal(h.writes.length,0);
  h.helper.setSearchResultCount(0);
  assert.equal(label.textContent,'结果 0');
  toggle.fire('click');
  assert.equal(label.textContent,'收起资料');
  assert.equal(h.node('workspace-results-view').hidden,false);
  toggle.fire('click');
  assert.equal(label.textContent,'结果 0');
});

test('resizing while reading below the workspace keeps height independent of scroll and returns cleanly to the top',()=>{
  const h=setup({saved:'{"sidebar_width":500}'}),grid=h.node('workspace');
  const reader=new Element();h.document.activeElement=reader;
  assert.equal(grid.values.get('--workspace-height'),'806px');
  h.window.innerHeight=844;
  for(const scrollY of [1058,1960,900]) {
    h.window.scrollY=scrollY;grid.bounds.top=180-scrollY;
    h.window.dispatchEvent(new Event('resize'));
    assert.equal(grid.values.get('--workspace-height'),'650px');
    assert.equal(h.node('workspace-divider').attributes.get('aria-valuenow'),'500');
    assert.equal(h.document.activeElement,reader);
  }
  h.window.scrollY=0;grid.bounds.top=180;h.window.innerHeight=1000;
  h.window.dispatchEvent(new Event('resize'));
  assert.equal(grid.values.get('--workspace-height'),'806px');
  h.window.innerHeight=400;h.window.scrollY=1200;grid.bounds.top=-1020;
  h.window.dispatchEvent(new Event('resize'));
  assert.equal(grid.values.get('--workspace-height'),'430px');
  assert.equal(h.writes.length,0);
});
test('keyboard resizing clamps dimensions and stores only explicit layout preferences',()=>{
  const h=setup();const divider=h.node('workspace-divider');divider.fire('keydown',{key:'End'});assert.equal(divider.attributes.get('aria-valuenow'),'580');
  divider.fire('keydown',{key:'ArrowRight'});assert.equal(divider.attributes.get('aria-valuenow'),'580');
  divider.fire('keydown',{key:'Home'});assert.equal(divider.attributes.get('aria-valuenow'),'280');divider.fire('keydown',{key:'ArrowRight'});assert.equal(divider.attributes.get('aria-valuenow'),'296');
  assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:296,sidebar_collapsed:false});assert.equal(h.writes.at(-1)!.key,'archsearch.workspace.layout.v1');
});
test('pointer resizing uses capture and keeps space for both maps',()=>{
  const h=setup();const divider=h.node('workspace-divider');
  divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:7});assert.equal(divider.hasPointerCapture(7),true);
  divider.fire('pointermove',{pointerId:7,clientX:500});assert.equal(divider.attributes.get('aria-valuenow'),'500');
  divider.fire('pointerup',{pointerId:7});assert.equal(divider.hasPointerCapture(7),false);assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:500,sidebar_collapsed:false});
  assert.equal(h.helper.layoutWidth(580,1000),468);assert.equal(h.helper.layoutWidth(Infinity,1400),350);assert.equal(h.helper.layoutWidth(-10,1400),280);
});
test('narrow screens ignore divider dragging and keyboard resizing',()=>{
  const h=setup({small:true});const divider=h.node('workspace-divider');divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:7});divider.fire('pointermove',{pointerId:7,clientX:500});divider.fire('keydown',{key:'End'});
  assert.equal(h.writes.length,0);assert.equal(divider.attributes.get('aria-valuenow'),'350');
});
test('restored preferences ignore arbitrary properties and malformed or blocked storage',()=>{
  const h=setup({saved:'{"sidebar_width":470,"query":"private","api_key":"secret"}'});h.node('workspace-divider').fire('keydown',{key:'ArrowLeft'});
  assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:454,sidebar_collapsed:false});
  assert.doesNotThrow(()=>setup({saved:'broken json'}));assert.doesNotThrow(()=>setup({storageFails:true}).node('workspace-divider').fire('keydown',{key:'End'}));
});
test('detail opens on the panel, preserves subsequent navigation and restores the opener',()=>{
  const h=setup();const opener=new Element();opener.onFocus=()=>{h.document.activeElement=opener;};
  h.helper.openDetail(opener);
  assert.equal(h.node('detail-dialog').open,true);assert.equal(h.node('detail-panel').hidden,false);
  assert.equal(h.document.activeElement,h.node('detail-panel'));
  const tab=new Element();
  h.document.activeElement=tab;
  h.helper.openDetail();
  assert.equal(h.document.activeElement,tab);
  h.node('close-detail').fire('click');assert.equal(h.node('detail-dialog').open,false);assert.equal(h.document.activeElement,opener);assert.equal(h.closed(),1);assert.equal(h.node('detail-panel').hidden,true);
});
test('native Escape closes the dialog and removed or hidden openers fall back to the sidebar toggle',()=>{
  const h=setup();const opener=new Element();opener.isConnected=false;h.helper.openDetail(opener);h.node('detail-dialog').pressEscape();assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
  opener.isConnected=true;opener.blocked=true;h.helper.openDetail(opener);h.helper.closeDetail();assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
});
test('programmatic closing can skip restoring a previous opener',()=>{
  const h=setup();h.helper.openDetail(new Element());const current=new Element();h.document.activeElement=current;h.helper.closeDetail({restoreFocus:false});assert.equal(h.document.activeElement,current);
});
test('an asynchronously queued old close cannot hide a reopened detail or replace its opener',()=>{
  const h=setup();const dialog=h.node('detail-dialog');dialog.queuedClose=true;
  const first=new Element(),second=new Element();first.onFocus=()=>{h.document.activeElement=first;};second.onFocus=()=>{h.document.activeElement=second;};
  h.helper.openDetail(first);h.helper.closeDetail({restoreFocus:false});h.helper.openDetail(second);
  assert.equal(dialog.open,true);assert.equal(h.node('detail-panel').hidden,false);
  dialog.flushCloseEvents();
  assert.equal(dialog.open,true);assert.equal(h.node('detail-panel').hidden,false);assert.equal(h.closed(),0);assert.equal(h.document.activeElement,h.node('detail-panel'));
  h.helper.closeDetail();dialog.flushCloseEvents();
  assert.equal(h.node('detail-panel').hidden,true);assert.equal(h.document.activeElement,second);assert.equal(h.closed(),1);
});
test('only a real backdrop click closes the native dialog',()=>{
  const h=setup();const dialog=h.node('detail-dialog');dialog.bounds={left:100,top:100,right:700,bottom:700,width:600,height:600};h.helper.openDetail();
  dialog.fire('click',{clientX:200,clientY:200});assert.equal(dialog.open,true);dialog.fire('click',{clientX:20,clientY:20});assert.equal(dialog.open,false);
});
test('Escape closes open example menu and returns focus from hidden fields to its summary',()=>{
  const h=setup();const menu=h.node('workspace-examples'),item=new Element();menu.contained.add(item);menu.open=true;
  h.document.activeElement=item;
  const escape=new Event('keydown',{cancelable:true});Object.defineProperty(escape,'key',{value:'Escape'});h.document.dispatchEvent(escape);
  assert.equal(menu.open,false);assert.equal(escape.defaultPrevented,true);
  assert.equal(h.document.activeElement,menu.summary);assert.equal(h.helper.isSidebarCollapsed(),false);
});

test('opening model settings folds the example menu and Escape leaves model dialog focus and sidebar state alone',()=>{
  const h=setup(),model=h.node('llm-settings');
  h.node('workspace-examples').open=true;
  h.window.dispatchEvent(new Event('archsearch:modelsettingsopen'));
  assert.equal(h.node('workspace-examples').open,false);
  model.open=true;const field=new Element();h.document.activeElement=field;h.node('workspace-examples').open=true;
  const escape=new Event('keydown',{cancelable:true});Object.defineProperty(escape,'key',{value:'Escape'});h.document.dispatchEvent(escape);
  assert.equal(model.open,true);assert.equal(h.node('workspace-examples').open,true);assert.equal(escape.defaultPrevented,false);
  assert.equal(h.document.activeElement,field);assert.equal(h.helper.isSidebarCollapsed(),false);assert.equal(h.writes.length,0);
});

test('map tools notify layout changes independently without changing persisted sidebar preferences',()=>{
  const h=setup({saved:'{"sidebar_width":500}'}),tools=h.node('map-tools');
  h.node('workspace-examples').open=true;
  const before=h.changes();
  for(const open of [true,false,true,false]) {
    tools.open=open;tools.fire('toggle');
    assert.equal(h.node('workspace-examples').open,true);
    assert.equal(h.node('workspace-divider').attributes.get('aria-valuenow'),'500');
    assert.equal(h.helper.isSidebarCollapsed(),false);
  }
  assert.equal(h.changes(),before+4);assert.equal(h.writes.length,0);
});

test('Escape inside open map tools closes only that disclosure and restores its visible summary',()=>{
  const h=setup(),tools=h.node('map-tools'),field=new Element();tools.contained.add(field);tools.open=true;
  h.node('workspace-examples').open=true;h.document.activeElement=field;
  const escape=new Event('keydown',{cancelable:true});Object.defineProperty(escape,'key',{value:'Escape'});h.document.dispatchEvent(escape);
  assert.equal(escape.defaultPrevented,true);assert.equal(tools.open,false);assert.equal(h.document.activeElement,tools.summary);
  assert.equal(h.node('workspace-examples').open,true);assert.equal(h.helper.isSidebarCollapsed(),false);assert.equal(h.writes.length,0);
});

test('Escape elsewhere leaves map tools open and preserves the existing sidebar keyboard action',()=>{
  const h=setup(),tools=h.node('map-tools');tools.open=true;
  const escape=()=>{const event=new Event('keydown',{cancelable:true});Object.defineProperty(event,'key',{value:'Escape'});h.document.dispatchEvent(event);return event;};
  const map=new Element();h.document.activeElement=map;
  assert.equal(escape().defaultPrevented,false);assert.equal(tools.open,true);assert.equal(h.document.activeElement,map);
  const item=new Element();h.node('workspace-results-view').contained.add(item);h.document.activeElement=item;assert.equal(escape().defaultPrevented,true);
  assert.equal(h.helper.isSidebarCollapsed(),true);assert.equal(tools.open,true);
});

test('closing map tools reveals its summary when it is above, below or obscured by the sticky search bar',()=>{
  const h=setup({saved:'{"sidebar_width":500}'}),tools=h.node('map-tools'),summary=tools.summary!,field=new Element();tools.contained.add(field);
  h.window.innerHeight=390;
  for(const [index,top] of [-70,75,360].entries()) {
    summary.bounds={left:0,top,width:200,right:200,bottom:top+44,height:44};tools.open=true;h.document.activeElement=field;
    const escape=new Event('keydown',{cancelable:true});Object.defineProperty(escape,'key',{value:'Escape'});h.document.dispatchEvent(escape);
    assert.equal(tools.open,false);assert.equal(h.document.activeElement,summary);assert.equal(escape.defaultPrevented,true);
    assert.equal(summary.scrolls.length,index+1);assert.deepEqual(summary.scrolls.at(-1),{block:'center',behavior:'instant'});
  }
  summary.bounds={left:0,top:-70,width:200,right:200,bottom:-26,height:44};h.document.activeElement=field;tools.fire('toggle');
  assert.equal(h.document.activeElement,summary);assert.equal(summary.scrolls.length,4);
  assert.equal(h.helper.isSidebarCollapsed(),false);assert.equal(h.node('workspace-divider').attributes.get('aria-valuenow'),'500');assert.equal(h.writes.length,0);
});

test('closing map tools keeps an already visible summary in place across desktop and narrow viewports',()=>{
  const h=setup(),tools=h.node('map-tools'),summary=tools.summary!,field=new Element();tools.contained.add(field);
  for(const [height,searchBottom,top] of [[1000,173,176],[844,168,171],[390,111,176]]) {
    h.window.innerHeight=height;h.search.bounds.bottom=searchBottom;summary.bounds={left:0,top,width:200,right:200,bottom:top+44,height:44};
    tools.open=true;h.document.activeElement=field;
    const escape=new Event('keydown',{cancelable:true});Object.defineProperty(escape,'key',{value:'Escape'});h.document.dispatchEvent(escape);
    assert.equal(h.document.activeElement,summary);assert.equal(summary.scrolls.length,0);
    h.document.activeElement=field;tools.fire('toggle');assert.equal(h.document.activeElement,summary);assert.equal(summary.scrolls.length,0);
  }
  assert.equal(h.writes.length,0);assert.equal(h.helper.isSidebarCollapsed(),false);
});

test('closing map tools restores hidden field focus without stealing an unrelated map focus',()=>{
  const h=setup(),tools=h.node('map-tools'),field=new Element();tools.contained.add(field);
  h.document.activeElement=field;tools.open=false;const before=h.changes();tools.fire('toggle');
  assert.equal(h.document.activeElement,tools.summary);assert.equal(h.changes(),before+1);
  const map=new Element();h.document.activeElement=map;tools.fire('toggle');
  assert.equal(h.document.activeElement,map);assert.equal(h.writes.length,0);
});

test('modal Escape and handled keyboard events do not close background map tools',()=>{
  const h=setup(),tools=h.node('map-tools');tools.open=true;h.document.activeElement=tools.summary;
  const escape=(handled=false)=>{const event=new Event('keydown',{cancelable:true});Object.defineProperty(event,'key',{value:'Escape'});if(handled)event.preventDefault();h.document.dispatchEvent(event);return event;};
  h.node('llm-settings').open=true;assert.equal(escape().defaultPrevented,false);assert.equal(tools.open,true);
  h.node('llm-settings').open=false;h.helper.openDetail();assert.equal(escape().defaultPrevented,false);assert.equal(tools.open,true);
  h.helper.closeDetail();h.document.activeElement=tools.summary;escape(true);assert.equal(tools.open,true);
  assert.equal(h.helper.isSidebarCollapsed(),false);assert.equal(h.writes.length,0);
});

test('floating map tools close button restores summary focus and outside pointerdown dismisses popover',()=>{
  const h=setup(),tools=h.node('map-tools'),close=h.node('close-map-tools');
  tools.open=true;
  const insideEvent=new Event('pointerdown');
  Object.defineProperty(insideEvent,'target',{value:close});
  h.document.dispatchEvent(insideEvent);
  assert.equal(tools.open,true);
  close.fire('click');
  assert.equal(tools.open,false);
  assert.equal(h.document.activeElement,tools.summary);
  tools.open=true;
  const outsideEvent=new Event('pointerdown');
  Object.defineProperty(outsideEvent,'target',{value:new Element()});
  h.document.dispatchEvent(outsideEvent);
  assert.equal(tools.open,false);
});

test('the floating panel toggle hides controls and divider while preserving collapsed state',()=>{
  const h=setup();const toggle=h.node('workspace-toggle-sidebar'),divider=h.node('workspace-divider');
  toggle.focus();toggle.fire('click');
  assert.equal(h.helper.isSidebarCollapsed(),true);assert.equal(h.node('workspace-sidebar').hidden,true);
  assert.equal(divider.hidden,true);assert.equal(divider.tabIndex,-1);assert.equal(toggle.attributes.get('aria-expanded'),'false');
  assert.equal(h.node('workspace-toggle-sidebar-label').textContent,'展开资料');
  assert.equal(h.document.activeElement,toggle);
  assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:350,sidebar_collapsed:true});
  divider.fire('keydown',{key:'End'});divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:4});assert.equal(divider.captures.size,0);
  toggle.fire('click');assert.equal(h.node('workspace-sidebar').hidden,false);assert.equal(divider.hidden,false);assert.equal(divider.tabIndex,0);
  assert.equal(toggle.attributes.get('aria-expanded'),'true');assert.equal(h.node('workspace-results-view').hidden,false);
});

test('search activation never expands a collapsed panel',()=>{
  const h=setup({saved:'{"sidebar_width":460,"sidebar_collapsed":true}'});const input=new Element();h.document.activeElement=input;
  h.helper.activateResults({focus:false});
  assert.equal(h.helper.isSidebarCollapsed(),true);assert.equal(h.document.activeElement,input);assert.equal(h.writes.length,0);
  h.helper.activateResults({focus:true});assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));assert.equal(h.node('workspace-sidebar').hidden,true);
});

test('collapsing focused fields or the divider returns focus to the visible toggle but leaves map focus alone',()=>{
  const h=setup();const field=new Element();h.node('workspace-results-view').contained.add(field);h.document.activeElement=field;
  h.helper.setSidebarCollapsed(true,{focus:false});assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
  h.helper.setSidebarCollapsed(false);h.node('workspace-divider').focus();h.helper.setSidebarCollapsed(true);
  assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
  const map=new Element();h.document.activeElement=map;h.helper.setSidebarCollapsed(false);h.helper.setSidebarCollapsed(true);assert.equal(h.document.activeElement,map);
});

test('phone defaults and saved boolean preferences are distinct from legacy width-only preferences',()=>{
  assert.equal(setup().helper.isSidebarCollapsed(),false);
  assert.equal(setup({small:true}).helper.isSidebarCollapsed(),true);
  assert.equal(setup({small:true,saved:'{"sidebar_width":500}'}).helper.isSidebarCollapsed(),true);
  assert.equal(setup({small:true,saved:'{"sidebar_width":500,"sidebar_collapsed":false}'}).helper.isSidebarCollapsed(),false);
  assert.equal(setup({saved:'{"sidebar_collapsed":true}'}).helper.isSidebarCollapsed(),true);
  assert.equal(setup({small:true,saved:'{"sidebar_collapsed":"false","sidebar_width":"500"}'}).node('workspace-divider').attributes.get('aria-valuenow'),'350');
});

test('desktop width survives phone measurement, collapse persistence, refresh and return to a wide window',()=>{
  const options={small:false};const h=setup(options),divider=h.node('workspace-divider');
  divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:8});divider.fire('pointermove',{pointerId:8,clientX:500});divider.fire('pointerup',{pointerId:8});
  options.small=true;h.node('workspace').bounds.width=390;h.window.dispatchEvent(new Event('resize'));h.helper.setSidebarCollapsed(true);
  assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:500,sidebar_collapsed:true});
  const restoredOptions={small:true,saved:h.writes.at(-1)!.value};const restored=setup(restoredOptions);
  restoredOptions.small=false;restored.window.dispatchEvent(new Event('resize'));restored.helper.setSidebarCollapsed(false);
  assert.equal(restored.node('workspace-divider').attributes.get('aria-valuenow'),'500');
  restored.node('workspace').bounds.width=1000;restored.window.dispatchEvent(new Event('resize'));assert.equal(restored.node('workspace-divider').attributes.get('aria-valuenow'),'468');
  restored.helper.setSidebarCollapsed(true);assert.equal(JSON.parse(restored.writes.at(-1)!.value).sidebar_width,500);
  restored.node('workspace').bounds.width=1400;restored.window.dispatchEvent(new Event('resize'));assert.equal(restored.node('workspace-divider').attributes.get('aria-valuenow'),'500');
});

test('collapse and cancellation finish active pointer drags before release notifications can reenter',()=>{
  const h=setup(),divider=h.node('workspace-divider');divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:7});divider.fire('pointermove',{pointerId:7,clientX:490});
  h.helper.setSidebarCollapsed(true);assert.equal(divider.captures.size,0);assert.equal(h.node('workspace').classes.has('is-resizing'),false);
  assert.deepEqual(JSON.parse(h.writes.at(-1)!.value),{sidebar_width:490,sidebar_collapsed:true});
  divider.fire('pointermove',{pointerId:7,clientX:570});assert.equal(divider.attributes.get('aria-valuenow'),'490');
  h.helper.setSidebarCollapsed(false);divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:9});divider.fire('pointermove',{pointerId:9,clientX:510});divider.fire('pointercancel',{pointerId:9});
  assert.equal(divider.captures.size,0);assert.equal(h.node('workspace').classes.has('is-resizing'),false);assert.equal(JSON.parse(h.writes.at(-1)!.value).sidebar_width,510);
  divider.fire('pointerdown',{button:0,isPrimary:true,pointerId:11});divider.fire('pointermove',{pointerId:11,clientX:530});divider.releasePointerCapture(11);
  assert.equal(divider.captures.size,0);assert.equal(h.node('workspace').classes.has('is-resizing'),false);assert.equal(JSON.parse(h.writes.at(-1)!.value).sidebar_width,530);
});

test('revealMaps only folds a narrow floating panel and keeps results panel ready',()=>{
  const desktop=setup();desktop.helper.revealMaps();assert.equal(desktop.helper.isSidebarCollapsed(),false);assert.equal(desktop.writes.length,0);
  const phone=setup({small:true,saved:'{"sidebar_collapsed":false}'});phone.helper.revealMaps();
  assert.equal(phone.helper.isSidebarCollapsed(),true);
  phone.helper.setSidebarCollapsed(false,{focus:false});assert.equal(phone.node('workspace-results-view').hidden,false);
});

test('closing a detail whose opener is in a collapsed panel restores the visible toggle',()=>{
  const h=setup(),opener=new Element();h.node('workspace-results-view').contained.add(opener);
  h.helper.openDetail(opener);h.helper.setSidebarCollapsed(true);assert.equal(h.document.activeElement,h.node('detail-panel'));
  h.helper.closeDetail();assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
});

test('Escape respects menus, modal dialogs and map popup focus before folding the panel',()=>{
  const h=setup();const escape=()=>{const event=new Event('keydown',{cancelable:true});Object.defineProperty(event,'key',{value:'Escape'});h.document.dispatchEvent(event);return event;};
  const map=new Element();h.document.activeElement=map;escape();assert.equal(h.helper.isSidebarCollapsed(),false);
  const item=new Element();h.node('workspace-results-view').contained.add(item);
  h.document.activeElement=item;h.node('workspace-examples').open=true;escape();assert.equal(h.node('workspace-examples').open,false);assert.equal(h.helper.isSidebarCollapsed(),false);
  h.node('llm-settings').open=true;escape();assert.equal(h.node('llm-settings').open,true);assert.equal(h.helper.isSidebarCollapsed(),false);h.node('llm-settings').open=false;
  h.helper.openDetail();escape();assert.equal(h.helper.isSidebarCollapsed(),false);h.helper.closeDetail();
  h.document.activeElement=item;assert.equal(escape().defaultPrevented,true);assert.equal(h.helper.isSidebarCollapsed(),true);assert.equal(h.document.activeElement,h.node('workspace-toggle-sidebar'));
});
