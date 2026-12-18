/* The site's one script (pq-roadmap-site-v2#D2): search on search.html, the header's search field (pq-plan74#D228),
 * sorting, group filters and the "Filter rows" box on status tables (pq-readability-hw-staking#D12).
 * It makes no network request, stores nothing, and writes text and attributes only.
 * It reads the data-search-name, data-search-aliases, data-search-text, data-search-type, data-sort, data-filter,
 * data-groups, data-filter-text (on a row's heading or a list item), data-filter-list, data-filter-item,
 * data-filter-noun and data-filter-table (on the overview figure, whose segments filter that table, log D241)
 * attributes the build writes, and the words typed in a box; of page text it reads only the search
 * list's own items, to mark the matched letters in the name and snippet it shows (pq-plan73#D65). A marked list, such
 * as the Glossary, gets the same "Filter" box (pq-plan73#D37). The header's menus are native <details> and the phone
 * drawer is a native popover (log D212): they open and close without this script, which adds only the keyboard
 * behaviour a menu bar is expected to have.
 * A chosen group is kept only in the address (#show-<group>), so a filtered view can be linked, and a search the same
 * way (#q=<words>, #D67): typed words stay in the address bar only, reaching no server and no log. It also opens the
 * folds around the element the address names, so a link into a closed fold lands on its target (pq-plan73#D27).
 * Without it, every page still reads: the full search list shows, tables keep the server order, and a fold holds its
 * content, open on demand. */
(function () {
  "use strict";

  /* ---- The Search page (pq-plan73#D65-D68, #D78) -------------------------------------------------------------
   * Ranked search over the list search.py writes: four ranks, best first, and a typo forgiven only when nothing
   * matches exactly, as variant A2 of the Docker test decided (#D78). What is matched is what the page shows, so
   * every result can show the reader where it matched; an alias is matched and never printed (#M6). */

  var SHORT_QUERY_WORD = 3;      // a word this long or shorter matches a whole word only, so "qrl" is not every "qr"
  var FORGIVEN_WORD_LENGTH = 4;  // a shorter word is never forgiven a typo (#D78)
  var MARKED_RESULTS = 50;       // how many results have their matched letters marked
  var ADDRESS_REWRITE_MS = 300;  // at most one address rewrite per this: WebKit refuses past 100 in 10 seconds (#D78)
  var ALIAS_SEPARATOR = "|";     // between the folded aliases of data-search-aliases, as search.py joins them

  function startsWith(words, start) {
    return words.lastIndexOf(start, 0) === 0;
  }

  /* Punctuation joining two letters, as in "post-quantum" and "CRYSTALS-Dilithium"; a digit on either side keeps the
   * parts together, so "2.13.0" and "ML-DSA-65" stay one word. */
  var JOINED_LETTERS = /([A-Za-z])(?:[^\w\s]|_)+([A-Za-z])/g;

  /* A typed query read as search.py writes the page's own fields (`searchable` there): folded by foldForFilter, with
   * punctuation between two letters read as a word break as well. The pass repeats because each replacement eats the
   * letter the next one needs. */
  function searchableWords(typed) {
    var broken = typed, before;
    do { before = broken; broken = broken.replace(JOINED_LETTERS, "$1 $2"); } while (broken !== before);
    return foldForFilter(broken);
  }

  /* Folded words with their spaces taken out, as the row filters compare them (#D181): "ML DSA" and "ML-DSA" both
   * become "mldsa", so a typed "mldsa" reaches either. */
  function compactWords(folded) {
    return folded.replace(/\s+/g, "");
  }

  function foldedWords(folded) {
    return folded.split(/\s+/).filter(Boolean);
  }

  /* One letter wrong: Damerau-Levenshtein distance of 1 or less, two letters swapped counting as one (#D68). */
  function withinOneEdit(typed, term) {
    var lengths = typed.length - term.length;
    if (lengths > 1 || lengths < -1) { return false; }
    var at = 0, into = 0, edits = 0;
    while (at < typed.length && into < term.length) {
      if (typed.charAt(at) === term.charAt(into)) { at += 1; into += 1; continue; }
      edits += 1;
      if (edits > 1) { return false; }
      if (lengths > 0) { at += 1; }
      else if (lengths < 0) { into += 1; }
      else if (typed.charAt(at) === term.charAt(into + 1) && typed.charAt(at + 1) === term.charAt(into)) { at += 2; into += 2; }
      else { at += 1; into += 1; }
    }
    return edits + (typed.length - at) + (term.length - into) <= 1;
  }

  /* An inverted index: every term to the items holding it. A term is a folded word, or two adjacent words joined, so
   * that a typed "mldsa" reaches an item whose words are "ml" and "dsa". */
  function termIndex() {
    return { holdersOf: Object.create(null), sortedTerms: [] };
  }

  function termsOf(folded) {
    var words = foldedWords(folded);
    var terms = words.slice();
    for (var at = 0; at + 1 < words.length; at += 1) { terms.push(words[at] + words[at + 1]); }
    return terms;
  }

  function indexTerms(index, terms, itemAt) {
    terms.forEach(function (term) {
      var holders = index.holdersOf[term];
      if (!holders) { index.holdersOf[term] = [itemAt]; }
      else if (holders[holders.length - 1] !== itemAt) { holders.push(itemAt); }
    });
  }

  function sealIndex(index) {
    index.sortedTerms = Object.keys(index.holdersOf).sort();
    return index;
  }

  function firstTermFrom(index, start) {
    var low = 0, high = index.sortedTerms.length;
    while (low < high) {
      var middle = Math.floor((low + high) / 2);
      if (index.sortedTerms[middle] < start) { low = middle + 1; } else { high = middle; }
    }
    return low;
  }

  /* The items a typed word reaches: a short word must be a whole term, a longer one may start one, never sit inside
   * it, so "gram" no longer finds "program" (#D78, variant A2). */
  function itemsHoldingWord(index, word) {
    if (word.length <= SHORT_QUERY_WORD) { return index.holdersOf[word] || []; }
    var holders = [];
    for (var at = firstTermFrom(index, word); at < index.sortedTerms.length; at += 1) {
      if (!startsWith(index.sortedTerms[at], word)) { break; }
      holders = holders.concat(index.holdersOf[index.sortedTerms[at]]);
    }
    return holders;
  }

  /* The same, one letter forgiven; a word under FORGIVEN_WORD_LENGTH still has to match as it was typed (#D78). */
  function itemsNearWord(index, word) {
    if (word.length < FORGIVEN_WORD_LENGTH) { return itemsHoldingWord(index, word); }
    var holders = [];
    index.sortedTerms.forEach(function (term) {
      if (withinOneEdit(word, term)) { holders = holders.concat(index.holdersOf[term]); }
    });
    return holders;
  }

  function itemsReachedByEveryWord(page, index, words, itemsForWord) {
    var reached = page.wordsReaching;
    for (var at = 0; at < reached.length; at += 1) { reached[at] = 0; }
    words.forEach(function (word, position) {
      itemsForWord(index, word).forEach(function (itemAt) {
        if (reached[itemAt] === position) { reached[itemAt] = position + 1; }
      });
    });
    var matched = [];
    for (var item = 0; item < reached.length; item += 1) {
      if (reached[item] === words.length) { matched.push(item); }
    }
    return matched;
  }

  /* "mldsa", "ML-DSA" and "ML DSA" are one query (#D181), so a query of several words is tried as those words and as
   * the single word they make with their spaces taken out. */
  function itemsReachedByQuery(page, index, query, itemsForWord) {
    var matched = itemsReachedByEveryWord(page, index, query.words, itemsForWord);
    return query.words.length < 2 ? matched : matched.concat(itemsForWord(index, query.compact));
  }

  function itemsNamed(page, named) {
    var matched = [];
    page.entries.forEach(function (entry, at) {
      if (named(entry.name) || entry.aliases.some(named)) { matched.push(at); }
    });
    return matched;
  }

  /* The ranks of #D65, best first: the whole query as a name or an alias, a name or alias starting with it, every
   * word in a name or alias, every word anywhere. Within a rank the page's own order decides, which puts a project
   * before a timeline event. */
  var SEARCH_RANKS = [
    function (page, query) { return itemsNamed(page, function (name) { return name === query.compact; }); },
    function (page, query) { return itemsNamed(page, function (name) { return startsWith(name, query.compact); }); },
    function (page, query) { return itemsReachedByQuery(page, page.nameIndex, query, itemsHoldingWord); },
    function (page, query) { return itemsReachedByQuery(page, page.wholeIndex, query, itemsHoldingWord); }
  ];

  /* The same three ranks with one letter forgiven, tried only when every rank above found nothing (#D78). The whole
   * name comes first so that "suii" puts Sui above "Slush (Sui)". The words are not joined here as they are above:
   * forgiving a letter in a word the reader never joined turns "x layer" into every "layer". */
  var FORGIVING_RANKS = [
    function (page, query) {
      if (query.compact.length < FORGIVEN_WORD_LENGTH) { return []; }
      return itemsNamed(page, function (name) { return withinOneEdit(query.compact, name); });
    },
    function (page, query) { return itemsReachedByEveryWord(page, page.nameIndex, query.words, itemsNearWord); },
    function (page, query) { return itemsReachedByEveryWord(page, page.wholeIndex, query.words, itemsNearWord); }
  ];

  function itemsAtTheirBestRank(page, query, ranks) {
    var bestRank = Object.create(null);
    var found = [];
    ranks.forEach(function (itemsAtRank, rank) {
      itemsAtRank(page, query).forEach(function (itemAt) {
        if (!(itemAt in bestRank)) { bestRank[itemAt] = rank; found.push(itemAt); }
      });
    });
    found.sort(function (one, other) {
      return (bestRank[one] - bestRank[other]) ||
        (page.entries[one].typeRank - page.entries[other].typeRank) || (one - other);
    });
    return found;
  }

  function rankedItems(page, query) {
    var found = itemsAtTheirBestRank(page, query, SEARCH_RANKS);
    return found.length ? found : itemsAtTheirBestRank(page, query, FORGIVING_RANKS);
  }

  /* ---- What the reader sees ---------------------------------------------------------------------------------- */

  /* The shown text folded letter by letter, keeping where each folded letter sits in it and whether a word began
   * there, so that a match found in the folded text can be marked in the text on the page. */
  function foldedForMarking(shown) {
    var folded = "", places = [], wordStarts = [], beginning = true;
    for (var at = 0; at < shown.length; at += 1) {
      var piece = foldForFilter(shown.charAt(at));
      if (!piece) {
        /* Punctuation: a word begins after it when it joins two letters, as the fields are written (#D65). */
        if (/[A-Za-z]/.test(shown.charAt(at - 1)) && /[A-Za-z]/.test(shown.charAt(at + 1))) { beginning = true; }
        continue;
      }
      if (!piece.replace(/\s+/g, "")) { beginning = true; continue; }
      for (var letter = 0; letter < piece.length; letter += 1) {
        folded += piece.charAt(letter);
        places.push(at);
        wordStarts.push(beginning);
        beginning = false;
      }
    }
    return { folded: folded, places: places, wordStarts: wordStarts };
  }

  /* Where a typed word begins a word of the shown text: the letters to mark. A name the query only starts, as "sol"
   * starts "Solana", is marked too, since starting the name is why that result is there at all. */
  function placesOfWord(marking, word) {
    var ranges = [];
    for (var at = 0; at + word.length <= marking.folded.length; at += 1) {
      if (!marking.wordStarts[at] || marking.folded.substr(at, word.length) !== word) { continue; }
      ranges.push([marking.places[at], marking.places[at + word.length - 1] + 1]);
    }
    return ranges;
  }

  function mergedRanges(ranges) {
    var merged = [];
    ranges.sort(function (one, other) { return one[0] - other[0]; }).forEach(function (range) {
      var last = merged[merged.length - 1];
      if (last && range[0] <= last[1]) { last[1] = Math.max(last[1], range[1]); } else { merged.push(range.slice()); }
    });
    return merged;
  }

  /* The text put back with <mark> around each matched stretch; no range puts the plain text back. */
  function markInto(element, shown, ranges) {
    while (element.firstChild) { element.removeChild(element.firstChild); }
    var at = 0;
    ranges.forEach(function (range) {
      if (range[0] > at) { element.appendChild(document.createTextNode(shown.slice(at, range[0]))); }
      var mark = document.createElement("mark");
      mark.textContent = shown.slice(range[0], range[1]);
      element.appendChild(mark);
      at = range[1];
    });
    if (at < shown.length) { element.appendChild(document.createTextNode(shown.slice(at))); }
  }

  function markEntry(entry, words) {
    [[entry.link, entry.nameShown, entry.nameMarking], [entry.snippet, entry.snippetShown, entry.snippetMarking]]
      .forEach(function (part) {
        if (!part[0]) { return; }
        var ranges = [];
        words.forEach(function (word) { ranges = ranges.concat(placesOfWord(part[2], word)); });
        markInto(part[0], part[1], mergedRanges(ranges));
      });
  }

  function markResults(page, query, shown) {
    page.markedItems.forEach(function (itemAt) { markEntry(page.entries[itemAt], []); });
    page.markedItems = shown.slice(0, MARKED_RESULTS);
    page.markedItems.forEach(function (itemAt) { markEntry(page.entries[itemAt], query.words); });
  }

  /* The results shown in their ranked order, everything else hidden: an empty query hides the whole list and leaves
   * the guide to speak (#D65). The items are moved only while a search is on, so opening the page moves nothing. */
  function orderResults(page, shown) {
    var inOrder = {};
    shown.forEach(function (itemAt) { inOrder[itemAt] = true; });
    page.entries.forEach(function (entry, at) { entry.element.hidden = !inOrder[at]; });
    if (!page.searching && !page.reordered) { return; }
    page.reordered = page.searching;
    var ordered = document.createDocumentFragment();
    shown.forEach(function (itemAt) { ordered.appendChild(page.entries[itemAt].element); });
    page.entries.forEach(function (entry, at) { if (!inOrder[at]) { ordered.appendChild(entry.element); } });
    page.list.appendChild(ordered);
  }

  function renderTypeFilter(page, matched) {
    var counted = {};
    matched.forEach(function (itemAt) {
      var type = page.entries[itemAt].type;
      counted[type] = (counted[type] || 0) + 1;
    });
    page.typeButtons.forEach(function (button) {
      var type = button.getAttribute("data-search-type");
      var count = type === "" ? matched.length : (counted[type] || 0);
      button.lastChild.textContent = " (" + count + ")";
      button.setAttribute("aria-pressed", type === page.chosenType ? "true" : "false");
    });
    page.types.hidden = !page.searching;
  }

  function announceResults(page, results) {
    if (!page.searching) { page.count.textContent = ""; return; }
    var inType = page.chosenType === "" ? "" : " in " + page.chosenType;
    page.count.textContent = (results ? results + (results === 1 ? " result" : " results") : "No result") + inType;
  }

  function refreshSearch(page) {
    var typed = searchableWords(page.input.value);
    var query = { words: foldedWords(typed), compact: compactWords(typed) };
    page.searching = query.words.length !== 0;
    var matched = page.searching ? rankedItems(indexSearchList(page), query) : [];
    var shown = page.chosenType === "" ? matched
      : matched.filter(function (itemAt) { return page.entries[itemAt].type === page.chosenType; });
    orderResults(page, shown);
    markResults(page, query, shown);
    renderTypeFilter(page, matched);
    announceResults(page, shown.length);
    page.guide.hidden = page.searching;
    page.nothingFound.hidden = !(page.searching && matched.length === 0);
  }

  /* ---- The words in the address (#D67) ------------------------------------------------------------------------ */

  function wordsInAddress() {
    var hash = window.location.hash;
    if (!startsWith(hash, "#q=")) { return ""; }
    try { return decodeURIComponent(hash.slice(3).replace(/\+/g, " ")); } catch (unreadable) { return ""; }
  }

  /* The words are written to the address and nowhere else, so a search can be linked. WebKit refuses more than 100
   * rewrites in 10 seconds, so one lands at a time and the newest words always arrive last (finding F2 of #D78). */
  function writeAddress(page) {
    page.addressWrittenAt = Date.now();
    var words = page.input.value.trim();
    try {
      window.history.replaceState(null, "", words ? "#q=" + encodeURIComponent(words) : window.location.pathname);
    } catch (refused) { page.addressRefusals += 1; }
  }

  function keepWordsInAddress(page) {
    if (!(window.history && window.history.replaceState) || page.addressDue) { return; }
    var wait = Math.max(0, ADDRESS_REWRITE_MS - (Date.now() - page.addressWrittenAt));
    page.addressDue = window.setTimeout(function () {
      page.addressDue = 0;
      writeAddress(page);
    }, wait);
  }

  /* ---- The box, the type filter and the two notices, all built here so none shows without the script ----------- */

  function searchBox(page, list) {
    var label = textElement("label", "", "Search the site");
    label.setAttribute("for", "search-input");
    page.input = document.createElement("input");
    page.input.type = "search";
    page.input.id = "search-input";
    page.input.setAttribute("autocomplete", "off");
    page.input.setAttribute("aria-controls", "search-list");
    page.count = textElement("p", "", "");
    page.count.id = "search-count";
    page.count.setAttribute("aria-live", "polite");
    var box = textElement("div", "search-box", "");
    [label, page.input, page.count].forEach(function (part) { box.appendChild(part); });
    list.parentNode.insertBefore(box, list);
    return box;
  }

  function typeFilter(page, box) {
    page.types = textElement("div", "search-types", "");
    page.types.hidden = true;
    page.types.appendChild(textElement("p", "search-types-label", "Show only"));
    var group = textElement("div", "", "");
    group.setAttribute("role", "group");
    group.setAttribute("aria-label", "Show one kind of result");
    page.typeButtons = ["All"].concat(page.typeWords).map(function (word, at) {
      var button = document.createElement("button");
      button.type = "button";
      button.setAttribute("data-search-type", at === 0 ? "" : word);
      button.appendChild(document.createTextNode(word));
      button.appendChild(document.createTextNode(" (0)"));
      button.addEventListener("click", function () {
        page.chosenType = button.getAttribute("data-search-type");
        refreshSearch(page);
      });
      group.appendChild(button);
      return button;
    });
    page.types.appendChild(group);
    box.appendChild(page.types);
  }

  function searchNotices(page, list, items) {
    page.guide = textElement("p", "muted search-guide", "Type a name or a word to search the " + items +
      " items on this page: a project, a guidance item, an algorithm, a term, a lesson, a node upgrade, a gap or a " +
      "timeline event.");
    page.nothingFound = textElement("p", "notice search-nothing", "Nothing here matches those words. ");
    page.nothingFound.hidden = true;
    var gaps = document.createElement("a");
    gaps.href = list.getAttribute("data-gaps-page") || "gaps.html";
    gaps.textContent = "Not covered yet? See the Gaps page";
    page.nothingFound.appendChild(gaps);
    page.nothingFound.appendChild(document.createTextNode("."));
    list.parentNode.insertBefore(page.guide, list);
    list.parentNode.insertBefore(page.nothingFound, list);
  }

  /* Built when the first word is typed, not at page load, so that opening the page costs nothing. */
  function indexSearchList(page) {
    if (page.nameIndex) { return page; }
    page.nameIndex = termIndex();
    page.wholeIndex = termIndex();
    page.entries.forEach(function (entry, at) {
      var named = termsOf(entry.element.getAttribute("data-search-name") || "");
      entry.aliasWords.forEach(function (alias) { named = named.concat(termsOf(alias)); });
      indexTerms(page.nameIndex, named, at);
      indexTerms(page.wholeIndex, named.concat(termsOf(entry.element.getAttribute("data-search-text") || "")), at);
    });
    sealIndex(page.nameIndex);
    sealIndex(page.wholeIndex);
    return page;
  }

  function searchEntry(page, item) {
    var link = item.querySelector("a");
    var snippet = item.querySelector(".search-snippet");
    var type = item.getAttribute("data-search-type") || "";
    var aliasWords = (item.getAttribute("data-search-aliases") || "").split(ALIAS_SEPARATOR).filter(Boolean);
    if (page.typeWords.indexOf(type) === -1) { page.typeWords.push(type); }
    return {
      element: item, link: link, snippet: snippet,
      name: compactWords(item.getAttribute("data-search-name") || ""),
      aliases: aliasWords.map(compactWords), aliasWords: aliasWords,
      type: type, typeRank: page.typeWords.indexOf(type),
      nameShown: link ? link.textContent : "",
      snippetShown: snippet ? snippet.textContent : "",
      nameMarking: foldedForMarking(link ? link.textContent : ""),
      snippetMarking: foldedForMarking(snippet ? snippet.textContent : "")
    };
  }

  function setUpSearch() {
    var list = document.getElementById("search-list");
    if (!list) { return; }
    var items = Array.prototype.slice.call(list.querySelectorAll("li[data-search-name]"));
    var page = {
      list: list, entries: [], typeWords: [], wordsReaching: items.map(function () { return 0; }),
      markedItems: [], chosenType: "", searching: false, reordered: false, nameIndex: null, wholeIndex: null,
      addressWrittenAt: 0, addressDue: 0, addressRefusals: 0
    };
    page.entries = items.map(function (item) { return searchEntry(page, item); });
    var box = searchBox(page, list);
    typeFilter(page, box);
    searchNotices(page, list, items.length);

    function readAddress() {
      page.input.value = wordsInAddress();
      page.chosenType = "";
      refreshSearch(page);
    }
    page.input.addEventListener("input", function () {
      refreshSearch(page);
      keepWordsInAddress(page);
    });
    window.addEventListener("popstate", readAddress);
    window.addEventListener("hashchange", readAddress);
    readAddress();
  }

  /* ---- The header's search field (pq-plan74#D228, #D229, #D230) -----------------------------------------------------
   * The field is in the header of every page, and the Search page is where it goes. Enter puts the typed words in
   * the fragment of that page's address (`search.html#q=canton`), which `setUpSearch` above already reads, on load
   * and on every `hashchange`. The fragment is never sent in a request, so the words reach no host and no log,
   * which is what the Privacy page promises; a `<form>` would send them in the query string and would need
   * `form-action 'self'` in the policy (#D229).
   *
   * Three things here that the browser does not do and that are not a copy of something it does:
   *  - a field whose Enter goes to a fragment: no form can write one, so there is no primitive to leave it to;
   *  - "/" putting the cursor in the field, which is the person's request (#D230);
   *  - focus landing in the field when the phone's icon opens it. `autofocus` is the primitive for that, and it
   *    cannot be used: the same element is laid out in the flow from the breakpoint up, where `autofocus` takes the
   *    focus on every page load -- measured in Chromium, Firefox and WebKit, all three, and reported with the task.
   *
   * Opening the field is left to the icon's own click, so nothing here calls a popover method or reads a popover
   * state: #D207's rule that the script works no part of the header by hand still holds. */

  /* Whether the reader is typing somewhere else, in which case "/" is a letter and not a shortcut. */
  function typingInAField(node) {
    if (!node) { return false; }
    var tag = node.tagName;
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || node.isContentEditable === true;
  }

  /* The field, opened first where it is a closed popover. Whether it is drawn is asked of the page and not of the
   * width: at phone width the field waits behind its icon, and from the breakpoint up the same element is in the
   * flow, where opening it would lift it out of the brand line and into the top layer.
   *
   * Opening it is the icon's own click, not a method call on the popover: the icon is its invoker, so a click there
   * is the path a tap already takes and the browser does the opening. The cursor then arrives through the `toggle`
   * listener below, the one step the browser has no primitive for. */
  function focusHeaderSearch(input, box, tab) {
    if (box && tab && window.getComputedStyle(box).display === "none") {
      tab.click();
      return;
    }
    input.focus();
    input.select();
  }

  function setUpHeaderSearch() {
    var input = document.getElementById("header-search-input");
    if (!input) { return; }
    var box = document.getElementById("header-search");
    var tab = document.querySelector("[popovertarget=\"header-search\"]");
    var searchPage = input.getAttribute("data-search-page") || "search.html";

    input.addEventListener("keydown", function (event) {
      if (event.key !== "Enter" || event.altKey || event.ctrlKey || event.metaKey) { return; }
      event.preventDefault();
      var words = input.value.trim();
      /* On the Search page itself this changes the fragment alone, so the browser fires `hashchange` and the page
       * searches without reloading; anywhere else it is a plain navigation to that page. */
      window.location.href = searchPage + (words ? "#q=" + encodeURIComponent(words) : "");
    });

    if (box) {
      box.addEventListener("toggle", function (event) {
        if (event.newState === "open") { input.focus(); }
      });
    }

    document.addEventListener("keydown", function (event) {
      /* No modifier check for Shift: on a layout where "/" needs it, `event.key` is still "/" and the reader meant
       * the shortcut. The other three are checked, so a browser or system shortcut keeps its key. */
      if (event.key !== "/" || event.altKey || event.ctrlKey || event.metaKey) { return; }
      if (typingInAField(event.target) || event.defaultPrevented) { return; }
      event.preventDefault();
      focusHeaderSearch(input, box, tab);
    });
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

  /* A chart segment's number, written by the build as a span of plain words, becomes a button over the same table
   * (log D241). The words are the button's label, so the control never depends on the segment's colour, and a reader
   * without this script keeps the words as text with no control to miss.
   * This runs from setUpFilters, so a segment becomes a control only on a page whose table has a filter bar: the
   * bar's "All" is the way back, and a chart control with no way back would strand the reader in a filtered view. */
  function chartButtons(tableId) {
    var figure = document.querySelector("figure[data-filter-table='" + tableId + "']");
    if (!figure) { return []; }
    return Array.prototype.slice.call(figure.querySelectorAll("span.chart-count[data-filter]")).map(function (span) {
      var button = document.createElement("button");
      button.type = "button";
      button.className = "chart-count";
      button.setAttribute("data-filter", span.getAttribute("data-filter"));
      button.setAttribute("aria-pressed", "false");
      button.setAttribute("aria-controls", tableId);
      button.textContent = span.textContent;
      span.parentNode.replaceChild(button, span);
      return button;
    });
  }

  function setUpFilters() {
    Array.prototype.forEach.call(document.querySelectorAll("div.table-filter[data-filter-table]"), function (bar) {
      var tableId = bar.getAttribute("data-filter-table");
      var table = document.getElementById(tableId);
      if (!table || !table.tBodies[0]) { return; }
      var view = tableView(table);
      var buttons = Array.prototype.slice.call(bar.querySelectorAll("button[data-filter]"))
        .concat(chartButtons(tableId));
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

  /* T13, the header's menus: there is no code here any more, and that is the point.
   * The section panels are native popovers (pq-plan74#D207) and the phone drawer is one too (log D212), so the
   * browser opens one panel, closes the others, closes the open one on Escape, closes on a click outside, gives
   * focus back to the control that opened it, and closes the inner panel before the drawer that holds it. Those
   * six behaviours were written by hand here until this plan. They are deleted rather than kept beside the
   * primitive, because a hand-written copy of a browser behaviour is a second answer that can disagree with it.
   * Anything added back here should first be shown to be missing in Chromium, Firefox and WebKit. */

  setUpSearch();
  setUpHeaderSearch();
  setUpSorting();
  setUpFilters();
  setUpRowFilter();
  setUpListFilters();
  openFoldsAroundTheTarget();
}());
