import assert from "node:assert/strict";
import test from "node:test";
import { chromium } from "playwright-core";

test("the packaged retrieval lab runs without the server", { timeout: 20000 }, async (ctx) => {
    const browser = await chromium.launch({ channel: "chrome", headless: true });
    ctx.after(() => browser.close());
    const page = await browser.newPage({ locale: "en-US", viewport: { width: 390, height: 844 } });
    page.setDefaultTimeout(4000);
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.route(/^https?:/, (route) => {
        errors.push(route.request().url());
        return route.abort();
    });
    await page.goto(new URL("../src/cortex/api/static/lab.html", import.meta.url).href);
    assert.equal(await page.textContent("#qid"), "u044");
    assert.deepEqual(await page.locator(".c-track b").allTextContents(), [
        "Miss",
        "Miss",
        "Rank 4",
        "Rank 1",
    ]);
    const recorded = await page.evaluate(() =>
        JSON.parse(document.querySelector("#records").textContent).questions.find(q => q.id === "u044").stages);
    const expected = recorded.map(row => row.score == null ? "—" : row.score + "/5");
    assert.deepEqual(await page.locator(".stage-score").allTextContents(), expected);
    await page.locator("#answer .c-cite").first().focus();
    assert.equal(await page.textContent("#c-docs .linked span"), "metadata.md");
    await page.click("#compare");
    const columns = page.locator(".compare-grid section");
    assert.equal(await columns.count(), 2);
    await columns.first().locator("select").selectOption("1");
    await columns.last().locator("select").selectOption("1");
    assert.equal(await columns.first().locator("select").inputValue(), "3");
    assert.deepEqual((await columns.last().locator("li").allTextContents()).map(text => text.replace(" ✓", "")),
        recorded[1].paths);
    await columns.first().locator(".comparison-body > button").click();
    assert.equal(await page.locator("#modal").isVisible(), false);
    await page.click(".c-cite");
    assert.match(await page.textContent("#detail"), /metadata\.md/);
    await page.keyboard.press("Escape");
    await page.click("#c-loss");
    assert.equal(await page.locator("#q-list button").count(), 3);
    await page.click('#q-cats button[value="All"]');
    await page.fill("#q-find", "f001");
    await page.click("#q-list button");
    await page.keyboard.press("ArrowLeft");
    assert.match(page.url(), /#q=f001&stage=3$/);
    await page.reload();
    assert.equal(await page.textContent('.c-step[aria-pressed="true"] .stage-name'), "Reranking");
    await page.click("#lang-btn");
    assert.equal(await page.getAttribute("html", "lang"), "zh-CN");
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    assert.deepEqual(errors, []);
});
