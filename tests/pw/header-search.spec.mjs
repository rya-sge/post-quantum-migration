/* The six acceptance tests for the header's search field (pq-plan74#D228, #D229, #D230), in three engines at two
 * widths. The Python suite asserts the markup, stylesheet and script contract; these assert what a browser does
 * with it, which no amount of reading the diff can tell you.
 *
 * They are Playwright tests (`@playwright/test`), run against a built `docs/` served locally, with this folder
 * passed as the spec folder. They need no network: every page comes from the served copy.
 *
 * Width-specific tests read the viewport rather than the project name, so each runs where it belongs and is
 * skipped elsewhere. Measured on 18 December 2026 in Chromium 156, Firefox 162 and WebKit 27.2: 0 failing. */
import { test, expect } from "@playwright/test";

const PAGES = ["index.html", "chains.html", "algorithms/ml-kem.html", "learn/index.html", "search.html", "about.html"];
const PHONE = 640;  /* the stylesheet's breakpoint: 40rem */

function wide(page) { return page.viewportSize().width > PHONE; }

/* --- Test 1: a field in the header of every page, at 1280-1440 px, with nothing clicked ------------------- */

test("1. the field is visible in the header of every page at a laptop width", async ({ page }) => {
  test.skip(!wide(page), "the laptop width only");
  for (const path of PAGES) {
    await page.goto(path);
    const field = page.locator("#header-search-input");
    await expect(field, path).toBeVisible();
    await expect(field, path).toHaveAttribute("placeholder", "Search chains, wallets, terms…");
    const box = await field.boundingBox();
    expect(box.width, `${path}: the field has no width`).toBeGreaterThan(100);
    /* right-aligned: its right edge is in the right half of the header */
    const header = await page.locator("header.site-header").boundingBox();
    expect(box.x, `${path}: the field is not right-aligned`).toBeGreaterThan(header.x + header.width / 2);
    /* and it took no click: nothing was pressed between goto and here */
    await expect(page.locator("button.nav-search-tab"), path).toBeHidden();
  }
});

/* --- Test 2: at 390 px an icon opens the field in one tap ------------------------------------------------- */

test("2. at a phone width the icon opens the field full-width in one tap", async ({ page }) => {
  test.skip(wide(page), "the phone width only");
  await page.goto("index.html");
  const field = page.locator("#header-search-input");
  const icon = page.locator("button.nav-search-tab");
  await expect(field).toBeHidden();
  await expect(icon).toBeVisible();
  const iconBox = await icon.boundingBox();
  /* 43.99 and not 44: with `box-sizing: border-box` the border is inside the 44 px, and Firefox reports the box as
   * 43.999996 px -- four microns, its own layout rounding, not a control a finger misses. Chromium and WebKit both
   * report 44. Lowering the floor below 43.99 would start accepting a genuinely short control. */
  expect(iconBox.width, "the icon is narrower than a finger").toBeGreaterThanOrEqual(43.99);
  expect(iconBox.height, "the icon is shorter than a finger").toBeGreaterThanOrEqual(43.99);
  await icon.click();                                   /* one tap */
  await expect(field).toBeVisible();
  const fieldBox = await field.boundingBox();
  expect(fieldBox.width, "the field is not the width of the screen").toBeGreaterThan(300);
  await expect(field).toBeFocused();                    /* the cursor is in it, so the keyboard comes up */
});

test("2b. the drawer holds one search entry and the bar's link is not shown twice", async ({ page }) => {
  test.skip(wide(page), "the phone width only");
  await page.goto("index.html");
  await page.locator("button.nav-fold-tab").click();
  const drawer = page.locator("#site-menu");
  await expect(drawer).toBeVisible();
  const entries = drawer.locator("a.nav-drawer-search:visible, li.nav-item-search:visible");
  expect(await entries.count(), "the drawer does not hold exactly one search entry").toBe(1);
});

/* --- Test 3: Canton + Enter reaches the Canton results ---------------------------------------------------- */

test("3. typing Canton and pressing Enter opens the search page with the results shown", async ({ page }) => {
  await page.goto("index.html");
  if (!wide(page)) { await page.locator("button.nav-search-tab").click(); }
  const field = page.locator("#header-search-input");
  await field.click();
  await field.fill("Canton");
  await field.press("Enter");
  await page.waitForURL(/search\.html#q=Canton$/);
  await expect(page.locator("#search-input")).toHaveValue("Canton");
  const shown = page.locator("#search-list > li:visible");
  expect(await shown.count(), "no Canton result is shown").toBeGreaterThan(0);
  await expect(page.locator("#search-list > li:visible").first()).toContainText(/Canton/i);
  await expect(page.locator("#search-count")).toContainText(/result/);
});

/* --- Test 4: the search page opened with a query shows the results and fills its field -------------------- */

test("4. the search page opened with a Solana query shows the Solana results", async ({ page }) => {
  await page.goto("search.html#q=Solana");
  await expect(page.locator("#search-input")).toHaveValue("Solana");
  const shown = page.locator("#search-list > li:visible");
  expect(await shown.count(), "no Solana result is shown").toBeGreaterThan(0);
  await expect(shown.first()).toContainText(/Solana/i);
});

/* --- Test 5: "/" focuses the field, and never while the reader is typing ---------------------------------- */

test("5. the slash key puts the cursor in the field, on any page", async ({ page }) => {
  for (const path of ["index.html", "chains.html", "algorithms/ml-kem.html"]) {
    await page.goto(path);
    await page.locator("h1").click();                   /* focus somewhere that is not a field */
    await page.keyboard.press("/");
    await expect(page.locator("#header-search-input"), path).toBeFocused();
    await expect(page.locator("#header-search-input"), path).toHaveValue("");  /* the "/" was not typed in */
  }
});

test("5b. the slash key does nothing while the reader is typing in another field", async ({ page }) => {
  await page.goto("terms.html");
  const filter = page.locator('input[type="search"]').nth(1);  /* the Glossary's own "Filter terms" box */
  await filter.click();
  await expect(filter).toBeFocused();
  await page.keyboard.press("/");
  await expect(filter, "the shortcut jumped the cursor out of a box being typed in").toBeFocused();
  await expect(filter).toHaveValue("/");
  /* and in the header field itself: a "/" typed there is a letter, not a shortcut */
  const field = page.locator("#header-search-input");
  if (!(await field.isVisible())) { await page.locator("button.nav-search-tab").click(); }
  await field.click();
  await field.fill("ml");
  await page.keyboard.press("/");
  await expect(field).toHaveValue("ml/");
});

/* --- Test 6: the policy is the same one, and nothing leaves the page -------------------------------------- */

test("6. no security header is weakened and the field is no form", async ({ page }) => {
  await page.goto("index.html");
  const policy = await page.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute("content");
  expect(policy).toBe("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; " +
                      "base-uri 'none'; form-action 'none'");
  expect(await page.locator("form").count(), "the page holds a form").toBe(0);
  /* a search leaves no entry in a host's log: the words go in the fragment, which is never requested */
  const asked = [];
  page.on("request", (request) => asked.push(request.url()));
  if (!wide(page)) { await page.locator("button.nav-search-tab").click(); }
  const field = page.locator("#header-search-input");
  await field.click();
  await field.fill("dilithium");
  await field.press("Enter");
  await page.waitForURL(/#q=dilithium$/);
  for (const url of asked) {
    expect(url, "the typed words reached the host in a request").not.toContain("dilithium");
    expect(url, "a query string was sent").not.toContain("?q=");
  }
});

/* --- The claim the script's comment makes: `autofocus` cannot be used here -------------------------------- */

test("the autofocus primitive would take the focus on every page load at a laptop width", async ({ page }) => {
  test.skip(!wide(page), "the laptop width only: there the field is in the flow");
  await page.route("**/index.html", async (route) => {
    const answer = await route.fetch();
    const body = (await answer.text()).replace('id="header-search-input" type="search"',
                                               'id="header-search-input" type="search" autofocus');
    await route.fulfill({ response: answer, body, headers: { ...answer.headers(), "content-length": undefined } });
  });
  await page.goto("index.html");
  await expect(page.locator("#header-search-input"),
               "autofocus did NOT take the focus: the script could have used it instead").toBeFocused();
});
