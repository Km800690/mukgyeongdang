/* 묵경당 — 도서 갈래 고르기와 서재 검색 */
(function () {
  "use strict";

  /* 갈래 고르기 */
  var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var books = Array.prototype.slice.call(document.querySelectorAll(".book"));
  var bookGroups = Array.prototype.slice.call(document.querySelectorAll("[data-books-group]"));
  var empty = document.getElementById("filter-empty");

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      var filter = chip.getAttribute("data-filter");
      chips.forEach(function (c) {
        c.setAttribute("aria-pressed", String(c === chip));
      });
      var shown = 0;
      books.forEach(function (book) {
        var ok = filter === "전체" || book.getAttribute("data-cat") === filter;
        book.hidden = !ok;
        if (ok) shown += 1;
      });
      bookGroups.forEach(function (group) {
        var visible = group.querySelectorAll(".book:not([hidden])").length;
        group.hidden = visible === 0;
      });
      if (empty) empty.hidden = shown > 0;
    });
  });

  /* 서재 검색 */
  var dialog = document.getElementById("search");
  var input = document.getElementById("search-input");
  var results = document.getElementById("search-results");
  var dataNode = document.getElementById("search-data");
  var data = [];
  try {
    data = JSON.parse(dataNode ? dataNode.textContent : "[]") || [];
  } catch (e) {
    data = [];
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function render(query) {
    if (!results) return;
    var q = query.trim().toLowerCase();
    if (!q) {
      results.innerHTML = "";
      return;
    }
    var hits = data
      .map(function (item) {
        var title = (item.title || "").toLowerCase();
        var text = (item.text || "").toLowerCase();
        var score = title.indexOf(q) === 0 ? 3 : title.indexOf(q) > -1 ? 2 : text.indexOf(q) > -1 ? 1 : 0;
        return { item: item, score: score };
      })
      .filter(function (h) {
        return h.score > 0;
      })
      .sort(function (a, b) {
        return b.score - a.score;
      })
      .slice(0, 20);

    if (!hits.length) {
      results.innerHTML = '<li class="r-none">‘' + escapeHtml(query.trim()) + "’이 들어간 책이나 글이 없습니다.</li>";
      return;
    }
    results.innerHTML = hits
      .map(function (h) {
        var it = h.item;
        return (
          '<li><a href="' + escapeHtml(it.url) + '">' +
          '<span class="r-type">' + escapeHtml(it.type) + "</span>" +
          '<span class="r-title">' + escapeHtml(it.title) + "</span>" +
          (it.desc ? '<span class="r-desc">' + escapeHtml(it.desc) + "</span>" : "") +
          "</a></li>"
        );
      })
      .join("");
  }

  document.querySelectorAll(".search-open").forEach(function (button) {
    button.addEventListener("click", function () {
      if (!dialog || !dialog.showModal) return;
      if (!dialog.open) dialog.showModal();
      if (input) {
        input.value = "";
        input.focus();
      }
      render("");
    });
  });

  if (input) {
    input.addEventListener("input", function () {
      render(input.value);
    });
  }

  if (dialog) {
    dialog.addEventListener("click", function (e) {
      if (e.target === dialog) dialog.close();
    });
    dialog.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        e.preventDefault();
        dialog.close();
      }
    });
    dialog.addEventListener("close", function () {
      if (results) results.innerHTML = "";
    });
  }
  if (results) {
    results.addEventListener("click", function (e) {
      if (e.target.closest("a") && dialog) dialog.close();
    });
  }
})();
