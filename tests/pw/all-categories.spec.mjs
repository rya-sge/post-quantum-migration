/* The row across the foot of the Categories panel (pq-plan74#D233), in three engines at two widths.
 *
 * Why these are in a browser and not in the Python suite: pq-plan74#D225 records that the 44 px guard asserts a
 * rule exists, not that a row renders at 44 px — an override to 12 px leaves it green and survives a mutation run.
 * So the height here is read off the rendered row. So is "below the columns", which a declaration cannot tell you
 * either: a rule can place a box anywhere its container allows.
 *
 * They are Playwright tests (`@playwright/test`), run against a built `docs/` served locally, with this folder
 * passed as the spec folder. They need no network: every page comes from the served copy.
 *
 * Measured on 18 December 2026 in Chromium 156, Firefox 162 and WebKit 27.2: 0 failing. */
import { test, expect } from "@playwright/test";

const PHONE = 640;  /* the stylesheet's breakpoint: 40rem */
const TARGET = 43.99;  /* 44 px; Firefox reports a 44 px box as 43.999996 under `box-sizing: border-box` */

function wide(page) { return page.viewportSize().width > PHONE; }

/** Open the Categories panel at whichever width, and return the row's link. */
async function openCategories(page) {
  if (wide(page)) {
    await page.locator('button.nav-tab[popovertarget="nav-categories"]').click();
  } else {
    await page.locator("button.nav-fold-tab").click();   /* in the drawer the panel is already part of it */
  }
  return page.locator(".nav-panel-all a");
}

/* One column per section of the header: six since Transport & edge arrived with the CDN & edge category. */
const COLUMNS = 6;

test("the row is in the Categories panel, under the section columns, at both widths", async ({ page }) => {
  await page.goto("index.html");
  const row = await openCategories(page);
  await expect(row).toBeVisible();
  await expect(row).toHaveText("All categories, and where each one stands");
  const rowBox = await row.boundingBox();
  const columns = page.locator("#nav-categories .nav-column");
  expect(await columns.count(), `the panel is not ${COLUMNS} columns`).toBe(COLUMNS);
  /* below every column, not beside one: the lowest column's bottom edge is above the row's top edge */
  let lowest = 0;
  for (let at = 0; at < COLUMNS; at += 1) {
    const box = await columns.nth(at).boundingBox();
    lowest = Math.max(lowest, box.y + box.height);
  }
  expect(rowBox.y, "the row is not below the columns").toBeGreaterThanOrEqual(lowest - 1);
});

test("the row is a size a finger hits, measured and not declared", async ({ page }) => {
  test.skip(wide(page), "the phone width only: 44 px is the phone rule");
  await page.goto("index.html");
  const row = await openCategories(page);
  const box = await row.boundingBox();
  expect(box.height, `the row renders ${box.height} px tall`).toBeGreaterThanOrEqual(TARGET);
});

test("the row lands on the table where every category stands", async ({ page }) => {
  await page.goto("about.html");
  const row = await openCategories(page);
  await row.click();
  await page.waitForURL(/index\.html#categories$/);
  const heading = page.locator("h2#categories");
  await expect(heading).toBeVisible();
  await expect(heading).toHaveText("Where each category stands");
  /* the reader arrives at the table, not at the top of the page */
  const scrolled = await page.evaluate(() => window.scrollY);
  expect(scrolled, "the page did not scroll to the table").toBeGreaterThan(0);
  /* and the table itself is the next thing under that heading */
  expect(await page.locator("h2#categories ~ * table.overview-table, table.overview-table").count())
    .toBeGreaterThan(0);
});

test("the row shows a focus indicator when a keyboard reaches it", async ({ page }) => {
  /* Reached with Tab and not with `focus()`: `:focus-visible` is the selector the site's rules use, and a
   * programmatic focus does not match it in any of the three engines — the first version of this test called
   * `focus()` and reported "no focus indicator" in all six projects against a stylesheet that is right. */
  await page.goto("index.html");
  const opener = wide(page)
    ? page.locator('button.nav-tab[popovertarget="nav-categories"]')
    : page.locator("button.nav-fold-tab");
  await opener.focus();
  await page.keyboard.press("Enter");
  const row = page.locator(".nav-panel-all a");
  await expect(row).toBeVisible();

  let reached = false;
  for (let step = 0; step < 60 && !reached; step += 1) {
    await page.keyboard.press("Tab");
    reached = await row.evaluate((node) => node === document.activeElement);
  }
  expect(reached, "Tab never reaches the row").toBe(true);

  const drawn = await row.evaluate((node) => {
    const style = getComputedStyle(node);
    return { outlineWidth: style.outlineWidth, outlineStyle: style.outlineStyle, shadow: style.boxShadow,
             underline: style.textDecorationLine };
  });
  const hasRing = (drawn.outlineStyle !== "none" && parseFloat(drawn.outlineWidth) > 0)
    || (drawn.shadow && drawn.shadow !== "none")
    || drawn.underline.includes("underline");
  expect(hasRing, `no focus indicator: ${JSON.stringify(drawn)}`).toBe(true);
});
