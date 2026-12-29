/* The level filters fold on phones (pq-improvement-report#D37; log D463), in a browser.
 *
 * What the Python tests cannot see: that the fold is closed below 40rem and open above it, that the first chain row
 * then starts within two phone screens, and that a level button inside the fold still filters the table.
 */
import { test, expect } from "@playwright/test";

const PAGE = "chains.html";
const PHONE_MAX = 640; // 40rem at the default 16 px

async function firstRowTop(page) {
  return page.evaluate(() => {
    const row = document.querySelector("#table-chains tbody tr");
    return Math.round(row.getBoundingClientRect().top + window.scrollY);
  });
}

test("on a phone the level groups are folded and the first row starts within two screens", async ({ page }) => {
  const viewport = page.viewportSize();
  test.skip(viewport.width > PHONE_MAX, "a phone width only");
  await page.goto(PAGE);
  const fold = page.locator("details.level-filters");
  await expect(fold).not.toHaveAttribute("open", "");
  await expect(fold.locator("summary")).toBeVisible();
  await expect(page.locator(".table-filter [role=group]").first()).toBeVisible(); // "Show only" stays in view
  const top = await firstRowTop(page);
  console.log(`first chain row at ${viewport.width} px: ${top} px (limit ${2 * viewport.height})`);
  expect(top).toBeLessThanOrEqual(2 * viewport.height);
});

test("above a phone width the level groups show as before, with no summary", async ({ page }) => {
  const viewport = page.viewportSize();
  test.skip(viewport.width <= PHONE_MAX, "wider than a phone only");
  await page.goto(PAGE);
  const fold = page.locator("details.level-filters");
  await expect(fold).toHaveAttribute("open", "");
  await expect(fold.locator("summary")).toBeHidden();
  await expect(fold.locator(".level-filter").first()).toBeVisible();
  console.log(`first chain row at ${viewport.width} px: ${await firstRowTop(page)} px`);
});

test("a level button inside the fold still filters the rows", async ({ page }) => {
  await page.goto(PAGE);
  const fold = page.locator("details.level-filters");
  if (!(await fold.evaluate((element) => element.open))) {
    await fold.locator("summary").click();
  }
  const button = fold.locator("button[data-filter='level-accounts-production']");
  await button.click();
  await expect(button).toHaveAttribute("aria-pressed", "true");
  const label = (await button.innerText()).match(/\((\d+)\)/);
  const visible = await page.evaluate(() =>
    Array.from(document.querySelectorAll("#table-chains tbody tr")).filter((row) => !row.hidden).length);
  expect(visible).toBe(Number(label[1]));
  // On a phone the bar's own count is hidden, so the "Filter rows" count must say the same.
  await expect(page.locator(".row-filter-count")).toHaveText(new RegExp(`^${visible} of `));
});

test("an address naming a level group opens the fold on a phone", async ({ page }) => {
  test.skip(page.viewportSize().width > PHONE_MAX, "a phone width only");
  await page.goto(`${PAGE}#show-level-accounts-production`);
  await expect(page.locator("details.level-filters")).toHaveAttribute("open", "");
});
