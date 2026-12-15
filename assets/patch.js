/* パッチノート：版の柱の今いる所・#v で開く・しぼりこみ・すべて開く */
(() => {
  const main = document.querySelector(".pn-main");
  if (!main) return;
  const items = [...main.querySelectorAll(".pn-item")];
  const rail = new Map([...document.querySelectorAll(".pn-rail a")].map(a => [a.hash.slice(1), a]));
  const sel = main.querySelector(".pn-jump select");

  const go = (id, smooth) => {
    const el = document.getElementById(id);
    if (!el) return;
    if (el.tagName === "DETAILS") el.open = true;
    el.scrollIntoView({ behavior: smooth && !document.documentElement.classList.contains("rm") ? "smooth" : "auto", block: "start" });
  };
  const fromHash = smooth => { const h = decodeURIComponent(location.hash.slice(1)); if (h.startsWith("v")) go(h, smooth); };
  addEventListener("hashchange", () => fromHash(true));

  rail.forEach((a, id) => a.addEventListener("click", e => { e.preventDefault(); history.replaceState(null, "", "#" + id); go(id, true); }));
  sel && sel.addEventListener("change", () => { history.replaceState(null, "", "#" + sel.value); go(sel.value, true); });

  // 今いる版を柱で光らせる
  let cur = null;
  const mark = id => {
    if (id === cur) return;
    cur = id;
    rail.forEach((a, k) => a.classList.toggle("on", k === id));
    const a = rail.get(id);
    if (a) { const r = a.closest(".pn-rail"); const t = a.offsetTop - r.clientHeight / 2; if (Math.abs(r.scrollTop - t) > r.clientHeight / 3) r.scrollTo({ top: t }); }
    if (sel && sel.value !== id) sel.value = id;
  };
  const pick = () => {
    let id = items[0] && items[0].id;
    for (const el of items) { if (el.offsetParent === null) continue; if (el.getBoundingClientRect().top <= 260) id = el.id; else break; }
    mark(id);
  };
  let tick = 0;
  addEventListener("scroll", () => { if (!tick) tick = requestAnimationFrame(() => { tick = 0; pick(); }); }, { passive: true });
  main.addEventListener("toggle", pick, true);
  fromHash(false);
  pick();

  // しぼりこみ
  const chips = [...main.querySelectorAll(".pn-chips button")];
  chips.forEach(b => b.addEventListener("click", () => {
    const f = b.dataset.f;
    main.dataset.f = f;
    chips.forEach(c => c.setAttribute("aria-pressed", String(c === b)));
    items.forEach(el => el.classList.toggle("pn-none", !!f && !el.querySelector(".pt-l li." + f)));
  }));

  // すべて開く／とじる
  const all = main.querySelector(".pn-all");
  all && all.addEventListener("click", () => {
    const open = all.dataset.open !== "1";
    main.querySelectorAll("details.pn-item").forEach(d => { d.open = open; });
    all.dataset.open = open ? "1" : "0";
    all.textContent = open ? "すべてとじる" : "すべて開く";
  });
})();
