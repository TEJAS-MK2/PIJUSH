(() => {
  const menu = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#site-nav");
  const year = document.querySelector("#year");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (year) year.textContent = String(new Date().getFullYear());
  if (!menu || !nav) return;

  const setMenu = (open) => {
    nav.classList.toggle("is-open", open);
    menu.setAttribute("aria-expanded", String(open));
    menu.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    const label = menu.querySelector(".menu-label");
    if (label) label.textContent = open ? "Close" : "Menu";
  };

  menu.addEventListener("click", () => {
    setMenu(menu.getAttribute("aria-expanded") !== "true");
  });

  nav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => setMenu(false));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
      setMenu(false);
      menu.focus();
    }
  });

  document.addEventListener("click", (event) => {
    if (menu.getAttribute("aria-expanded") !== "true") return;
    if (!nav.contains(event.target) && !menu.contains(event.target)) setMenu(false);
  });

  window.addEventListener("resize", () => {
    if (window.matchMedia("(min-width: 701px)").matches) setMenu(false);
  });

  if (!reduceMotion && "IntersectionObserver" in window) {
    const targets = document.querySelectorAll(".content-section, .project-card, .contact-inner");
    const observer = new IntersectionObserver((entries, activeObserver) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        activeObserver.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -35px 0px" });

    targets.forEach((target) => {
      target.classList.add("reveal-ready");
      observer.observe(target);
    });
  }
})();