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

  /* The control is in the built HTML (render/base.py), so this only wires it up: it is laid out with the rest of
   * the header and moves nothing, where the switch this script used to build landed after the first paint and
   * pushed the page down once (log D212). The stored choice is set here and not rendered, because it lives in the
   * reader's browser: a rendered "Auto" would be wrong for anyone whose stored choice is Light or Dark. */
  function setUpMenu() {
    var select = document.getElementById("theme-select");
    if (!select) { return; }
    select.value = savedChoice();
    select.addEventListener("change", function () {
      apply(select.value);
      store(select.value);
    });
  }

  apply(savedChoice());
  /* Marks the page as scripted before it is first drawn, which is why this script is in <head> without defer. The
   * stylesheet shows the control only on a marked page, so with no JavaScript it never appears rather than
   * appearing and doing nothing - the reserved-control fault D204 leaves to the maintainer for the filter box. */
  root.className = root.className ? root.className + " js" : "js";
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setUpMenu);
  } else {
    setUpMenu();
  }
}());
