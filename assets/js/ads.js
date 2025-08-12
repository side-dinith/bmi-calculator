/* Lightweight ad loader for BMIBody
 * - Lazy-initializes visible ad slots (.ad-slot) with AdSense <ins> tags
 * - A/B positions the in-article slot after p2 or p3 via ?ab=after2|after3 (persisted)
 * - Optional sticky mobile container
 * - No-op until you add AD_CONFIG + AdSense script
 */

(function () {
  const d = document;

  // ---------- Helpers ----------
  const onReady = (fn) => {
    if (d.readyState === "complete" || d.readyState === "interactive")
      setTimeout(fn, 0);
    else d.addEventListener("DOMContentLoaded", fn, { once: true });
  };

  const getParam = (k) => new URLSearchParams(location.search).get(k);

  const store = {
    get(k, fallback) {
      try {
        const v = localStorage.getItem(k);
        return v === null ? fallback : v;
      } catch (_) {
        return fallback;
      }
    },
    set(k, v) {
      try {
        localStorage.setItem(k, v);
      } catch (_) {}
    },
  };

  const isBot = () =>
    /bot|crawl|spider|slurp|mediapartners/i.test(navigator.userAgent);
  const adsOff = () => getParam("ads") === "off";

  // ---------- AB: in-article placement ----------
  function positionInArticle() {
    const choiceParam = getParam("ab");
    const allowed = ["after2", "after3"];
    let choice = allowed.includes(choiceParam)
      ? choiceParam
      : store.get("ad_ab_pos", "after2");
    if (choiceParam && allowed.includes(choiceParam))
      store.set("ad_ab_pos", choiceParam);

    const container = d.getElementById("ad-in-article");
    if (!container) return;

    const root = d.querySelector("[data-content-root]");
    if (!root) return;

    const paras = root.querySelectorAll("p");
    if (!paras.length) return;

    let idx = choice === "after3" ? 2 : 1; // zero-based: after p2 (idx=1) or p3 (idx=2)
    if (idx >= paras.length) idx = Math.max(0, paras.length - 1);

    const target = paras[idx];
    if (target && container.parentElement !== root) {
      // If template placed elsewhere, move it under content root
      container.remove();
      target.insertAdjacentElement("afterend", container);
    } else if (target) {
      // Already under the same root: ensure order
      target.insertAdjacentElement("afterend", container);
    }
  }

  // ---------- Lazy init for AdSense ----------
  function getConfig() {
    // Expected shape (you’ll add later):
    // window.AD_CONFIG = {
    //   client: 'ca-pub-XXXXXXXXXXXXXXX',
    //   slots: { top: '123', inArticle: '456', sidebar: '789', stickyMobile: '012' },
    //   enableStickyMobile: false
    // };
    return window.AD_CONFIG || null;
  }

  function ensureAdsbygoogleScriptLoaded() {
    if (window.adsbygoogle) return true;
    // If you’ve added the AdSense script in <head>, adsbygoogle will exist.
    // If not, we do nothing — prevents errors pre-monetization.
    return false;
  }

  function createInsEl(opts) {
    const ins = d.createElement("ins");
    ins.className = "adsbygoogle";
    ins.style.display = "block";

    // Common responsive defaults
    ins.setAttribute("data-ad-format", opts.format || "auto");
    ins.setAttribute("data-full-width-responsive", "true");

    // Required when you’re ready (we only set if provided)
    if (opts.client) ins.setAttribute("data-ad-client", opts.client);
    if (opts.slot) ins.setAttribute("data-ad-slot", opts.slot);

    return ins;
  }

  function initSlot(el, name, cfg) {
    if (el.dataset.initialized) return;
    el.dataset.initialized = "1";

    const hasScript = ensureAdsbygoogleScriptLoaded();
    // Insert <ins> even if AdSense isn’t present yet (for layout predictability)
    // But only set client/slot if provided (so it won’t error).
    const ins = createInsEl({
      format: name === "inArticle" ? "fluid" : "auto",
      client: cfg?.client,
      slot: cfg?.slots?.[name],
    });
    el.innerHTML = "";
    el.appendChild(ins);

    if (hasScript && cfg?.client && cfg?.slots?.[name]) {
      try {
        (adsbygoogle = window.adsbygoogle || []).push({});
      } catch (e) {
        // Fail silently — ad blockers or timing can throw
      }
    }
  }

  function lazyObserve() {
    const cfg = getConfig();
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const el = entry.target;
            const id = el.id || "";
            let key = null;
            if (id === "ad-top") key = "top";
            else if (id === "ad-in-article") key = "inArticle";
            else if (id === "ad-sidebar") key = "sidebar";
            else if (id === "ad-sticky-mobile") key = "stickyMobile";
            initSlot(el, key, cfg);
            io.unobserve(el);
          }
        });
      },
      { rootMargin: "150px 0px 150px 0px", threshold: 0 }
    );

    d.querySelectorAll(".ad-slot").forEach((el) => io.observe(el));
  }

  // ---------- Sticky mobile toggle ----------
  function handleStickyMobile() {
    const cfg = getConfig();
    const el = d.getElementById("ad-sticky-mobile");
    if (!el) return;

    const isMobile = window.matchMedia("(max-width: 600px)").matches;
    const enabled = !!(cfg && cfg.enableStickyMobile);
    el.style.display = enabled && isMobile && !adsOff() ? "flex" : "none";
  }

  // ---------- Bootstrap ----------
  onReady(() => {
    if (isBot() || adsOff()) return; // never run for bots or when ads=off

    // Position in-article before we start observing
    positionInArticle();

    // Prepare sticky visibility (re-check on resize)
    handleStickyMobile();
    window.addEventListener("resize", handleStickyMobile);

    // Lazy-init slots
    lazyObserve();
  });
})();
