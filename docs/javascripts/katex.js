(function () {
  "use strict";

  function renderMath(root) {
    if (!root || typeof window.renderMathInElement !== "function") return;
    window.renderMathInElement(root, {
      delimiters: [
        { left: "\\[", right: "\\]", display: true },
        { left: "$$", right: "$$", display: true },
        { left: "\\(", right: "\\)", display: false },
        { left: "$", right: "$", display: false },
      ],
      throwOnError: false,
      trust: false,
      strict: "ignore",
    });
  }

  function renderDocument(event) {
    renderMath(event && event.body ? event.body : document.body);
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(renderDocument);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderDocument);
  } else {
    renderDocument();
  }
})();
