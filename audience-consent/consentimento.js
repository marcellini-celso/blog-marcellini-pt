
(() => {
  "use strict";

  const { language, host, measurementId, containerId } = document.currentScript.dataset;
  const texts = language === "pt" ? {
    heading: "Medição de audiência",
    message: "Se você aceitar, usaremos o Google Analytics para entender como o blog é utilizado. Você pode mudar sua escolha a qualquer momento.",
    accept: "Aceitar medição",
    reject: "Recusar",
    preferences: "Preferências de privacidade",
    status: { accepted: "Medição aceita.", rejected: "Medição recusada." },
  } : {
    heading: "Audience measurement",
    message: "If you accept, we will use Google Analytics to understand how the blog is used. You can change your choice at any time.",
    accept: "Accept measurement",
    reject: "Decline",
    preferences: "Privacy preferences",
    status: { accepted: "Measurement accepted.", rejected: "Measurement declined." },
  };
  const key = "audience-measurement-v1";
  const utmKeys = ["utm_source", "utm_medium", "utm_campaign", "utm_id", "utm_content", "utm_term"];
  const validCampaign = /^[\p{L}\p{N}][\p{L}\p{N} ._~+-]{0,119}$/u;
  const possibleIdentifier = /\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|\beyJ[\w-]+\.[\w-]+\.[\w-]+\b/u;
  let choice = readChoice();
  const publicOrigin = "https://" + host;
  const useGoogle = location.origin === publicOrigin;
  let started = false;
  let stopped = false;
  guardAnalyticsTransport();

  function guardAnalyticsTransport() {
    function isBlocked(value) {
      if (useGoogle && choice === "accepted" && !stopped) {
        try {
          // Another document can revoke consent before its storage event runs here.
          if (localStorage.getItem(key) !== "rejected") return false;
        } catch {
          return false;
        }
      }
      let url;
      try {
        url = new URL(value, document.baseURI);
      } catch {
        return false;
      }
      const collector = url.hostname === "analytics.google.com" ||
        url.hostname === "stats.g.doubleclick.net" ||
        url.hostname === "www.googletagmanager.com" ||
        url.hostname === "google-analytics.com" ||
        url.hostname.endsWith(".google-analytics.com");
      return collector && /(?:^|\/)collect\/?$/.test(url.pathname);
    }

    if (typeof navigator.sendBeacon === "function") {
      const sendBeacon = navigator.sendBeacon;
      navigator.sendBeacon = function (url, data) {
        // Consume a blocked beacon locally so the tag does not retry it by another transport.
        return isBlocked(url) || sendBeacon.call(this, url, data);
      };
    }

    const fetch = window.fetch;
    window.fetch = function (input, init) {
      const url = input instanceof Request ? input.url : input;
      if (isBlocked(url)) return Promise.resolve(new Response(null, { status: 204 }));
      return fetch.call(this, input, init);
    };

    const endpoints = new WeakMap();
    const { open, send } = XMLHttpRequest.prototype;
    XMLHttpRequest.prototype.open = function (method, url, ...options) {
      const result = open.call(this, method, url, ...options);
      endpoints.set(this, new URL(url, document.baseURI).href);
      return result;
    };
    XMLHttpRequest.prototype.send = function (body) {
      if (isBlocked(endpoints.get(this))) {
        this.abort();
        return;
      }
      return send.call(this, body);
    };

    const images = HTMLImageElement.prototype;
    const source = Object.getOwnPropertyDescriptor(images, "src");
    Object.defineProperty(images, "src", {
      ...source,
      set(url) {
        if (!isBlocked(url)) source.set.call(this, url);
      },
    });
    const setAttribute = images.setAttribute;
    images.setAttribute = function (name, value) {
      if (String(name).toLowerCase() === "src" && isBlocked(value)) return;
      return setAttribute.call(this, name, value);
    };
  }

  function readChoice() {
    try {
      const value = localStorage.getItem(key);
      return value === "accepted" || value === "rejected" ? value : null;
    } catch {
      return null;
    }
  }

  function sanitizedLocation(raw) {
    const url = new URL(raw);
    const clean = new URL(publicOrigin);
    clean.pathname = url.pathname;
    for (const name of utmKeys) {
      const values = url.searchParams.getAll(name);
      if (values.length !== 1) continue;
      const value = values[0];
      if (validCampaign.test(value) && !possibleIdentifier.test(value)) {
        clean.searchParams.set(name, value);
      }
    }
    return clean.href;
  }

  function sanitizedReferrer(raw) {
    if (!raw) return "";
    const url = new URL(raw);
    if (url.protocol !== "https:" && url.protocol !== "http:") return "";
    return url.origin === location.origin || url.hostname === host
      ? sanitizedLocation(raw)
      : url.origin + "/";
  }

  function startMeasurement() {
    if (choice !== "accepted" || started) return;
    started = true;
    const page = {
      page_location: sanitizedLocation(location.href),
      page_referrer: sanitizedReferrer(document.referrer),
    };
    if (!useGoogle) {
      window.dispatchEvent(new CustomEvent("blog:measurement-preview", {
        detail: { event: "page_view", measurementId, containerId: containerId || null, ...page },
      }));
      return;
    }
    loadGoogleTag(page);
  }

  function loadGoogleTag(page) {
    window.dataLayer = window.dataLayer || [];
    function gtag() {
      window.dataLayer.push(arguments);
    }
    window["ga-disable-" + measurementId] = false;
    const consent = {
      analytics_storage: "denied",
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
    };
    gtag("consent", "default", consent);
    gtag("consent", "update", { ...consent, analytics_storage: "granted" });
    const settings = { ...page, allow_google_signals: false, allow_ad_personalization_signals: false };
    gtag("set", settings);

    const tag = document.createElement("script");
    tag.async = true;
    tag.referrerPolicy = "no-referrer";
    if (containerId) {
      window.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js", ...page });
      tag.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(containerId);
    } else {
      gtag("js", new Date());
      gtag("config", measurementId, { ...settings, send_page_view: false });
      gtag("event", "page_view", { ...page, send_to: measurementId });
      tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(measurementId);
    }
    document.head.append(tag);
  }

  function removeAnalyticsCookies() {
    for (const entry of document.cookie.split(";")) {
      const name = entry.split("=")[0].trim();
      if (!/^_ga(?:_[A-Z0-9]+)?$/.test(name)) continue;
      document.cookie = name + "=; Max-Age=0; Path=/";
      if (location.hostname === host) {
        document.cookie = name + "=; Max-Age=0; Path=/; Domain=" + host;
        document.cookie = name + "=; Max-Age=0; Path=/; Domain=blogdomarcellini.com.br";
      }
    }
  }

  function renderControls() {
    const panel = document.createElement("section");
    panel.className = "audience-choice";
    panel.hidden = choice !== null;
    panel.setAttribute("aria-labelledby", "audience-choice-heading");

    const heading = document.createElement("h2");
    heading.id = "audience-choice-heading";
    heading.textContent = texts.heading;

    const explanation = document.createElement("p");
    explanation.textContent = texts.message;

    const buttons = document.createElement("div");
    buttons.className = "audience-choice-actions";
    const decline = makeButton(texts.reject, "btn btn-outline-primary", "decline");
    const accept = makeButton(texts.accept, "btn btn-outline-primary", "accept");
    buttons.append(decline, accept);
    panel.append(heading, explanation, buttons);

    const preferences = makeButton(texts.preferences, "btn btn-link audience-choice-preferences", "preferences");
    preferences.setAttribute("aria-controls", "audience-choice-panel");
    panel.id = "audience-choice-panel";

    const status = document.createElement("span");
    status.className = "audience-choice-status";
    status.setAttribute("role", "status");
    const footer = document.querySelector("footer") || document.body;
    footer.append(preferences, status);
    document.body.append(panel);

    function showPanel(show, focus) {
      panel.hidden = !show;
      preferences.setAttribute("aria-expanded", String(show));
      if (focus) (show ? decline : preferences).focus();
    }

    function applyChoice(next, focus) {
      if (next === choice) {
        showPanel(false, focus);
        return;
      }
      choice = next;
      if (useGoogle && started && next !== "accepted") {
        stopped = true;
        window["ga-disable-" + measurementId] = true;
      }
      status.textContent = texts.status[next] || "";
      showPanel(next === null, focus);
      if (next === "accepted") {
        // A new document cannot inherit events queued before the revocation.
        if (stopped) location.reload();
        else startMeasurement();
      } else {
        removeAnalyticsCookies();
      }
    }

    function choose(next) {
      try {
        localStorage.setItem(key, next);
      } catch {
        // A choice can still apply to this page when storage is unavailable.
      }
      applyChoice(next, true);
    }

    showPanel(choice === null, false);
    preferences.addEventListener("click", () => showPanel(panel.hidden, panel.hidden));
    accept.addEventListener("click", () => choose("accepted"));
    decline.addEventListener("click", () => choose("rejected"));
    panel.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && choice !== null) showPanel(false, true);
    });
    window.addEventListener("storage", (event) => {
      if (event.key === key || event.key === null) applyChoice(readChoice(), false);
    });
    if (choice === "rejected") removeAnalyticsCookies();
    startMeasurement();
  }

  function makeButton(label, className, action) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.dataset.audienceAction = action;
    button.textContent = label;
    return button;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderControls, { once: true });
  } else {
    renderControls();
  }
})();
