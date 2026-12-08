// 矢量示意图原生灯箱脚本
(function () {
  "use strict";
  var dialog = document.getElementById("img-lightbox");
  var lbTitle = document.getElementById("lightbox-title");
  var lbStage = document.getElementById("lightbox-stage");
  if (!dialog || !lbTitle || !lbStage) return;

  document.querySelectorAll(".fig-trigger").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var svg = btn.querySelector("svg");
      if (!svg) return;
      lbTitle.textContent = btn.getAttribute("data-title") || svg.getAttribute("aria-label") || "示意图";
      lbStage.textContent = "";
      var clone = svg.cloneNode(true);
      clone.removeAttribute("width");
      clone.removeAttribute("height");
      var idMap = {};
      clone.querySelectorAll("[id]").forEach(function (el) {
        var oldId = el.getAttribute("id");
        var newId = "lb-" + oldId;
        idMap[oldId] = newId;
        el.setAttribute("id", newId);
      });
      clone.querySelectorAll("*").forEach(function (el) {
        Array.prototype.forEach.call(el.attributes, function (attr) {
          if (attr.value.indexOf("url(#") !== -1) {
            var updated = attr.value.replace(/url\(#([^)]+)\)/g, function (m, id) {
              return idMap[id] ? "url(#" + idMap[id] + ")" : m;
            });
            el.setAttribute(attr.name, updated);
          }
        });
      });
      lbStage.appendChild(clone);
      dialog.showModal();
    });
  });

  dialog.addEventListener("close", function () {
    lbStage.textContent = "";
  });

  if (!("closedBy" in HTMLDialogElement.prototype)) {
    var outside = function (e) {
      var r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    var pressedOutside = false;
    dialog.addEventListener("pointerdown", function (e) { pressedOutside = outside(e); });
    dialog.addEventListener("pointerup", function (e) {
      if (pressedOutside && outside(e)) dialog.close();
    });
  }
})();
