/* Dark / light theme toggle with localStorage persistence. */
(function () {
  "use strict";

  function apply(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("theme", theme);
    } catch (e) {
      /* storage unavailable — ignore */
    }
  }

  function toggle() {
    var current = document.documentElement.getAttribute("data-theme") || "light";
    apply(current === "dark" ? "light" : "dark");
  }

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("theme-toggle");
    if (btn) btn.addEventListener("click", toggle);

    var year = document.getElementById("footer-year");
    if (year) year.textContent = String(new Date().getFullYear());
  });
})();
