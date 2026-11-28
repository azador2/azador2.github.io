/* Side outline: mark the section being read (assets/css/extended/side-toc.css).
   "Being read" is the last heading to have passed a line a little below the top of the
   window; before the first heading, the essay's title holds the mark. Same rule as the
   contents column on Stan Kerstjens' essay page. Clicking is handled by PaperMod's own
   smooth-scroll for in-page links. */
(function () {
  "use strict";
  const nav = document.querySelector("nav.side-toc");
  if (!nav) return;
  const links = Array.from(nav.querySelectorAll("a"));
  const targets = links.map(a => {
    const id = decodeURIComponent(a.getAttribute("href").slice(1));
    return id === "top" ? document.querySelector(".post-header") : document.getElementById(id);
  });
  const READING_LINE = 140;
  let queued = false;

  function mark() {
    queued = false;
    let current = targets[0];
    for (const t of targets) {
      if (t && t.getBoundingClientRect().top <= READING_LINE) current = t;
    }
    links.forEach((link, i) => {
      const here = targets[i] === current;
      link.classList.toggle("here", here);
      if (here) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  }

  function onScroll() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(mark);
  }

  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll, { passive: true });
  mark();
})();
