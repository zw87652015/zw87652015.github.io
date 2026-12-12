// crazy dog 交互脚本
(function () {
  "use strict";

  // 1. 学科模块筛选：同时过滤顶部专题卡片与下方考点清单
  var filterButtons = document.querySelectorAll(".filter-btn[data-filter]");
  var moduleBlocks = document.querySelectorAll("[data-module]");
  if (filterButtons.length && moduleBlocks.length) {
    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = btn.getAttribute("data-filter");
        filterButtons.forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        moduleBlocks.forEach(function (item) {
          item.hidden = !(target === "all" || item.getAttribute("data-module") === target);
        });
      });
    });
  }

  // 2. 一键展开 / 收起本页全部解答
  var toggleSolBtn = document.getElementById("toggle-all-solutions");
  var solutionBoxes = document.querySelectorAll("details.solution-box");
  if (toggleSolBtn && solutionBoxes.length) {
    var syncSolState = function () {
      var allOpen = Array.prototype.every.call(solutionBoxes, function (d) {
        return d.open;
      });
      toggleSolBtn.setAttribute("aria-pressed", allOpen ? "true" : "false");
      toggleSolBtn.textContent = allOpen ? "收起全部解答" : "展开全部解答";
    };
    toggleSolBtn.addEventListener("click", function () {
      var anyClosed = Array.prototype.some.call(solutionBoxes, function (d) {
        return !d.open;
      });
      solutionBoxes.forEach(function (d) {
        d.open = anyClosed;
      });
      syncSolState();
    });
    solutionBoxes.forEach(function (d) {
      d.addEventListener("toggle", syncSolState);
    });
    syncSolState();
  }

  // 3. URL 锚点自动展开祖先 <details> 并高亮定位卡片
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
      var card = target.closest(".family-card, details.appendix-box, .question-block") || target;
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
        lbTitle.textContent = btn.getAttribute("data-title") || img.alt || "示意图";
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
