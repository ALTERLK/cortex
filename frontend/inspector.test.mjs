import test from "node:test";
import assert from "node:assert/strict";
import {fileURLToPath} from "node:url";
import {chromium} from "playwright-core";

const sources = [
  {source:"guide.md", chunk_index:1, text:"<img src=x>" + "test ".repeat(90),
    trace:{dense_rank:3, sparse_rank:20, rrf_score:0.018, rerank_score:0.836}},
  {source:"intro.md", chunk_index:0, text:"Second", trace:{rrf_score:0.009}},
];
const done = {mode:"rag", latency_ms:1200, input_tokens:1000, output_tokens:10,
  cost_usd_est:0.0035, citations:{cited:[1],invalid:[]}};
const events = [
  ["step",{kind:"llm",name:"rewrite",ms:100}],
  ["escalate",{}],
  ["rewrite",{rewritten:"new query"}],
  ["sources",sources],
  ["step",{kind:"tool",name:"custom",ms:300,detail:"detail"}],
  ["step",{kind:"llm",name:"answer",ms:600,input_tokens:1000,output_tokens:10}],
  ["answer",{text:"Answer [1]"}], ["done",done],
];
const sse = list => list.map(([name,data]) => "event: "+name+"\ndata: "+JSON.stringify(data)+"\n\n").join("");
// The server marks a reply without text as not grounded, although its citation number is valid.
const bare = [["sources",sources], ["answer",{text:"[1]"}],
  ["done",{...done, citations:{cited:[1],invalid:[],grounded:false}}]];

test("chat, evidence and timing waterfall work offline", {timeout:20000}, async ctx => {
  const browser = await chromium.launch({channel:"chrome",headless:true});
  ctx.after(() => browser.close());
  const page = await browser.newPage({locale:"en-US",viewport:{width:1440,height:900}});
  page.setDefaultTimeout(4000);
  const errors = [];
  page.on("pageerror", e => { errors.push(e.message); console.error(e.stack); });
  let release;
  const blocked = new Promise(resolve => { release = resolve; });
  let received;
  let asked = 0;
  const request = new Promise(resolve => { received = resolve; });
  await page.route("**/*", route => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/ask/stream") {
      received();
      const body = sse(asked++ ? bare : events);
      return blocked.then(() => route.fulfill({contentType:"text/event-stream",body}));
    }
    if (path === "/stats") return route.fulfill({json:{version:"1",llm_model:"mock",documents:2,chunks:2,retrieval_mode:"hybrid"}});
    if (path === "/documents") return route.fulfill({json:{documents:[]}});
    if (path === "/" || path.startsWith("/static/")) {
      const asset = path === "/" ? "index.html" : path.slice(8);
      return route.fulfill({path:fileURLToPath(new URL("../src/cortex/api/static/"+asset,import.meta.url))});
    }
    return route.abort();
  });
  await page.goto("http://cortex.test/");
  const panel = page.locator("#inspector");
  const find = selector => panel.locator(selector);
  await page.dispatchEvent("#inspector-btn","click");
  await find(".inspector-empty").waitFor();
  await find(".icon-btn").click();
  await page.fill("#question","test");
  await page.press("#question","Enter");
  await request;
  await page.dispatchEvent("#inspector-btn","click");
  await find(".inspector-empty").waitFor();
  await find(".tab").last().click();
  await find(".inspector-empty").waitFor();
  release();
  await find(".trace-summary").waitFor();
  await page.locator(".cite").first().click();
  await find(".focus").waitFor();
  assert.equal(await find(".passage").count(),2);
  assert.equal(await find(".unused .path").textContent(),"intro.md");
  assert.equal(await find(".focus .dense i").count(),20);
  assert.equal(await find(".focus .dense i:nth-child(3).on").count(),1);
  assert.equal(await find(".focus .sparse i:nth-child(20).on").count(),1);
  assert.equal(await find(".passage-text img").count(),0);
  assert.equal(await find(".unused .meter i").evaluate(el=>el.style.transform),"scaleX(0.5)");
  assert.deepEqual(await find(".focus .val").allTextContents(),["#3","#20","0.0180","0.836"]);
  await find(".passage-more").click();
  assert.equal(await find(".open").count(),2);
  await find(".passage-more").click();
  assert.equal(await find(".open").count(),1);
  await find(".tab").last().click();
  await find(".trace-summary").waitFor();
  assert.deepEqual(await find(".trace-summary b").allTextContents(),["1.2 s","2","1,010","$0.0035"]);
  assert.equal(await find(".trace-note b").textContent(),"new query");
  assert.equal(await find(".span-marker").count(),1);
  assert.equal(await find(".bar").last().evaluate(el=>el.style.left),"40%");
  assert.equal(await find(".span-detail").last().textContent(),"1,000 in · 10 out");
  await page.evaluate(async()=> (await import("/static/js/i18n.js")).setLang("zh"));
  await page.getByRole("tab",{name:"链路"}).waitFor();
  await page.setViewportSize({width:390,height:844});
  await page.evaluate(()=>document.dispatchEvent(new Event("scrimclick")));
  assert.equal(await panel.isHidden(),true);
  assert.equal(await page.locator(".cite.on").count(),0);
  await page.locator(".src").last().click();
  await find(".unused.focus").waitFor();
  assert.equal(await page.locator(".app.inspector-open").count(),1);
  await find(".icon-btn").click();
  const label = page.locator(".verify").last();
  assert.equal(await label.getAttribute("class"),"verify ok");
  await page.fill("#question","again");
  await page.press("#question","Enter");
  await page.locator(".verify.warn").waitFor();
  assert.equal(await label.textContent(),"只有引用编号，没有回答");
  await page.evaluate(async()=> (await import("/static/js/i18n.js")).setLang("en"));
  assert.equal(await label.textContent(),"only a citation, no answer");
  assert.deepEqual(errors,[]);
});

