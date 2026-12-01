/* =========================================================
   LBF COSMÉTICOS — main.js
   ---------------------------------------------------------
   ⚠️  PENDÊNCIA: preencha o número comercial abaixo.
   Formato: apenas dígitos, com DDD. Ex.: "11912345678"
   (o código do país 55 é adicionado automaticamente).
   ========================================================= */

const WHATSAPP_NUMBER = "INSERIR_NUMERO_AQUI";

const WHATSAPP_MESSAGES = {
  principal: "Olá! Conheci a LBF Cosméticos pelo Google e gostaria de obter informações.",
  produtos: "Olá! Gostaria de conhecer os produtos da LBF Cosméticos.",
  atendimento: "Olá! Gostaria de falar com a equipe da LBF.",
};

(function () {
  "use strict";

  /* ---------- WhatsApp ---------- */
  function normalizeNumber(raw) {
    const digits = String(raw || "").replace(/\D/g, "");
    if (digits.length < 10) return ""; // não configurado / inválido
    return digits.startsWith("55") && digits.length >= 12 ? digits : "55" + digits;
  }

  const number = normalizeNumber(WHATSAPP_NUMBER);

  function whatsappUrl(key) {
    const text = encodeURIComponent(WHATSAPP_MESSAGES[key] || WHATSAPP_MESSAGES.principal);
    // Sem número configurado, o link abre o WhatsApp com a mensagem pronta
    // para o visitante escolher o contato (nunca fica vazio nem em "#").
    return "https://wa.me/" + number + "?text=" + text;
  }

  if (!number) {
    console.warn(
      "[LBF] WHATSAPP_NUMBER não configurado em assets/js/main.js. " +
        "Os botões abrem o WhatsApp sem destinatário até o número ser informado."
    );
  }

  document.querySelectorAll("[data-wa]").forEach(function (el) {
    el.setAttribute("href", whatsappUrl(el.getAttribute("data-wa")));
    el.setAttribute("target", "_blank");
    el.setAttribute("rel", "noopener noreferrer");
  });

  /* ---------- Menu mobile ---------- */
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.getElementById("menu");

  function setMenu(open) {
    if (!toggle || !nav) return;
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
    document.body.classList.toggle("menu-open", open);
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });
    nav.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () { setMenu(false); });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setMenu(false);
    });
    window.matchMedia("(min-width: 900px)").addEventListener("change", function (e) {
      if (e.matches) setMenu(false);
    });
  }

  /* ---------- Cabeçalho com sombra ao rolar ---------- */
  const header = document.querySelector(".site-header");
  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Link ativo no menu ---------- */
  const links = document.querySelectorAll('.nav a[href^="#"]');
  const map = {};
  links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting && map[en.target.id]) {
            links.forEach(function (l) { l.classList.remove("is-active"); });
            map[en.target.id].classList.add("is-active");
          }
        });
      },
      { rootMargin: "-45% 0px -50% 0px" }
    );
    Object.keys(map).forEach(function (id) {
      const sec = document.getElementById(id);
      if (sec) io.observe(sec);
    });

    /* Revelação suave (respeita prefers-reduced-motion via CSS) */
    const rv = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add("is-visible");
            rv.unobserve(en.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    document.querySelectorAll(".reveal").forEach(function (el) { rv.observe(el); });
  } else {
    document.querySelectorAll(".reveal").forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- Ano no rodapé ---------- */
  const y = document.getElementById("ano");
  if (y) y.textContent = new Date().getFullYear();
})();
