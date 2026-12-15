/* The site's one script (pq-roadmap-site-v2#D2): search on search.html, sorting, group filters and the "Filter rows"
 * box on status tables (pq-readability-hw-staking#D12).
 * It makes no network request, stores nothing, and writes text and attributes only.
 * It reads only the data-search, data-sort, data-filter, data-groups and data-filter-text (on a row's heading)
 * attributes the build writes, and the words typed in a box, never page text.
 * A chosen group is kept only in the address (#show-<group>), so a filtered view can be linked; typed words are kept
 * nowhere. Without it, every page still reads: the full search list shows and tables keep the server order. */
(function () {
  "use strict";

  function setUpSearch() {
    var list = document.getElementById("search-list");
    if (!list) { return; }
    var items = Array.prototype.slice.call(list.querySelectorAll("li[data-search]"));
    var label = document.createElement("label");
    label.setAttribute("for", "search-input");
    label.textContent = "Search the site";
    var input = document.createElement("input");
    input.type = "search";
    input.id = "search-input";
    input.setAttribute("autocomplete", "off");
    input.setAttribute("aria-controls", "search-list");
    var count = document.createElement("p");
    count.id = "search-count";
    count.setAttribute("aria-live", "polite");
    var box = document.createElement("div");
    box.className = "search-box";
    box.appendChild(label);
    box.appendChild(input);
    box.appendChild(count);
    list.parentNode.insertBefore(box, list);

    function filter() {
      var words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      items.forEach(function (item) {
        var haystack = item.getAttribute("data-search") || "";
        var match = words.every(function (word) { return haystack.indexOf(word) !== -1; });
        item.hidden = !match;
        if (match) { shown += 1; }
      });
      count.textContent = shown + " of " + items.length + " shown";
    }
    input.addEventListener("input", filter);
    filter();
  }

  function sortValue(row, column) {
    var cell = row.cells[column];
    return cell ? (cell.getAttribute("data-sort") || "") : "";
  }

  function sortRows(table, heading, column) {
    var body = table.tBodies[0];
    if (!body) { return; }
    var ascending = heading.getAttribute("aria-sort") !== "ascending";
    var rows = Array.prototype.slice.call(body.rows);
    var filled = rows.filter(function (row) { return sortValue(row, column) !== ""; });
    var empty = rows.filter(function (row) { return sortValue(row, column) === ""; });
    var numeric = filled.every(function (row) { return isFinite(Number(sortValue(row, column))); });
    filled.sort(function (a, b) {
      var x = sortValue(a, column), y = sortValue(b, column);
      var order = numeric ? Number(x) - Number(y) : (x < y ? -1 : (x > y ? 1 : 0));
      return ascending ? order : -order;
    });
    filled.concat(empty).forEach(function (row) { body.appendChild(row); });
    Array.prototype.forEach.call(table.querySelectorAll("th[data-sortable]"), function (other) {
      other.removeAttribute("aria-sort");
      var mark = other.querySelector(".sort-mark");
      if (mark) { mark.textContent = ""; }
    });
    heading.setAttribute("aria-sort", ascending ? "ascending" : "descending");
    heading.querySelector(".sort-mark").textContent = ascending ? " ▲ ascending" : " ▼ descending";
  }

  function setUpSorting() {
    Array.prototype.forEach.call(document.querySelectorAll("table.status-table"), function (table) {
      Array.prototype.forEach.call(table.querySelectorAll("thead th[data-sortable]"), function (heading) {
        var button = document.createElement("button");
        button.type = "button";
        button.className = "sort-button";
        while (heading.firstChild) { button.appendChild(heading.firstChild); }
        var mark = document.createElement("span");
        mark.className = "sort-mark";
        button.appendChild(mark);
        heading.appendChild(button);
        button.addEventListener("click", function () { sortRows(table, heading, heading.cellIndex); });
      });
    });
  }

  /* A row shows when it is in the chosen group and holds every typed word: the bar and the box filter together. */
  var tableViews = {};

  /* The typed words folded as the build folds data-filter-text (pq-readability-nav#D14, fold_for_filter in
   * category.py): accents, case and punctuation forgiven, so "mldsa", "ML DSA" and "ml-dsa" find ML-DSA. */
  function foldForFilter(text) {
    return text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, "");
  }

  /* A row's folded words with their spaces removed: a typed word may then span two of them ("mldsa", "ml dsa"). */
  function compactFilterText(row) {
    var heading = row.querySelector("th[scope=row]");
    return heading ? (heading.getAttribute("data-filter-text") || "").replace(/\s+/g, "") : "";
  }

  function tableView(table) {
    if (!tableViews[table.id]) {
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      tableViews[table.id] = { rows: rows, filterTexts: rows.map(compactFilterText), group: "", words: [], counts: [] };
    }
    return tableViews[table.id];
  }

  function refresh(view) {
    var shown = 0;
    view.rows.forEach(function (row, index) {
      var groups = (row.getAttribute("data-groups") || "").split(" ");
      var filterText = view.filterTexts[index];
      var match = (view.group === "" || groups.indexOf(view.group) !== -1) &&
        view.words.every(function (word) { return filterText.indexOf(word) !== -1; });
      row.hidden = !match;
      if (match) { shown += 1; }
    });
    view.counts.forEach(function (count) { count.textContent = shown + " of " + view.rows.length + " rows"; });
  }

  function setUpFilters() {
    Array.prototype.forEach.call(document.querySelectorAll("div.table-filter[data-filter-table]"), function (bar) {
      var table = document.getElementById(bar.getAttribute("data-filter-table"));
      if (!table || !table.tBodies[0]) { return; }
      var view = tableView(table);
      var buttons = Array.prototype.slice.call(bar.querySelectorAll("button[data-filter]"));
      view.counts.push(bar.querySelector(".table-filter-count"));

      function show(group, keepAddress) {
        view.group = group;
        buttons.forEach(function (button) {
          button.setAttribute("aria-pressed", button.getAttribute("data-filter") === group ? "true" : "false");
        });
        refresh(view);
        if (!keepAddress && window.history && window.history.replaceState) {
          window.history.replaceState(null, "", group === "" ? window.location.pathname : "#show-" + group);
        }
      }

      buttons.forEach(function (button) {
        button.addEventListener("click", function () { show(button.getAttribute("data-filter"), false); });
      });
      var wanted = window.location.hash.indexOf("#show-") === 0 ? window.location.hash.slice(6) : "";
      var known = buttons.some(function (button) { return button.getAttribute("data-filter") === wanted; });
      show(known ? wanted : "", true);
      bar.hidden = false;
    });
  }

  function setUpRowFilter() {
    Array.prototype.forEach.call(document.querySelectorAll("div.row-filter[data-row-filter-table]"), function (box) {
      var table = document.getElementById(box.getAttribute("data-row-filter-table"));
      var input = box.querySelector("input");
      if (!table || !table.tBodies[0] || !input) { return; }
      var view = tableView(table);
      view.counts.push(box.querySelector(".row-filter-count"));
      input.addEventListener("input", function () {
        view.words = foldForFilter(input.value).split(/\s+/).filter(Boolean);
        refresh(view);
      });
      refresh(view);
      box.hidden = false;
    });
  }

  setUpSearch();
  setUpSorting();
  setUpFilters();
  setUpRowFilter();
}());
