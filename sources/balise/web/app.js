"use strict";
const $ = (s) => document.querySelector(s),
  root = $("#root"),
  modal = $("#modal");
let state,
  view = "dashboard",
  search = "",
  group = "",
  status = "",
  events = [],
  filter = 0,
  timer,
  busy = false;
const e = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const str = (v) => e(typeof v === "string" ? v : JSON.stringify(v, null, 2));
const date = (t) =>
  t
    ? new Date(t * 1000).toLocaleString("fr-FR", {
        dateStyle: "short",
        timeStyle: "short",
      })
    : "—";
function ago(t) {
  if (!t) return "En attente";
  const n = Math.max(0, state.server - t);
  return n < 60
    ? "À l’instant"
    : "Il y a " +
        (n < 3600
          ? Math.floor(n / 60) + " min"
          : n < 86400
            ? Math.floor(n / 3600) + " h"
            : Math.floor(n / 86400) + " j");
}
function period(t) {
  return t === 1440 ? "24 h" : t >= 60 ? t / 60 + " h" : t + " min";
}
const paths = {
  dashboard: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  activity: "M3 12h4l3-9 4 18 3-9h4",
  history: "M3 4v6h6 M3.5 10a9 9 0 1 1 1 7 M12 7v5l3 2",
  modules: "M12 2 2 7l10 5 10-5z M2 12l10 5 10-5 M2 17l10 5 10-5",
  alerts: "M5 10a7 7 0 1 1 14 0c0 6 2 6 2 7H3c0-1 2-1 2-7 M10 21h4",
  add: "M12 5v14 M5 12h14",
  logout: "M14 4H4v16h10 M10 12h12 M18 8l4 4-4 4",
  close: "M5 5l14 14 M19 5 5 19",
  edit: "M15 5l4 4 M3 21l5-1L21 7l-4-4L4 16z",
  go: "M9 5l7 7-7 7",
  pause: "M8 5v14 M16 5v14",
  play: "M6 4v16l14-8z",
  sync: "M21 5v6h-6 M3 19v-6h6 M20 10a8 8 0 0 0-15-2 M4 14a8 8 0 0 0 15 2",
  search: "M20 20l-5-5 M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0",
  export: "M12 2v13 M7 10l5 5 5-5 M4 16v5h16v-5",
  web: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M3 12h18 M12 3q-8 9 0 18 8-9 0-18",
  arrow: "M3 12h17M14 6l6 6-6 6",
  eye: "M2 12Q12 -3 22 12 12 27 2 12 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  warn: "M12 3 2 21h20z M12 9v5 M12 17v.2",
  check: "M4 13l5 5L20 6",
  key: "M13 11a5 5 0 1 0-1-2L3 18v3h4v-3h3z",
  trash: "M3 6h18 M6 6l1 15h10l1-15 M9 6V3h6v3 M10 10v7 M14 10v7",
};
const icon = (k) =>
  `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[k]}"/></svg>`;
const nav = {
  dashboard: "Vue d’ensemble",
  history: "Historique",
  modules: "Modules",
  alerts: "Notifications",
};
const titles = { webhook: "Webhook", discord: "Discord", email: "E-mail" };
const logo = `<div class="brand"><img src="/logo.svg" alt="">Balise</div>`;
const opt = (v, label, sel) =>
  `<option value="${e(v)}" ${sel ? "selected" : ""}>${e(label)}</option>`;
const action = (a, k, title, label = "", cls = "") =>
  `<button type="button" class="${cls}" data-a="${e(a)}" title="${e(title)}" aria-label="${e(title)}">${k ? icon(k) : ""}${e(label)}</button>`;
const mon = (id) => state.monitors.find((m) => m.id === +id);
function mark(code) {
  const m = state.catalog[code];
  return `<span class="mark g${Object.keys(state.catalog).indexOf(code) % 6}">${code === "web" ? icon("web") : e({ github: "GH", twitter: "𝕏", youtube: "YT", tiktok: "TT", myanimelist: "ML", chess: "♞", osu: "osu" }[code] || m.title.slice(0, 2))}</span>`;
}
function toast(message) {
  $("#toast").textContent = message;
  $("#toast").hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#toast").hidden = true), 3600);
}
function error(err) {
  const box = modal.open ? $("#modal .error") : $("#login .error");
  if (box) box.textContent = err.message;
  else toast(err.message);
}
async function api(url, body) {
  const res = await fetch(
    "/api/" + url,
    body === undefined
      ? {}
      : {
          method: "POST",
          headers: { "X-Balise": "1", "Content-Type": "application/json" },
          body: JSON.stringify(body),
        },
  );
  if (res.status === 401) {
    login();
    throw new Error("");
  }
  const json = await res.json();
  if (!res.ok) throw new Error(json.error || "Opération impossible.");
  return json;
}
function login() {
  state = null;
  modal.close();
  root.innerHTML = `<div class="access"><form class="panel" id="login">${logo}<h1>Connexion</h1><p>Utilisez les identifiants choisis dans Runtipi.</p><label>Identifiant<input name="user" autocomplete="username" required value="admin"></label><label>Mot de passe<input name="password" type="password" autocomplete="current-password" required></label><div class="error" role="alert"></div><button class="primary">Se connecter ${icon("arrow")}</button></form></div>`;
}
async function refresh() {
  const data = await api("state");
  state = data;
  if (view === "history") events = await api("events?mid=" + filter);
  render();
}
function render() {
  root.innerHTML = `<aside>${logo}<nav>${Object.entries(nav)
    .map(([v, n]) => action("nav:" + v, v, n, n, view === v ? "active" : ""))
    .join(
      "",
    )}</nav><div class="account"><strong>${e(state.user.slice(0, 1).toUpperCase())}</strong><div><b>${e(state.user)}</b><small>Administrateur</small></div>${action("logout", "logout", "Déconnexion", "", "plain")}</div></aside>
 <section class="page"><header><div><span class="eyebrow">ESPACE DE VEILLE</span><h1>${nav[view]}</h1></div><div class="line">${action("refresh", "sync", "Actualiser")}${view === "history" ? `<a class="btn" href="/api/export.zip?mid=${filter}">${icon("export")} Export ZIP</a>` : action("new", "add", "Nouvelle veille", "Nouvelle veille", "primary")}</div></header>
 ${{ dashboard, history, modules, alerts }[view]()}
 <footer>Balise · v0.1.0 <span>Conservation de l’historique · ${state.retention} jours</span></footer></section>`;
}
function metric(k, label, n, note, cls) {
  return `<div class="metric panel ${cls}"><div>${label}<b>${n}</b><small>${note}</small></div><span>${icon(k)}</span></div>`;
}
function dashboard() {
  const all = state.monitors,
    active = all.filter((m) => m.enabled).length,
    failed = all.filter((m) => m.enabled && m.error).length;
  return `<div class="metrics">${metric("eye", "Veilles actives", active, all.length - active + " en pause", "purple")}${metric("activity", "Vérifications", state.checks, state.ok + " réussies sur 24 h", "mint")}${metric("history", "Changements", state.changes, "Sur 7 jours", "blue")}${metric("warn", "À vérifier", failed, failed ? "Voir les erreurs" : "Aucune erreur active", failed ? "red" : "amber")}</div>
 <div class="panel"><div class="head"><h2>Mes veilles <small>${all.length}</small></h2>${all.length ? `<div class="filters"><label class="find">${icon("search")}<input type="search" id="search" value="${e(search)}" placeholder="Rechercher…" aria-label="Rechercher"></label><select id="group" aria-label="Groupe">${opt("", "Tous les groupes", !group)}${[...new Set(all.map((m) => m.group).filter(Boolean))].map((g) => opt(g, g, g === group)).join("")}</select><select id="status" aria-label="État">${["Tous les états", "En cours", "En pause", "Erreur"].map((l, i) => opt(i || "", l, String(i || "") === status)).join("")}</select></div>` : ""}</div>
 <div id="rows">${rows()}</div></div>
 <div class="panel"><div class="head"><h2>Derniers changements</h2>${action("nav:history", "arrow", "Tout voir", "Tout voir", "plain link")}</div>${eventList(state.events)}</div>`;
}
function rows() {
  if (!state.monitors.length)
    return `<div class="empty"><div class="radar"><img src="/logo.svg" alt=""></div><h2>Votre première veille</h2><p>Suivez une page, un profil ou une chaîne. Balise enregistrera les changements à chaque vérification.</p>${action("new:web", "web", "Suivre une page web", "Suivre une page web", "primary")}${action("nav:modules", "", "Voir les 23 modules", "Voir les 23 modules", "plain link")}</div>`;
  const filtered = state.monitors.filter(
    (m) =>
      (!group || m.group === group) &&
      (!status ||
        (status === "2"
          ? !m.enabled
          : status === "3"
            ? m.enabled && m.error
            : m.enabled && !m.error)) &&
      [m.name, m.target, m.group, state.catalog[m.module].title]
        .join(" ")
        .toLowerCase()
        .includes(search.trim().toLowerCase()),
  );
  if (!filtered.length)
    return `<div class="blank">Aucune veille ne correspond aux filtres. ${action("clear", "", "Effacer les filtres", "Effacer les filtres", "plain link")}</div>`;
  return (
    `<div class="row cap"><span>Veille</span><span>État</span><span>Fréquence</span><span>Dernier relevé</span><span>Actions</span></div>` +
    filtered
      .map((m) => {
        let [s, t] = !m.enabled
          ? ["grey", "En pause"]
          : m.running
            ? ["blue", "En cours"]
            : m.error
              ? ["red", "Erreur"]
              : m.success
                ? ["mint", "Active"]
                : ["grey", "En attente"];
        return `<div class="row"><button class="plain target" data-a="detail:${m.id}">${mark(m.module)}<span><b>${e(m.name)}</b><small>${e([state.catalog[m.module].title, m.group].filter(Boolean).join(" · "))}</small></span></button><span><span class="pill ${s}" title="${e(m.error || t)}">${t}</span></span><span>${period(m.period)}</span><span title="${date(m.success)}">${ago(m.success)}</span><div class="line">${m.enabled ? action("check:" + m.id, "sync", "Vérifier maintenant", "", "plain") : ""}${action((m.enabled ? "pause:" : "resume:") + m.id, m.enabled ? "pause" : "play", m.enabled ? "Mettre en pause" : "Reprendre", "", "plain")}${action("detail:" + m.id, "go", "Voir le détail", "", "plain")}</div></div>`;
      })
      .join("")
  );
}
function eventList(list) {
  if (!list.length)
    return `<div class="blank">${icon("history")} Aucun changement enregistré. Le premier relevé sert de référence.</div>`;
  return list
    .map((v) => {
      const m = mon(v.mid);
      if (!m) return "";
      return `<button class="event" data-a="event:${v.id}">${mark(m.module)}<div><b>${e(m.name)}</b><small>${e(v.keys.join(", "))}</small></div><div class="diff"><del>${e(v.old)}</del>${icon("arrow")}<ins>${e(v.new)}</ins></div><small>${ago(v.ts)}</small>${icon("go")}</button>`;
    })
    .join("");
}
function history() {
  return `<div class="panel"><div class="head"><h2>Changements</h2><select id="filter" aria-label="Veille">${opt(0, "Toutes les veilles", !filter)}${state.monitors.map((m) => opt(m.id, m.name, filter === m.id)).join("")}</select></div>${eventList(events)}${events.length && events.length % 60 === 0 ? `<div class="head">${action("more", "", "Afficher la suite", "Afficher la suite")}</div>` : ""}</div>`;
}
const missing = (m) => m.keys.some((k) => !state.configured.includes(k));
function modules() {
  return `<p>${Object.keys(state.catalog).length} sources disponibles. Les modules avec clé utilisent vos propres accès.</p><div class="cards">${Object.values(
    state.catalog,
  )
    .map(
      (m) =>
        `<article class="panel"><div class="line">${mark(m.id)}<h2>${e(m.title)}</h2></div><p>${e(m.details)}</p><div class="head"><small>${missing(m) ? "Clé requise" : m.keys.length ? "Clé renseignée" : "Sans clé"}</small><div class="line">${m.keys.length || m.optional.length ? action("keys:" + m.id, "key", "Configurer " + m.title) : ""}${!missing(m) ? action("new:" + m.id, "add", "Suivre avec " + m.title, "Suivre", "soft") : ""}</div></div></article>`,
    )
    .join("")}</div>`;
}
function alerts() {
  const descriptions = {
    webhook:
      "Reçoit les anciennes et nouvelles valeurs au format JSON par HTTPS.",
    discord: "Publie un résumé dans le salon associé au webhook.",
    email: "Envoie les changements à une adresse avec votre serveur SMTP.",
  };
  return `<p>Configurez chaque canal, puis activez-le dans les veilles de votre choix.</p><div class="cards">${Object.keys(
    titles,
  )
    .map(
      (k) =>
        `<article class="panel"><h2>${titles[k]}</h2><p>${descriptions[k]}</p><div class="line">${action("channel:" + k, "edit", "Configurer " + titles[k], "Configurer")}${state.channels.includes(k) ? action("test:" + k, "play", "Envoyer un test", "Tester", "soft") : ""}</div></article>`,
    )
    .join(
      "",
    )}</div><div class="panel"><div class="head"><h2>Derniers envois</h2></div>${state.deliveries.map((d) => `<div class="head"><div>${e(mon(d.mid)?.name)} · ${titles[d.channel]}<small>${date(d.ts)}</small></div><span>${d.done ? "Envoyé" : e(d.error || "En attente")} ${d.due && d.tries ? "· Nouvel essai à " + date(d.due) : ""}</span></div>`).join("") || '<div class="blank">Aucun envoi enregistré.</div>'}</div>`;
}
function show(title, inner) {
  modal.innerHTML = `<div class="head"><h2>${e(title)}</h2>${action("close", "close", "Fermer", "", "plain")}</div><div class="box">${inner}<div class="error" role="alert"></div></div>`;
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
}
const buttons = (label) =>
  `<div class="end">${action("close", "", "Annuler", "Annuler")}<button class="primary">${label}</button></div>`;
const check = (name, val, on, label) =>
  `<label class="tick"><input type="checkbox" name="${name}" value="${e(val)}" ${on ? "checked" : ""}>${e(label)}</label>`;
function editor(code = "web", m = {}, fields = []) {
  const mod = state.catalog[code],
    fixed = !!m.id;
  show(
    fixed ? "Modifier la veille" : "Nouvelle veille",
    `<form id="editor" data-id="${m.id || ""}"><label>Module<select id="module" name="module" ${fixed ? "disabled" : ""}>${Object.values(
      state.catalog,
    )
      .map((c) =>
        opt(
          c.id,
          c.title + (missing(c) ? " · clé requise" : ""),
          c.id === code,
        ),
      )
      .join("")}</select></label><p>${e(mod.details)}</p>
 ${
   missing(mod) && !fixed
     ? `<div class="notice">Accès requis pour ce module. ${action("keys:" + code, "key", "Configurer la clé", "Configurer la clé")}</div>`
     : `
 <label>${code === "web" ? "Adresse de la page" : "Cible"}<input name="target" required placeholder="${e(mod.hint)}" value="${e(m.target || (["tiktok", "strava"].includes(code) ? "me" : ""))}" ${fixed ? "readonly" : ""}></label>
 ${code === "web" ? `<label>Sélecteurs CSS facultatifs<textarea name="selectors" rows="2" placeholder=".prix&#10;#disponibilite" ${fixed ? "readonly" : ""}>${e((m.selectors || []).join("\n"))}</textarea></label><small>Un par ligne, cinq maximum. Laissez vide pour suivre le texte de la page.</small>` : ""}
 <label>Nom de la veille<input name="name" maxlength="90" value="${e(m.name)}" placeholder="Par défaut, le nom de la cible"></label>
 <div class="two"><label>Groupe<input name="group" list="groups" maxlength="60" placeholder="Facultatif" value="${e(m.group)}"></label><datalist id="groups">${[...new Set(state.monitors.map((v) => v.group))].map((s) => opt(s, s)).join("")}</datalist>
 <label>Vérifier toutes les<select name="period">${state.periods.map((p) => opt(p, period(p), p === (m.period || 60))).join("")}</select></label></div>
 ${code !== "web" ? check("media", "1", m.media, "Archiver les avatars disponibles") : ""}
 <h3>Notifications</h3><div class="line wrap">${[...new Set([...state.channels, ...(m.notify || [])])].map((k) => check("notify", k, m.notify?.includes(k), titles[k])).join("") || "<small>Aucun canal configuré. Vous pourrez en ajouter dans Notifications.</small>"}</div>
 ${fields.length ? `<h3>Champs déclenchant une alerte</h3><small>Aucune sélection signifie tous les champs.</small><div class="line wrap">${[...new Set([...fields, ...m.fields, ...(m.media ? ["@image"] : [])])].map((k) => check("fields", k, m.fields.includes(k), k)).join("")}</div>` : ""}
 ${buttons(fixed ? "Enregistrer" : "Créer la veille")}`
 }</form>`,
  );
}

function settings(title, fields, help) {
  const labels = {
    WEBHOOK: "Adresse HTTPS du webhook",
    DISCORD: "URL du webhook Discord",
    EMAIL: "Adresse destinataire",
    SMTP_FROM: "Adresse expéditrice",
    SMTP_HOST: "Serveur SMTP public",
    SMTP_PORT: "Port 465 (TLS) ou 587 (STARTTLS)",
    SMTP_LOGIN: "Identifiant SMTP",
    SMTP_PASSWORD: "Mot de passe SMTP",
  };
  show(
    title,
    `<form id="settings"><p>${e(help)}</p>${fields.map((k) => `<label>${e(labels[k] || k) + (Object.values(state.catalog).some((m) => m.optional.includes(k)) ? " (facultatif)" : "")}<input name="${k}" type="${["EMAIL", "SMTP_HOST", "SMTP_PORT", "SMTP_FROM"].includes(k) ? "text" : "password"}" autocomplete="new-password" placeholder="${state.configured.includes(k) ? "Déjà renseigné · laisser vide pour conserver" : k === "SMTP_PORT" ? "465" : "À renseigner"}"></label>${state.configured.includes(k) ? check("remove", k, false, "Supprimer la valeur enregistrée") : ""}`).join("")}<p>Les secrets enregistrés ne sont jamais réaffichés.</p>${buttons("Enregistrer")}</form>`,
  );
}
function details(data) {
  return (
    Object.entries(data)
      .map(
        ([k, v]) =>
          `<details><summary>${e(k)}</summary><pre>${str(v)}</pre></details>`,
      )
      .join("") || "<p>En attente du premier relevé.</p>"
  );
}
function picture(key) {
  return key
    ? `<img class="avatar" alt="Image archivée" src="/api/images/${e(key)}">`
    : "";
}
async function detail(id) {
  const r = await api("monitors/" + id),
    m = r.monitor;
  show(
    m.name,
    `<div class="line">${mark(m.module)}<b>${e(state.catalog[m.module].title)}</b></div><p>${e(m.target)}</p>${m.error ? `<div class="notice">${e(m.error)}</div>` : ""}
 <p>Dernière réussite · ${date(m.success)}<br>Prochaine vérification · ${m.enabled ? date(m.due) : "En pause"}</p>
 <div class="line wrap">${action("edit:" + id, "edit", "Modifier", "Modifier")}<a class="btn" href="/api/export.zip?mid=${id}">${icon("export")} Export ZIP</a>${action("delete:" + id, "trash", "Supprimer", "Supprimer", "danger")}</div>
 <h3>Dernier relevé</h3>${picture(r.picture)}${details(r.data)}
 <h3>Changements récents</h3>${eventList(r.events.slice(0, 8))}${r.events.length ? action("hist:" + id, "history", "Tout voir", "Tout voir", "plain link") : ""}`,
  );
}
async function eventView(id) {
  const v = await api("events/" + id);
  show(
    mon(v.mid)?.name || "Changement",
    `<p>${date(v.ts)}</p>${picture(v.picture)}${Object.entries(v.diff)
      .map(
        ([k, d]) =>
          `<h3>${e(k)}</h3><small>Avant</small><pre class="minus">${str(d.old)}</pre><small>Après</small><pre class="plus">${str(d.new)}</pre>`,
      )
      .join(
        "",
      )}<h3>Relevé complet</h3>${details(v.data)}${action("detail:" + v.mid, "eye", "Ouvrir la veille", "Ouvrir la veille", "plain link")}`,
  );
}
function reset() {
  view = "dashboard";
  search = group = status = "";
  filter = 0;
  events = [];
}
document.addEventListener("click", async (ev) => {
  const b = ev.target.closest("button[data-a]");
  if (!b || busy) return;
  const [a, k] = b.dataset.a.split(":");
  busy = true;
  try {
    if (a === "logout") {
      await api("logout", {});
      reset();
      login();
      return;
    }
    if (a === "close") {
      modal.close();
      return;
    }
    if (a === "nav" || a === "hist") {
      modal.close();
      reset();
      view = a === "hist" ? "history" : k;
      if (a === "hist") filter = +k;
      await refresh();
      window.scrollTo(0, 0);
      return;
    }
    if (a === "refresh") {
      await refresh();
      toast("Données actualisées");
      return;
    }
    if (a === "clear") {
      reset();
      render();
      return;
    }
    if (a === "new") {
      editor(k);
      return;
    }
    if (a === "detail") {
      await detail(k);
      return;
    }
    if (a === "event") {
      await eventView(k);
      return;
    }
    if (a === "edit") {
      const r = await api("monitors/" + k);
      editor(r.monitor.module, r.monitor, Object.keys(r.data));
      return;
    }
    if (a === "keys") {
      const m = state.catalog[k];
      settings(
        m.title,
        [...m.keys, ...m.optional],
        m.details +
          " Saisissez les jetons seuls, sans préfixe. " +
          (m.keys.length && m.optional.length
            ? "Pour renouveler automatiquement un jeton refusé, complétez aussi les champs facultatifs."
            : ""),
      );
      return;
    }
    if (a === "channel") {
      settings(
        titles[k],
        k === "email"
          ? [
              "EMAIL",
              "SMTP_HOST",
              "SMTP_PORT",
              "SMTP_FROM",
              "SMTP_LOGIN",
              "SMTP_PASSWORD",
            ]
          : [k.toUpperCase()],
        "Les alertes sont activées séparément dans chaque veille.",
      );
      return;
    }
    if (a === "test") {
      await api("test/" + k, {});
      toast("Test envoyé");
      return;
    }
    if (a === "more") {
      const next = await api(
        "events?mid=" + filter + "&before=" + events.at(-1).id,
      );
      if (!next.length) {
        b.remove();
        toast("Fin de l’historique");
      } else {
        events.push(...next);
        render();
      }
      return;
    }
    if (a === "delete") {
      show(
        "Supprimer cette veille ?",
        `<p>La veille « ${e(mon(k).name)} », ses relevés et son historique seront définitivement supprimés.</p><div class="end">${action("close", "", "Annuler", "Annuler")}${action("confirm:" + k, "trash", "Supprimer définitivement", "Supprimer définitivement", "danger")}</div>`,
      );
      return;
    }
    if (["confirm", "pause", "resume", "check"].includes(a)) {
      await api("monitors/" + k + "/" + (a === "confirm" ? "delete" : a), {});
      modal.close();
      if (a === "confirm") reset();
      await refresh();
      toast(
        {
          check: "Vérification programmée",
          resume: "Veille réactivée",
          pause: "Veille en pause",
          confirm: "Veille supprimée",
        }[a],
      );
    }
  } catch (err) {
    error(err);
  } finally {
    busy = false;
  }
});
document.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  if (busy) return;
  const form = ev.target,
    data = new FormData(form),
    obj = Object.fromEntries(data);
  busy = true;
  try {
    if (form.id === "login") {
      await api("login", obj);
      await refresh();
      return;
    }
    if (form.id === "editor") {
      const values = {
        ...obj,
        module: $("#module").value,
        period: +obj.period,
        selectors: (obj.selectors || "")
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
        notify: data.getAll("notify"),
        media: data.has("media"),
        fields: data.getAll("fields"),
      };
      await api(
        "monitors" + (form.dataset.id ? "/" + form.dataset.id : ""),
        values,
      );
      reset();
    } else if (form.id === "settings") {
      const updates = Object.fromEntries(
        [...data].filter(([k, v]) => k !== "remove" && v),
      );
      for (const k of data.getAll("remove")) updates[k] = "";
      await api("settings", updates);
    }
    modal.close();
    await refresh();
    toast(
      form.id === "editor" && !form.dataset.id
        ? "Veille créée · premier relevé programmé"
        : "Modifications enregistrées",
    );
  } catch (err) {
    error(err);
  } finally {
    busy = false;
  }
});
document.addEventListener("input", (ev) => {
  if (ev.target.id === "search") {
    search = ev.target.value;
    $("#rows").innerHTML = rows();
  }
});
document.addEventListener("change", async (ev) => {
  const { id, value } = ev.target;
  if (id === "module") editor(value);
  if (id === "group" || id === "status") {
    if (id === "group") group = value;
    else status = value;
    $("#rows").innerHTML = rows();
  }
  if (id === "filter") {
    filter = +value;
    try {
      await refresh();
    } catch (err) {
      error(err);
    }
  }
});
refresh().catch(error);
setInterval(async () => {
  if (
    !state ||
    busy ||
    modal.open ||
    document.hidden ||
    view !== "dashboard" ||
    ["INPUT", "SELECT"].includes(document.activeElement.tagName)
  )
    return;
  try {
    const data = await api("state");
    if (
      state &&
      !busy &&
      !modal.open &&
      view === "dashboard" &&
      !["INPUT", "SELECT"].includes(document.activeElement.tagName)
    ) {
      state = data;
      const y = window.scrollY;
      render();
      window.scrollTo(0, y);
    }
  } catch (err) {
    error(err);
  }
}, 12000);
