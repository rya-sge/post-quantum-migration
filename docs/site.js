/* The site's one script (pq-roadmap-site-v2#D2): search on search.html, sorting on status tables.
 * It makes no network request, stores nothing, and writes text and attributes only.
 * It reads only the data-search and data-sort attributes the build writes, never page text.
 * Without it, every page still reads: the full search list shows and tables keep the server order. */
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

  setUpSearch();
  setUpSorting();
}());
