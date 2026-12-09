// ME6602 历年考题库交互脚本（无外部依赖）
(function () {
  "use strict";

  // 1. 章节筛选（总览页）
  var filterButtons = document.querySelectorAll(".filter-btn[data-filter]");
  var typeCards = document.querySelectorAll(".type-card[data-chapter]");
  if (filterButtons.length && typeCards.length) {
    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = btn.getAttribute("data-filter");
        filterButtons.forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        typeCards.forEach(function (card) {
          if (target === "all" || card.getAttribute("data-chapter") === target) {
            card.hidden = false;
          } else {
            card.hidden = true;
          }
        });
      });
    });
  }

  // 2. 一键展开 / 收起本页全部换皮变体
  var toggleAllBtn = document.getElementById("toggle-all-variants");
  var variantDetails = document.querySelectorAll("details.variant-box");
  if (toggleAllBtn && variantDetails.length) {
    var syncToggleState = function () {
      var allOpen = Array.prototype.every.call(variantDetails, function (d) {
        return d.open;
      });
      toggleAllBtn.setAttribute("aria-pressed", allOpen ? "true" : "false");
      toggleAllBtn.textContent = allOpen ? "收起全部" : "展开全部";
    };
    toggleAllBtn.addEventListener("click", function () {
      var anyClosed = Array.prototype.some.call(variantDetails, function (d) {
        return !d.open;
      });
      variantDetails.forEach(function (d) {
        d.open = anyClosed;
      });
      syncToggleState();
    });
    variantDetails.forEach(function (d) {
      d.addEventListener("toggle", syncToggleState);
    });
    syncToggleState();
  }

  // 3. URL 锚点自动展开祖先 <details> 并高亮定位
  function revealHashTarget() {
    var hash = window.location.hash;
    if (!hash || hash.length < 2) return;
    var id = decodeURIComponent(hash.slice(1));
    var target = document.getElementById(id);
    if (!target) return;

    if (target.tagName === "DETAILS") {
      target.open = true;
    }
    var parent = target.parentElement;
    while (parent) {
      if (parent.tagName === "DETAILS") {
        parent.open = true;
      }
      parent = parent.parentElement;
    }

    requestAnimationFrame(function () {
      target.scrollIntoView({ block: "start" });
      var card = target.closest("details.variant-box, .question-block") || target;
      card.classList.add("flash-highlight");
      setTimeout(function () {
        card.classList.remove("flash-highlight");
      }, 1600);
    });
  }

  window.addEventListener("DOMContentLoaded", revealHashTarget);
  window.addEventListener("hashchange", revealHashTarget);

  // 4. 原生 <dialog> 插图放大灯箱 + closedby 回退
  var dialog = document.getElementById("img-lightbox");
  var lbTitle = document.getElementById("lightbox-title");
  var lbImg = document.getElementById("lightbox-img");
  if (dialog && lbTitle && lbImg) {
    document.querySelectorAll(".fig-trigger").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var img = btn.querySelector("img");
        if (!img) return;
        lbTitle.textContent = btn.getAttribute("data-title") || img.alt || "原卷插图";
        lbImg.src = img.src;
        lbImg.alt = img.alt;
        dialog.showModal();
      });
    });

    dialog.addEventListener("close", function () {
      lbImg.removeAttribute("src");
    });

    if (!("closedBy" in HTMLDialogElement.prototype)) {
      var outside = function (e) {
        var r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      var pressedOutside = false;
      dialog.addEventListener("pointerdown", function (e) {
        pressedOutside = outside(e);
      });
      dialog.addEventListener("pointerup", function (e) {
        if (pressedOutside && outside(e)) {
          dialog.close();
        }
      });
    }
  }
})();
