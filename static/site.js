/* The site's one script (pq-roadmap-site-v2#D2): search on search.html, the header's menus (pq-plan73#D59),
 * sorting, group filters and the "Filter rows" box on status tables (pq-readability-hw-staking#D12).
 * It makes no network request, stores nothing, and writes text and attributes only.
 * It reads only the data-search, data-sort, data-filter, data-groups, data-filter-text (on a row's heading or a list
 * item), data-filter-list, data-filter-item and data-filter-noun attributes the build writes, and the words typed in a
 * box, never page text; a marked list, such as the Glossary, gets the same "Filter" box (pq-plan73#D37). The
 * header's menus are native <details>: they open and close without this script, which adds only the keyboard
 * behaviour a menu bar is expected to have.
 * A chosen group is kept only in the address (#show-<group>), so a filtered view can be linked; typed words are kept
 * nowhere. It also opens the folds around the element the address names, so a link into a closed fold lands on its
 * target (pq-plan73#D27).
 * Without it, every page still reads: the full search list shows, tables keep the server order, and a fold holds its
 * content, open on demand. */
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

  /* An item shows when it is in the chosen group and holds every typed word: the bar and the box filter together.
   * A filter view is a status table's rows ("N of M rows") or the items of a data-filter-list ("N of M terms"),
   * the forgiving row filter generalised to any list (pq-plan73#D37). */
  var tableViews = {};

  /* The typed words folded as the build folds data-filter-text (pq-readability-nav#D14, fold_for_filter in
   * category.py): accents, case and punctuation forgiven, so "mldsa", "ML DSA" and "ml-dsa" find ML-DSA. */
  function foldForFilter(text) {
    return text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, "");
  }

  /* An item's folded words with their spaces removed: a typed word may then span two of them ("mldsa", "ml dsa").
   * Its argument keeps the name "row" that tests/test_timeline_72.py reads; it is the element carrying the words, a
   * table row's heading or a list item itself. */
  function compactFilterText(row) {
    return row ? (row.getAttribute("data-filter-text") || "").replace(/\s+/g, "") : "";
  }

  function rowHeading(row) {
    return row.querySelector("th[scope=row]");
  }

  function filterView(items, carriers, noun) {
    return { items: items, filterTexts: carriers.map(compactFilterText), noun: noun, group: "", words: [], counts: [] };
  }

  function tableView(table) {
    if (!tableViews[table.id]) {
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      tableViews[table.id] = filterView(rows, rows.map(rowHeading), "rows");
    }
    return tableViews[table.id];
  }

  function refresh(view) {
    var shown = 0;
    view.items.forEach(function (item, index) {
      var groups = (item.getAttribute("data-groups") || "").split(" ");
      var filterText = view.filterTexts[index];
      var match = (view.group === "" || groups.indexOf(view.group) !== -1) &&
        view.words.every(function (word) { return filterText.indexOf(word) !== -1; });
      item.hidden = !match;
      if (match) { shown += 1; }
    });
    view.counts.forEach(function (count) { count.textContent = shown + " of " + view.items.length + " " + view.noun; });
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

  /* The box filters its view as words are typed; its count line is announced. */
  function wireFilterBox(box, input, view) {
    view.counts.push(box.querySelector(".row-filter-count"));
    input.addEventListener("input", function () {
      view.words = foldForFilter(input.value).split(/\s+/).filter(Boolean);
      refresh(view);
    });
    refresh(view);
    box.hidden = false;
  }

  function setUpRowFilter() {
    Array.prototype.forEach.call(document.querySelectorAll("div.row-filter[data-row-filter-table]"), function (box) {
      var table = document.getElementById(box.getAttribute("data-row-filter-table"));
      var input = box.querySelector("input");
      if (!table || !table.tBodies[0] || !input) { return; }
      wireFilterBox(box, input, tableView(table));
    });
  }

  function textElement(tag, className, words) {
    var element = document.createElement(tag);
    element.className = className;
    element.textContent = words;
    return element;
  }

  /* The same box for a list the build marks data-filter-list, made here so that it is absent without the script. */
  function listFilterBox(list, noun) {
    var boxId = "filter-" + list.id;
    var box = textElement("div", "row-filter", "");
    var label = textElement("label", "", "Filter " + noun);
    label.setAttribute("for", boxId);
    var input = document.createElement("input");
    input.type = "search";
    input.id = boxId;
    input.setAttribute("autocomplete", "off");
    input.setAttribute("aria-describedby", boxId + "-hint");
    input.setAttribute("aria-controls", list.id);
    var hint = textElement("p", "row-filter-hint", "Shows the " + noun + " whose name or short definition holds every word typed.");
    hint.id = boxId + "-hint";
    var count = textElement("p", "row-filter-count", "");
    count.setAttribute("aria-live", "polite");
    [label, input, hint, count].forEach(function (part) { box.appendChild(part); });
    list.parentNode.insertBefore(box, list);
    return box;
  }

  function setUpListFilters() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-filter-list][id]"), function (list) {
      var items = Array.prototype.slice.call(list.querySelectorAll("[data-filter-item]"));
      if (!items.length) { return; }
      var noun = list.getAttribute("data-filter-noun") || "items";
      var box = listFilterBox(list, noun);
      wireFilterBox(box, box.querySelector("input"), filterView(items, items, noun));
    });
  }

  /* A link into a closed fold: open every <details> around the element the address names, then scroll to it
   * (pq-plan73#D27). Without this the browser stops at the fold's summary and the reader sees nothing move; the
   * content is in the page either way. A hash naming a <details> itself opens that one. */
  function openFoldsAroundTheTarget() {
    var hash = window.location.hash;
    if (hash.length < 2) { return; }
    var wanted;
    try {
      wanted = decodeURIComponent(hash.slice(1));
    } catch (error) {
      return;  /* a hash that is not valid percent-encoding */
    }
    var target = document.getElementById(wanted);
    if (!target) { return; }
    var folds = [];
    for (var node = target; node; node = node.parentElement) {
      if (node.tagName === "DETAILS" && !node.open) { folds.push(node); }
    }
    if (!folds.length) { return; }
    folds.forEach(function (fold) { fold.open = true; });
    target.scrollIntoView();
  }

  /* T13, the header's menus (pq-plan73#D59-D61): the W3C APG disclosure-navigation behaviour on native <details>.
   * The tabs open, close and read without it; these lines only add what a keyboard reader expects of a menu bar:
   * opening one closes the others, Escape closes the open one (then the phone "Menu") and gives focus back to its
   * tab, a click outside closes every one, and moving focus out of a menu closes it.
   * The exception is finding F1 of menu-library-test.md: focus moving to another tab's summary leaves this menu
   * open. An open panel sits in the page flow (log D150), so closing it on that blur moved the bar under the
   * pointer and the click for the next tab landed on nothing. */
  function setUpNavMenus() {
    var nav = document.querySelector(".site-nav");
    if (!nav) { return; }
    var menus = Array.prototype.slice.call(nav.querySelectorAll("details.nav-menu"));
    var tabs = menus.map(function (menu) { return menu.querySelector("summary"); });
    var phoneMenu = nav.querySelector("details.nav-fold");

    menus.forEach(function (menu) {
      menu.addEventListener("toggle", function () {
        if (!menu.open) { return; }
        menus.forEach(function (other) { if (other !== menu) { other.open = false; } });
      });
      menu.addEventListener("focusout", function (event) {
        var taking = event.relatedTarget;
        if (!menu.open || !taking || menu.contains(taking) || tabs.indexOf(taking) !== -1) { return; }
        menu.open = false;
      });
    });

    nav.addEventListener("keydown", function (event) {
      if (event.key !== "Escape") { return; }
      var open = menus.filter(function (menu) { return menu.open; })[0];
      var closing = open || (phoneMenu && phoneMenu.open ? phoneMenu : null);
      if (!closing) { return; }
      closing.open = false;
      closing.querySelector("summary").focus();
    });

    document.addEventListener("click", function (event) {
      if (nav.contains(event.target)) { return; }
      menus.forEach(function (menu) { menu.open = false; });
    });
  }

  setUpSearch();
  setUpNavMenus();
  setUpSorting();
  setUpFilters();
  setUpRowFilter();
  setUpListFilters();
  openFoldsAroundTheTarget();
}());
