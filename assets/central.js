(() => {
  const root = document.documentElement;
  const url = new URL(location.href);
  const storageKey = "central-ajuda-tema";
  let preferred = url.searchParams.get("tema");
  if (!["light", "night"].includes(preferred)) {
    try { preferred = localStorage.getItem(storageKey); } catch {}
  }
  root.dataset.theme = preferred === "night" ? "night" : "light";

  document.addEventListener("DOMContentLoaded", () => {
    const picker = document.querySelector(".appearance");
    picker.querySelector(`[value="${root.dataset.theme}"]`).checked = true;
    function syncFileLinks() {
      // file:// pode isolar o armazenamento de cada página.
      if (location.protocol !== "file:") return;
      for (const link of document.links) {
        if (link.protocol !== "file:" || !link.pathname.endsWith(".html") ||
            link.getAttribute("href").startsWith("#")) continue;
        const target = new URL(link.href);
        target.searchParams.set("tema", root.dataset.theme);
        link.href = target;
      }
    }
    syncFileLinks();
    const search = document.querySelector(".help-search");
    if (search) {
      const input = search.querySelector("input");
      const status = document.querySelector(".search-status");
      const empty = document.querySelector(".search-empty");
      const ignored = new Set(["e", "pelo", "pela", "a", "o", "as", "os", "de", "do", "da", "dos", "das", "em", "no", "na", "um", "uma", "como", "para"]);
      const normalize = value => value.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
      const words = value => normalize(value).match(/[a-z0-9]+/g) ?? [];
      const guides = Array.from(document.querySelectorAll("[data-slug]"), link => ({
        link, title: words(link.textContent), keywords: words(link.dataset.busca), summary: words(link.dataset.resumo)
      }));
      const results = document.querySelector(".results");
      const browse = document.querySelector(".browse");
      function filterGuides() {
        const terms = words(input.value).filter(term => !ignored.has(term));
        results.replaceChildren();
        browse.hidden = terms.length > 0;
        status.textContent = "";
        empty.hidden = true;
        if (!terms.length) return;
        const matches = [];
        for (const guide of guides) {
          const scores = terms.map(term => [guide.title, guide.keywords, guide.summary]
            .findIndex(group => group.some(word => word.startsWith(term))));
          if (scores.includes(-1)) continue;
          matches.push({link: guide.link, score: scores.reduce((sum, position) => sum + 3 - position, 0)});
        }
        for (const {link} of matches.sort((a,b) => b.score - a.score)) {
          const result = document.createElement("a");
          result.href = link.href;
          result.textContent = link.textContent;
          const summary = document.createElement("small");
          summary.textContent = link.dataset.resumo;
          result.append(summary);
          results.append(result);
        }
        const count = matches.length;
        empty.hidden = count > 0;
        status.textContent = count ? `${count} ${count === 1 ? "guia encontrado" : "guias encontrados"}` : "Nenhum guia encontrado";
      }
      empty.addEventListener("click", () => {
        input.value = "";
        filterGuides();
        document.querySelector("#topic-title").focus();
      });
      if (/^https?:$/.test(location.protocol)) {
        fetch("api/visitas").then(response => response.ok ? response.json() : [])
          .then(slugs => {
            if (!Array.isArray(slugs)) return;
            const grid = document.querySelector(".features");
            const editorial = Array.from(grid.querySelectorAll(".feature"));
            const limit = editorial.length;
            const ranked = Array.from(new Set(slugs))
              .map(slug => guides.find(guide => guide.link.dataset.slug === slug)?.link)
              .filter(Boolean).slice(0, limit);
            if (!ranked.length) return;
            const features = ranked.map(link => {
              const card = editorial[0].cloneNode(true);
              card.href = link.href;
              card.querySelector("strong").textContent = link.textContent;
              const thumb = card.querySelector(".thumb");
              thumb.textContent = link.dataset.assunto;
              if (link.dataset.miniatura) {
                const image = new Image();
                image.alt = "";
                image.src = "assets/imagens/" + link.dataset.miniatura;
                thumb.replaceChildren(image);
              }
              return card;
            });
            const featuredUrls = new Set(ranked.map(link => link.href));
            const remaining = editorial.filter(card => !featuredUrls.has(card.href));
            grid.replaceChildren(...features, ...remaining.slice(0, limit - ranked.length));
            if (ranked.length === limit) document.querySelector("#feature-title").textContent = "Mais visitados";
          }).catch(() => {});
      }
      search.addEventListener("submit", event => event.preventDefault());
      input.addEventListener("input", filterGuides);
      search.hidden = false;
      filterGuides();
    }
    const cover = document.querySelector(".capa-video");
    cover?.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      document.querySelector(".audio-guia audio")?.pause();
      const player = document.createElement("iframe");
      player.title = cover.dataset.titulo;
      player.allow = "autoplay; fullscreen; picture-in-picture";
      player.allowFullscreen = true;
      player.referrerPolicy = "strict-origin-when-cross-origin";
      player.src = "https://www.youtube-nocookie.com/embed/" + cover.dataset.video + "?autoplay=1";
      cover.replaceWith(player);
      player.focus();
    });
    picker.addEventListener("change", event => {
      const theme = event.target.value;
      root.dataset.theme = theme;
      try { localStorage.setItem(storageKey, theme); } catch {}
      const current = new URL(location.href);
      current.searchParams.set("tema", theme);
      try { history.replaceState(null, "", current); } catch {}
      syncFileLinks();
    });

    const index = document.querySelector(".article-index");
    if (!index) return;
    if (/^https?:$/.test(location.protocol)) {
      fetch("../api/visitas", {method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({slug: document.querySelector("main").dataset.guia}), keepalive: true}).catch(() => {});
    }
    const desktop = matchMedia("(min-width: 901px)");
    const video = document.querySelector(".video-guia");
    const main = document.querySelector("main");
    const videoSidebar = matchMedia("(min-width: 1200px)");
    function fitVideo() {
      const parent = videoSidebar.matches ? main.parentElement : main;
      if (parent === video.parentElement) return;
      const before = videoSidebar.matches ? null : main.querySelector("header").nextElementSibling;
      if (parent.moveBefore) parent.moveBefore(video, before);
      else parent.insertBefore(video, before);
    }
    videoSidebar.addEventListener("change", fitVideo);
    fitVideo();
    const entries = Array.from(index.querySelectorAll("a"), link => ({
      link, section: document.getElementById(link.hash.slice(1))
    }));
    function markSection() {
      let current = entries[0];
      for (const entry of entries) {
        if (entry.section.getBoundingClientRect().top > 145) break;
        current = entry;
      }
      if (Math.ceil(scrollY + innerHeight) >= root.scrollHeight) current = entries.at(-1);
      for (const entry of entries) {
        if (entry === current) entry.link.setAttribute("aria-current", "location");
        else entry.link.removeAttribute("aria-current");
      }
    }
    function fitIndex() {
      index.open = desktop.matches;
      markSection();
    }
    index.addEventListener("click", event => {
      if (!desktop.matches && event.target.closest("a")) index.open = false;
    });
    desktop.addEventListener("change", fitIndex);
    window.addEventListener("resize", markSection);
    window.addEventListener("scroll", markSection, { passive: true });
    window.addEventListener("load", markSection);
    fitIndex();
  });
})();
