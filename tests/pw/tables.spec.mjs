/* What the built category tables must do in a browser, which the Python tests cannot see (logs D244, D245).
 *
 * These are Playwright specs, run against a built `docs/` served over HTTP, in Chromium, Firefox and WebKit at
 * 390 and 1280 px. They need a browser, so they are not part of the `unittest` suite; what can be read from the
 * sources instead is held in `tests/test_table_reading.py`.
 *
 * Three things are held here:
 *   1. no status table is cut at the width where its wrapper stops scrolling sideways (D244) — the clip has no
 *      scrollbar, so a table wider than its box would lose a column silently;
 *   2. the heading row sticks while the rows scroll past (D244);
 *   3. revealing the filter boxes moves nothing (D245), and a page with no script reserves no space for them.
 */
import { test, expect } from "@playwright/test";

/* The width at and above which `.table-scroll` is clipped instead of scrolled: 80rem, the stylesheet's own
 * breakpoint. Below it the heading does not stick and nothing here applies. */
const STICKY_FROM = 1280;
const PAGE = "chains.html";  // the widest status table: 7 columns, the most rows

/* Every page that carries a status table. Written out rather than crawled from the home page: crawling cost more
 * than the check and ran the test past its budget. A new category page belongs in this list. */
const CATEGORY_PAGES = ["bitcoin-layers.html", "bridges.html", "cdn.html", "chains.html", "custody.html",
  "enclaves.html", "exchanges.html", "hardware-wallets.html", "hsm-kms.html", "mpc-wallets.html", "oracles.html",
  "passkey-authenticators.html", "permissioned-ledgers.html", "privacy-protocols.html", "rollup-proofs.html", "smart-wallets.html",
  "software-kms.html", "software-wallets.html", "stablecoins.html", "staking-providers.html", "staking.html",
  "wrapped-assets.html"];

test("no status table is cut where its wrapper is clipped", async ({ page }, info) => {
  const width = page.viewportSize().width;
  test.skip(width < STICKY_FROM, `the clip starts at ${STICKY_FROM} px`);
  test.setTimeout(600_000);  // every category page, some of them 100,000 px tall
  const cut = [];
  for (const name of CATEGORY_PAGES) {
    await page.goto(name);
    const found = await page.evaluate(() => {
      const table = document.querySelector("table.status-table");
      if (!table) return null;
      const wrapper = table.closest(".table-scroll");
      const style = getComputedStyle(wrapper);
      return {
        clipped: style.overflowX === "clip",
        hidden: wrapper.scrollWidth - wrapper.clientWidth,
        clientWidth: wrapper.clientWidth,
        scrollWidth: wrapper.scrollWidth,
      };
    });
    if (found && found.clipped && found.hidden > 1) cut.push({ page: name, ...found });
  }
  expect(cut, `a clipped table wider than its box loses those pixels with no scrollbar: ${JSON.stringify(cut)}`)
    .toEqual([]);
});

test("the heading row sticks while the rows scroll past", async ({ page }) => {
  const width = page.viewportSize().width;
  test.skip(width < STICKY_FROM, `the heading sticks from ${STICKY_FROM} px`);
  await page.goto(PAGE);
  const stuck = await page.evaluate(() => {
    const table = document.querySelector("table.status-table");
    const rows = [...table.querySelectorAll("tbody tr")];
    rows[Math.floor(rows.length / 2)].scrollIntoView({ block: "center" });
    const box = table.querySelector("thead th").getBoundingClientRect();
    return { position: getComputedStyle(table.querySelector("thead th")).position, top: Math.round(box.top),
             onScreen: box.top >= -1 && box.bottom <= window.innerHeight + 1 };
  });
  expect(stuck.position).toBe("sticky");
  expect(stuck.onScreen, `the heading left the window at top ${stuck.top}`).toBe(true);
});

test("revealing the filter boxes moves nothing, and no script reserves nothing", async ({ page, browser }, info) => {
  /* The page with `theme.js` but without `site.js`: the mark is set before the first paint, so the boxes keep their
   * own height while still hidden. The table must sit at the same place once `site.js` has revealed them. */
  await page.route("**/site.js", route => route.abort());
  await page.goto(PAGE);
  const reserved = await page.evaluate(() => {
    const table = document.querySelector("table.status-table");
    const box = document.querySelector(".row-filter");
    return {
      tableTop: Math.round(table.getBoundingClientRect().top + window.scrollY),
      marked: document.documentElement.classList.contains("js"),
      boxHeight: box ? Math.round(box.getBoundingClientRect().height) : 0,
      boxHidden: box ? box.hasAttribute("hidden") : null,
    };
  });
  await page.unroute("**/site.js");

  await page.goto(PAGE);
  const revealed = await page.evaluate(() => {
    const table = document.querySelector("table.status-table");
    const box = document.querySelector(".row-filter");
    return {
      tableTop: Math.round(table.getBoundingClientRect().top + window.scrollY),
      boxHeight: box ? Math.round(box.getBoundingClientRect().height) : 0,
      boxHidden: box ? box.hasAttribute("hidden") : null,
    };
  });

  expect(reserved.marked, "theme.js must mark the page before the first paint").toBe(true);
  expect(reserved.boxHidden).toBe(true);
  expect(revealed.boxHidden).toBe(false);
  expect(reserved.boxHeight, "the hidden box must keep its own height on a marked page").toBeGreaterThan(0);
  expect(Math.abs(revealed.tableTop - reserved.tableTop),
    `the table moved ${revealed.tableTop - reserved.tableTop} px when the boxes were revealed`)
    .toBeLessThanOrEqual(1);

  /* With no script at all there is no mark, so there is no reservation and no empty gap. */
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: page.viewportSize() });
  const bare = await context.newPage();
  await bare.goto(new URL(PAGE, info.project.use.baseURL).href);
  const without = await bare.evaluate(() => {
    const box = document.querySelector(".row-filter");
    return { marked: document.documentElement.classList.contains("js"),
             boxHeight: box ? Math.round(box.getBoundingClientRect().height) : 0,
             rows: document.querySelectorAll("table.status-table tbody tr").length };
  });
  await context.close();
  expect(without.marked).toBe(false);
  expect(without.boxHeight, "a page with no script must reserve no space for a box it never draws").toBe(0);
  expect(without.rows, "the table itself is complete without the script").toBeGreaterThan(0);
});
