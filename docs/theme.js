/* The theme menu (light, dark or auto), at the person's request (2026-12-13).
 * Auto, the default, follows the system setting through prefers-color-scheme and stores nothing.
 * Choosing Light or Dark keeps that one word in the browser's local storage under the key "pq-theme", so the next
 * page opens in the same theme; choosing Auto again deletes the key. Nothing else is stored and nothing is sent.
 * Loaded in <head> without defer, so the saved theme applies before the page is drawn.
 * The menu itself is added to the site menu's list, not to the brand line (log D212). */
(function () {
  "use strict";
  var root = document.documentElement;

  function savedChoice() {
    var value = null;
    try { value = localStorage.getItem("pq-theme"); } catch (ignored) { value = null; }
    return value === "light" || value === "dark" ? value : "auto";
  }

  function apply(choice) {
    if (choice === "auto") { root.removeAttribute("data-theme"); } else { root.setAttribute("data-theme", choice); }
  }

  function store(choice) {
    try {
      if (choice === "auto") { localStorage.removeItem("pq-theme"); } else { localStorage.setItem("pq-theme", choice); }
    } catch (ignored) { /* storage refused: the choice lasts for this page only */ }
  }

  /* The row the switch is added to: the last item of the site menu's list, so the menu holds it and the brand line
   * keeps its width (log D212). A page whose header has no menu list falls back to the brand line. */
  function switchRow() {
    var items = document.querySelector(".site-nav .nav-items");
    if (!items) { return document.querySelector(".brand-line"); }
    var row = document.createElement("li");
    row.className = "nav-item nav-theme";
    items.appendChild(row);
    return row;
  }

  function setUpMenu() {
    var line = switchRow();
    if (!line) { return; }
    var box = document.createElement("div");
    box.className = "theme-switch";
    var label = document.createElement("label");
    label.setAttribute("for", "theme-select");
    label.textContent = "Theme";
    var select = document.createElement("select");
    select.id = "theme-select";
    [["auto", "Auto (system)"], ["light", "Light"], ["dark", "Dark"]].forEach(function (pair) {
      var option = document.createElement("option");
      option.value = pair[0];
      option.textContent = pair[1];
      select.appendChild(option);
    });
    select.value = savedChoice();
    select.addEventListener("change", function () {
      apply(select.value);
      store(select.value);
    });
    box.appendChild(label);
    box.appendChild(select);
    line.appendChild(box);
  }

  apply(savedChoice());
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setUpMenu);
  } else {
    setUpMenu();
  }
}());
