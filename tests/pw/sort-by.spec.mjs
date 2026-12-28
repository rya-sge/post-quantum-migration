/* The "Sort by" control and the folded top-ten list, in a browser (pq-improvement-report#D13, #D31; log D453, D454).
 *
 * What the Python tests cannot see: that the control is revealed and reorders the rows, that "Last checked" puts
 * the newest `as_of` first, that the built order comes back, and that the top-ten fold opens under the table.
 */
import { test, expect } from "@playwright/test";

const PAGE = "chains.html";

async function rowOrder(page) {
  return page.evaluate(() => Array.from(document.querySelectorAll("#table-chains tbody tr"), (row) => ({
    id: row.id,
    checked: (row.querySelector("th[scope=row] .row-checked time") || {}).getAttribute?.("datetime") || "",
    name: row.querySelector("th[scope=row]").getAttribute("data-sort") || "",
  })));
}

test("Sort by reorders the rows and brings the built order back", async ({ page }) => {
  test.setTimeout(120_000);
  await page.goto(PAGE);
  const select = page.locator("#sort-by-chains");
  await expect(select).toBeVisible();
  const built = await rowOrder(page);

  await select.selectOption("checked");
  const byChecked = await rowOrder(page);
  const dates = byChecked.map((row) => row.checked);
  expect(dates).toEqual([...dates].sort().reverse());

  await select.selectOption("name");
  const names = (await rowOrder(page)).map((row) => row.name);
  expect(names).toEqual([...names].sort());

  await select.selectOption("rank");
  expect((await rowOrder(page)).map((row) => row.id)).toEqual(built.map((row) => row.id));
});

test("the top-ten list is a closed fold below the table that opens", async ({ page }) => {
  await page.goto(PAGE);
  const fold = page.locator("details.top-chains-fold");
  test.skip(await fold.count() === 0, "no rank file in this build");
  await expect(fold).not.toHaveAttribute("open", "");
  const below = await page.evaluate(() => {
    const table = document.querySelector("#table-chains").getBoundingClientRect();
    return document.querySelector("details.top-chains-fold").getBoundingClientRect().top >= table.bottom;
  });
  expect(below).toBe(true);
  await fold.locator("summary").click();
  await expect(fold.locator("ol.top-chains li")).toHaveCount(10);
});
