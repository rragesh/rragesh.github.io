"use strict";

const themeToggle = document.querySelector(".theme-toggle");
let theme = "day";
try {
  if (localStorage.getItem("ragesh-theme") === "evening") theme = "evening";
} catch {
  // Storage may be disabled; theme switching still works for this page.
}
function applyTheme() {
  document.documentElement.dataset.theme = theme;
  const evening = theme === "evening";
  document
    .querySelector('meta[name="theme-color"]')
    ?.setAttribute("content", evening ? "#294d60" : "#dceef3");
  if (themeToggle) {
    themeToggle.setAttribute("aria-pressed", String(evening));
    themeToggle.setAttribute(
      "aria-label",
      evening ? "Switch to daytime theme" : "Switch to evening theme",
    );
    themeToggle.querySelector(".theme-label").textContent = evening
      ? "Daytime"
      : "Evening";
  }
}
applyTheme();
if (themeToggle) {
  themeToggle.hidden = false;
  themeToggle.addEventListener("click", () => {
    theme = theme === "evening" ? "day" : "evening";
    applyTheme();
    try {
      localStorage.setItem("ragesh-theme", theme);
    } catch {
      /* Optional persistence. */
    }
  });
}

const year = document.querySelector("#year");
if (year) year.textContent = new Date().getFullYear();
