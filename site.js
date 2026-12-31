// Progressive enhancement only: every page works without this file.
(() => {
  const root = document.documentElement;
  let saved = null;
  try { saved = localStorage.getItem("theme"); } catch (_) {}
  if (saved === "dark" || (!saved && window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches)) root.classList.add("dark");

  document.addEventListener("DOMContentLoaded", () => {
    // theme toggle
    const btn = document.querySelector(".theme");
    if (btn) btn.addEventListener("click", () => {
      const dark = root.classList.toggle("dark");
      try { localStorage.setItem("theme", dark ? "dark" : "light"); } catch (_) {}
    });

    // post pages: side table of contents with the current section highlighted
    const inline = document.querySelector(".toc-inline"), side = document.querySelector(".toc-side .inner");
    if (inline && side) {
      side.innerHTML = inline.innerHTML;
      const links = [...side.querySelectorAll("a")];
      if ("IntersectionObserver" in window) {
        const io = new IntersectionObserver(es => es.forEach(e => {
          if (e.isIntersecting) links.forEach(a => a.classList.toggle("here", a.getAttribute("href") === "#" + e.target.id));
        }), { rootMargin: "0px 0px -70% 0px" });
        document.querySelectorAll(".prose h2[id], .prose h3[id]").forEach(h => io.observe(h));
      }
    }

    // search page
    const input = document.getElementById("q"), list = document.getElementById("results");
    if (input && list && window.POSTS) {
      const empty = document.querySelector(".empty");
      const update = () => {
        const q = input.value.trim().toLowerCase();
        const hits = POSTS.filter(p => (p.title + " " + p.summary + " " + p.tagLabels.join(" ")).toLowerCase().includes(q));
        list.innerHTML = q ? hits.map(p => p.html).join("") : "";
        empty.hidden = !q || hits.length > 0;
        empty.textContent = `No posts match “${input.value.trim()}”. Try a shorter word.`;
      };
      input.addEventListener("input", update);
      try { input.value = new URLSearchParams(location.search).get("q") || ""; } catch (_) {}
      input.focus(); update();
    }
  });
})();
