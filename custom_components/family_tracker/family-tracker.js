// Family Tracker 1.2.1. Lovelace resource, optional local profile preference, no external imports.
const labels = {
  manage: "Gérer les profils|Manage profiles",
  activeProfiles: "Profils actifs|Active profiles",
  archivedProfiles: "Profils archivés|Archived profiles",
  rename_profile: "Renommer|Rename",
  archive_profile: "Archiver|Archive",
  restore_profile: "Réactiver|Reactivate",
  delete_profile: "Supprimer définitivement|Delete permanently",
  archiveInfo:
    "Ce profil sera masqué pour tout le monde. Vous pourrez le réactiver avec son historique.|Hide this profile for everyone. You can reactivate it with its history.",
  eraseInfo:
    "Le profil, ses activités et ses notes seront supprimés. Cette action est irréversible. Les sauvegardes existantes seront conservées.|This permanently deletes the profile, activities and notes. Existing backups are kept.",
  count: "Nombre d’activités|Activity count",
  exactName:
    "Saisissez le nom exact du profil pour confirmer|Enter the exact profile name to confirm",
  copyAll: "Sauvegarder et télécharger tous les profils|Back up and download all profiles",
  already_open:
    "Terminez les activités en cours avant d’archiver ce profil.|Finish ongoing activities before archiving this profile.",
  changed:
    "Le profil a changé. Vérifiez la liste avant de réessayer.|Profile changed. Check the list before trying again.",
  uncertain:
    "Réponse non reçue. Vérifiez la liste des profils.|No response. Check the profile list.",
  download: "Téléchargement demandé|Download requested",
  verified: "Copie vérifiée|Verified backup",
  backup: "Sauvegarder la base|Back up database",
  export_csv: "Exporter le profil en CSV|Export profile as CSV",
  privateFile:
    "Fichier privé. Conserver uniquement sur un appareil chiffré.|Private file. Keep only on an encrypted device.",
  ambiguous:
    "Heure répétée au changement d’heure. Choisissez une heure non ambiguë.|Repeated time during clock change. Choose an unambiguous time.",
  baby: "Bébé|Baby",
  health: "Grossesse et santé|Pregnancy & health",
  history: "Historique|History",
  stats: "Statistiques|Statistics",
  profile: "Profil|Profile",
  pin: "Ouvrir ce profil par défaut|Open this profile by default",
  unpin: "Retirer le profil par défaut|Clear default profile",
  preferenceError: "Impossible de modifier le choix sur cet appareil.|Could not change the preference on this device.",
  select: "Choisir un profil|Choose a profile",
  create_profile: "Créer un profil|Create profile",
  label: "Nom du profil|Profile name",
  left: "Gauche|Left",
  right: "Droit|Right",
  nursing: "Tétée|Nursing",
  pump: "Tire-lait|Pump",
  bottle: "Biberon|Bottle",
  contraction: "Contraction|Contraction",
  movements: "Mouvements fœtaux|Movements",
  blood_pressure: "Pression artérielle|Blood pressure",
  diaper: "Couche|Diaper",
  sleep: "Sommeil|Sleep",
  urine: "Urine|Wet",
  stool: "Selles|Dirty",
  both: "Urine et selles|Both",
  breast: "Lait maternel|Breast milk",
  formula: "Préparation commerciale pour nourrissons|Formula",
  mixed: "Lait maternel et préparation|Mixed",
  feed: "Dernier boire|Last feed",
  change: "Dernière couche|Last diaper",
  side: "Côté|Side",
  lastSide: "Dernier sein offert|Last breast",
  milk_type: "Type de lait|Milk type",
  contents: "Contenu|Contents",
  start: "Démarrer|Start",
  stop: "Terminer|Finish",
  wake: "Réveillé|Wake up",
  nap: "Endormi|Fall asleep",
  add: "Ajouter|Add",
  undo: "Annuler le dernier mouvement|Undo last",
  today: "Aujourd’hui|Today",
  days: "jours|days",
  expressed: "Lait exprimé|Pumped",
  drunk: "Lait bu au biberon|Bottle intake",
  feeds: "Boires|Feeds",
  diapers: "Couches|Diapers",
  flow: "En cours|In progress",
  volume_ml: "Volume (mL)|Volume (mL)",
  pulse: "Pouls (bpm)|Pulse (bpm)",
  note: "Note|Note",
  systolic: "Systolique (mmHg)|Systolic (mmHg)",
  diastolic: "Diastolique (mmHg)|Diastolic (mmHg)",
  save: "Enregistrer|Save",
  cancel: "Annuler|Cancel",
  confirm: "Confirmer la suppression|Confirm deletion",
  remove: "Supprimer|Delete",
  edit: "Modifier|Edit",
  deleting:
    "L’entrée et ses éléments seront retirés du journal.|This removes the entry and its children from history.",
  at: "Heure|Time",
  begin: "Début|Start",
  end_at: "Fin|End",
  past: "Saisie passée|Past entry",
  all: "Toutes les activités|All activities",
  type: "Activité|Activity",
  next: "Suivante|Next",
  prev: "Précédente|Previous",
  from: "Du|From",
  to: "Au (exclu)|Until (excluded)",
  apply: "Filtrer|Filter",
  empty: "Aucune activité|No activity",
  loading: "Chargement…|Loading…",
  sending: "Enregistrement…|Saving…",
  ok: "Enregistré|Saved",
  refresh: "Actualiser|Refresh",
  retry: "Réessayer|Retry",
  offline: "Hors connexion|Offline",
  unknown: "Réponse non reçue. Réessayez la même commande.|No response. Retry the same command.",
  failed: "Lecture impossible. Actualisez.|Cannot load. Refresh.",
  denied: "Accès refusé.|Access denied.",
  invalid: "Vérifiez les valeurs et les heures.|Check values and times.",
  stale:
    "Séance modifiée. Vérifiez les données actualisées.|Session changed. Review the refreshed data.",
  rejected: "Commande refusée. Vérifiez les données.|Command rejected. Check your input.",
  older:
    "Historique modifié. Revenez à la première page.|History changed. Return to the first page.",
  interval: "Intervalle|Interval",
  mean: "Moyenne|Average",
  last: "Dernière activité|Last activity",
  optional: "facultatif|optional",
  first: "Première page|First page",
  entry: "Entrée|Entry",
  segment: "Segment|Segment",
  movement: "Mouvement|Movement",
  add_at: "Ajouter à|Add at",
  switch: "Changer de sein|Switch breast",
  flip: "Inverser les côtés|Swap sides",
  range: "Période|Period",
  summary: "Bilan|Summary",
  wait: "Patientez avant de quitter.|Wait before leaving.",
  back: "Retour|Back",
  noData: "Aucune donnée pour cette période|No data in this period",
  daily: "Par jour|By day",
  more: "Autres soins|More care",
  timeZone: "Heures du téléphone|Phone times",
  feeding: "Boire|Feed",
  sleep_start: "Début du dodo|Sleep start",
  simple: "Mode simple|Simple mode",
  advanced: "Mode avancé|Advanced mode",
  nowFeed: "Noter un boire|Log a feed",
  nowSleep: "Noter le début du dodo|Log sleep start",
  instant: "Heure seulement|Time only",
  feedShort: "Boire|Feed",
};
const kinds = [
  "nursing",
  "bottle",
  "feeding",
  "sleep_start",
  "diaper",
  "sleep",
  "pump",
  "contraction",
  "movements",
  "blood_pressure",
];
const paths = {
  manage:
    "M9 3h6l1 3 3 1 2 5-2 5-3 1-1 3H9l-1-3-3-1-2-5 2-5 3-1z M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  baby: "M5 7a8 8 0 1 0 14 0C16 3 9 2 8 5c-1 4 5 4 5 1 M9 12h.1M15 12h.1M10 16q2 2 4 0",
  health: "M3 12h5l2-6 4 12 2-6h5 M5 8C2 2 10 1 12 6c2-5 10-4 7 2 M6 16l6 5 6-5",
  history: "M3 5v5h5M4 9a9 9 0 1 1 1 8M12 7v5l4 2",
  stats: "M4 20V9h4v11zM10 20V4h4v16zM16 20v-7h4v7z",
  bottle:
    "M9 9h6q2 0 2 2v9q0 2-2 2H9q-2 0-2-2v-9q0-2 2-2zM8 6h8v3H8zM10 6V4a2 2 0 0 1 4 0v2M7 13h4M7 17h3",
  sleep: "M21 14a9 9 0 0 1-11-11 9.5 9.5 0 1 0 11 11z",
  nursing: "M12 2C10 6 5 11 5 15a7 7 0 0 0 14 0C19 11 14 6 12 2zM9 15q0 3 3 3",
  diaper: "M3 6h18v5q0 9-9 9t-9-9zM3 10h18M4 13q5 0 5 6M20 13q-5 0-5 6",
  pump: "M5 3l9 4v4l-9 4zM14 9h5v5M10 14v7h8v-7h-6M14 17h4",
  refresh: "M20 4v6h-6M19 9a8 8 0 1 0 0 7",
  plus: "M5 12h14M12 5v14",
  check: "M4 12l5 5L20 6",
  clock: "M12 3a9 9 0 1 1-.01 0M12 7v5l4 2",
  edit: "M4 16L17 3l4 4L8 20l-5 1zM14 6l4 4",
  remove: "M4 6h16M9 6V3h6v3M6 7l1 14h10l1-14M10 10v7M14 10v7",
};
const icon = (k) =>
  paths[k] ? `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[k]}"/></svg>` : "";
const esc = (v) =>
  String(v ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const pad = (n) => String(n).padStart(2, "0");
const duration = (s) =>
  [Math.floor(s / 3600), Math.floor(s / 60) % 60, Math.floor(s) % 60].map(pad).join(":");
const local = (v) => {
  const d = new Date(v);
  return new Date(+d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 19);
};
const uuid = () =>
  Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");
const style = `
:host{display:block;--bg:#f5f7fa;--tile:white;--ink:#172e3a;--sub:#526472;--edge:#d7e0e6;--pine:#11665d;--mint:#daf1e9;--blue:#e3eaff;--navy:#344683;--sand:#faead8;--brown:#834318;--red:#a92d3c;color:var(--ink);font:normal 15px/1.4 system-ui,-apple-system,sans-serif}
:host([dark]){--bg:#111a21;--tile:#1b2932;--ink:#eff4f6;--sub:#b5c6ce;--edge:#394951;--pine:#98e9cf;--mint:#183f3b;--blue:#253350;--navy:#c0caff;--sand:#452f22;--brown:#ffc89e;--red:#ffadb4}
*{box-sizing:border-box}ha-card{display:block;background:var(--bg);color:inherit;border:0;box-shadow:none;border-radius:20px;container-type:inline-size}
main{padding:12px;max-width:950px;margin:auto}button,select,input,textarea{font:inherit;color:inherit;background:var(--tile);border:1px solid var(--edge);min-width:0;border-radius:13px;padding:9px;min-height:46px;font-size:16px}
button{font-size:14px;font-weight:650;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;touch-action:manipulation;min-width:46px}
button:active{transform:scale(.98)}:disabled{opacity:.6;cursor:default}:focus-visible{outline:3px solid var(--pine);outline-offset:2px}
svg{flex:none;width:21px;height:21px;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:1.8}
header,.row,nav,.grid,.stack,.quick{display:grid;gap:9px;align-items:stretch;min-width:0}
header{grid-template-columns:minmax(0,1fr) auto auto auto;align-items:center}header select{font-weight:700;width:100%;border-color:transparent;background:var(--tile)}
nav{margin:12px 0 0;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px}
nav button{border:0;background:transparent;flex-direction:column;color:var(--sub);font-size:12px;line-height:1.15;padding:7px 0;gap:4px;min-width:0}
nav [aria-pressed=true],.mint{background:var(--mint);color:var(--pine);border-color:transparent}
.status{font-size:13px;min-height:23px;display:flex;align-items:center;gap:7px;justify-content:center;color:var(--pine);padding:2px}
.error,.danger{color:var(--red)}.status.error{padding:9px;background:var(--tile);border-radius:12px;margin:8px 0}
h2,h3,p{margin:0}h2{font-size:21px;letter-spacing:-.5px}h3{font-size:16px}
small,.muted{font-size:13px;color:var(--sub)}.row{grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}
.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.stack{gap:12px;align-content:start}
.tile,.panel{background:var(--tile);border:1px solid var(--edge);padding:13px;border-radius:18px;min-width:0;overflow-wrap:anywhere}
.tile{display:grid;gap:4px;padding:11px}.tile b{font-size:18px;letter-spacing:-.4px}
.caption{display:flex;align-items:center;gap:6px;color:var(--sub);font-size:13px;font-weight:550}
.caption svg{width:17px;height:17px}.quick{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.quick button{flex-direction:column;min-height:75px;padding:7px 2px;font-size:14px;line-height:1.2}
.quick svg{width:25px;height:25px}.sand{background:var(--sand);color:var(--brown);border-color:transparent}
.blue{background:var(--blue);color:var(--navy);border-color:transparent}
.primary{background:var(--pine);color:var(--tile);border-color:transparent}
.wide{grid-column:1/-1}.big{min-height:57px;font-size:16px}.spread{display:flex;align-items:center;gap:8px;justify-content:space-between;flex-wrap:wrap}
time{font-variant-numeric:tabular-nums;font-weight:700;letter-spacing:.3px}
label{display:grid;gap:4px;min-width:0;color:var(--sub);font-size:14px}
label>*{width:100%;color:var(--ink);max-width:100%}
dialog summary{cursor:pointer;padding:14px 0;font-weight:700}
dialog .profileName{overflow-wrap:anywhere;white-space:pre-wrap}
dialog button.erase{color:white;background:#ac1733}
dialog{color:var(--ink);background:var(--bg);border:0;border-radius:22px;padding:18px;width:min(410px,96%);max-height:90dvh;overflow:auto;box-shadow:0 12px 55px #0003}
dialog::backdrop{background:#09172288}form .buttons{position:sticky;bottom:-18px;background:var(--bg);padding:10px 0}
.bar{background:var(--edge);border-radius:8px;height:9px;overflow:hidden}.bar div{background:var(--pine);height:100%}
@container(min-width:680px){main{padding:24px}.columns{grid-template-columns:1fr 1fr;gap:20px}nav button{flex-direction:row;font-size:15px;padding:12px}nav{gap:10px}.quick button{min-height:98px}.tile{padding:16px}}
@container(max-width:342px){main{padding:8px}.quick button,nav button{font-size:12px}.caption{font-size:12px}.tile b{font-size:16px}.row,.grid{gap:6px}}
`;

class FamilyTracker extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML =
      `<style>${style}</style><ha-card><main></main><dialog aria-labelledby="heading"></dialog></ha-card>`;
    this.main = this.shadowRoot.querySelector("main");
    this.modal = this.shadowRoot.querySelector("dialog");
    this.modal.addEventListener("close", () => {
      if (!this.modal.open) this.modal.replaceChildren();
    });
    this.reset();
    this.main.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (b && !b.disabled) this.act(b.dataset.action);
    });
    this.main.addEventListener("change", (e) => {
      if (e.target.id === "profile") this.choose(e.target.value);
    });
    this.visibility = () => {
      if (!document.hidden) {
        this.tick();
        this.refresh();
      }
    };
  }
  get simple() {
    return this.selectedSimple ?? this.defaultSimple;
  }
  setConfig(config) {
    this.defaultSimple = config.mode === "simple";
    this.defaultLanguage = config.language;
    this.languageOverride = null;
    if (this.h) this.hass = this.h;
  }
  applyLanguage(language) {
    this.langIndex = /^fr(?:[-_]|$)/i.test(language) ? 0 : 1;
    this.lang = this.langIndex ? "en" : "fr";
  }
  getCardSize() {
    return 11;
  }
  reset() {
    this.epoch = (this.epoch || 0) + 1;
    this.archive = [];
    this.profiles = [];
    this.pid = "";
    this.tab = "baby";
    this.pending = null;
    this.data = null;
    this.page = null;
    this.report = null;
    this.window = "7d";
    this.filters = {};
    this.cursors = [null];
    this.notice = "";
    this.lastTap = null;
    this.busy = false;
    this.fetching = false;
    this.modal.close();
    this.modal.replaceChildren();
  }
  set hass(h) {
    const changed = this.h?.user?.id !== h.user?.id || this.admin !== h.user?.is_admin;
    const connected = h.connected !== false && h.connection?.connected !== false;
    const previous = this.langIndex;
    if (changed) this.languageOverride = null;
    this.applyLanguage(
      this.languageOverride || this.defaultLanguage || h.locale?.language || h.language || "en",
    );
    const update = this.online !== connected || previous !== this.langIndex || changed;
    this.h = h;
    this.online = connected;
    this.admin = h.user?.is_admin === true;
    this.toggleAttribute(
      "dark",
      h.themes?.darkMode ?? matchMedia("(prefers-color-scheme:dark)").matches,
    );
    if (changed) {
      this.reset();
      this.selectedSimple = undefined;
      this.modeKey = h.user?.id ? "family_tracker.mode." + h.user.id : "";
      this.defaultId = "";
      this.preferenceKey = h.user?.id ? "family_tracker.default." + h.user.id : "";
      try {
        const mode = this.modeKey && localStorage.getItem(this.modeKey);
        if (mode === "simple" || mode === "advanced") this.selectedSimple = mode === "simple";
        if (this.preferenceKey) this.defaultId = localStorage.getItem(this.preferenceKey) || "";
      } catch {
        // Storage may be disabled in a private browser.
      }
      this.restoreDefault = !!this.defaultId;
    }
    if (update) {
      if (!connected && this.modal.open)
        this.modal.querySelector('[role="alert"]').textContent = this.t("offline");
      this.render();
      this.refresh();
    }
  }
  connectedCallback() {
    this.clock = setInterval(() => this.tick(), 1000);
    this.poll = setInterval(() => {
      if (document.hidden || this.busy || !this.online) return;
      if (["baby", "health"].includes(this.tab) && !this.modal.open) this.refresh(true);
      else if (!this.admin && !this.checking) {
        const epoch = this.epoch;
        this.checking = true;
        this.api("list_profiles", {})
          .catch((err) => {
            if (epoch === this.epoch && err?.translation_key === "admin_required") {
              this.reset();
              this.notice = "denied";
              this.render();
            }
          })
          .finally(() => (this.checking = false));
      }
    }, 6000);
    document.addEventListener("visibilitychange", this.visibility);
    this.refresh();
  }
  disconnectedCallback() {
    clearTimeout(this.ack);
    clearInterval(this.clock);
    clearInterval(this.poll);
    document.removeEventListener("visibilitychange", this.visibility);
    this.modal.close();
    this.epoch++;
    this.fetching = false;
    this.busy = false;
  }
  t(key) {
    return labels[key]?.split("|")[this.langIndex] ?? key;
  }
  button(action, text, cls = "", svg = "", disabled = false) {
    return `<button type="button" data-action="${esc(action)}" class="${cls}" ${!text ? `aria-label="${esc(this.t(action))}"` : ""} ${disabled ? "disabled" : ""}>${icon(svg)}${esc(text)}</button>`;
  }
  async api(service, service_data) {
    let timer;
    try {
      const result = await Promise.race([
        this.h.callApi("POST", "family_tracker", { service, service_data }).catch((err) => {
          if ([401, 403].includes(err?.status_code ?? err?.status))
            throw { translation_key: "admin_required" };
          throw err;
        }),
        new Promise((_, reject) => (timer = setTimeout(() => reject(new Error()), 15000))),
      ]);
      if (result?.error) throw { translation_key: result.error };
      if (!result?.response) throw new Error();
      return result.response;
    } finally {
      clearTimeout(timer);
    }
  }
  saveDefault(id) {
    try {
      if (id) localStorage.setItem(this.preferenceKey, id);
      else if (localStorage.getItem(this.preferenceKey) === this.defaultId)
        localStorage.removeItem(this.preferenceKey);
      this.defaultId = id;
      this.notice = "";
    } catch {
      this.notice = "preferenceError";
    }
  }
  choose(id) {
    if (this.busy || this.pending) return;
    const profiles = this.profiles;
    this.reset();
    this.profiles = profiles;
    this.pid = id;
    this.render();
    this.refresh();
  }
  updateProfiles(result) {
    this.profiles = result.profiles.filter((p) => !p.archived_at);
    this.archive = this.admin ? result.profiles.filter((p) => p.archived_at) : [];
    if (this.defaultId && !this.profiles.some((p) => p.id === this.defaultId))
      this.saveDefault("");
    if (this.pid && !this.profiles.some((p) => p.id === this.pid)) {
      this.choose("");
      return false;
    }
    return true;
  }
  async refresh(syncProfiles = false) {
    if (
      !this.isConnected ||
      !this.online ||
      !this.h?.user ||
      this.busy ||
      this.fetching ||
      this.modal.open
    )
      return;
    const seq = ++this.epoch;
    this.fetching = true;
    const profile_id = this.pid;
    try {
      if (profile_id && syncProfiles) {
        const list = await this.api("list_profiles", {});
        if (seq !== this.epoch || !this.updateProfiles(list)) return;
      }
      const read = (s, d = {}) => this.api(s, { profile_id, ...d });
      const result = !profile_id
        ? await this.api("list_profiles", {})
        : this.tab === "history"
          ? await read("event_history", {
              ...this.filters,
              limit: 10,
              ...(this.cursors.at(-1) ? { cursor: this.cursors.at(-1) } : {}),
            })
          : this.tab === "stats"
            ? await read("event_stats", { window: this.window })
            : await read("dashboard");
      if (seq !== this.epoch) return;
      if (!profile_id) {
        this.updateProfiles(result);
        if (this.restoreDefault) {
          this.restoreDefault = false;
          if (this.defaultId) return this.choose(this.defaultId);
        }
      } else if (this.tab === "history") this.page = result;
      else if (this.tab === "stats") this.report = result;
      else {
        this.data = result;
        this.anchor = performance.now();
      }
      if (["failed", "loading", "older", "denied"].includes(this.notice)) this.notice = "";
    } catch (err) {
      if (seq !== this.epoch) return;
      if (err?.translation_key === "admin_required") {
        this.reset();
        this.notice = "denied";
        this.render();
        return;
      }
      if (["profile_archived", "profile_not_found"].includes(err?.translation_key)) {
        this.choose("");
        return;
      }
      this.notice = err?.translation_key === "invalid_cursor" ? "older" : "failed";
    } finally {
      if (seq === this.epoch) {
        this.fetching = false;
        if (!this.modal.open) this.render();
      }
    }
  }
  async write(service, args) {
    if (!this.online || !this.h?.user || this.busy) return;
    if (!this.pending)
      this.pending = {
        service,
        args: {
          ...(service === "create_profile" ? {} : { profile_id: this.pid }),
          ...args,
          request_id: uuid(),
        },
      };
    const request = this.pending,
      seq = ++this.epoch;
    this.busy = true;
    this.fetching = false;
    this.notice = "";
    this.modal.close();
    this.modal.replaceChildren();
    this.render();
    try {
      const result = await this.api(request.service, request.args);
      if (this.epoch !== seq) return;
      this.pending = null;
      this.notice = "ok";
      clearTimeout(this.ack);
      this.ack = setTimeout(() => {
        if (this.notice === "ok") {
          this.notice = "";
          this.main.querySelector(".status:not(.error)")?.replaceChildren();
        }
      }, 3500);
      this.cursors = [null];
      this.page = null;
      if (request.service === "create_profile") {
        this.profiles.push(result.profile);
        this.pid = result.profile.id;
        this.tab = "baby";
      }
    } catch (err) {
      if (this.epoch !== seq) return;
      if (
        err?.translation_key ||
        ["invalid_format", "service_validation_error", "unauthorized", "not_found"].includes(
          err?.code,
        )
      ) {
        this.pending = null;
        const key = err.translation_key;
        if (key === "admin_required" || err.code === "unauthorized") {
          this.reset();
          this.notice = "denied";
          this.render();
          return;
        }
        this.notice = ["stale_revision", "event_missing", "already_open", "not_open"].includes(key)
          ? "stale"
          : key?.startsWith("invalid_") || key === "overlap"
            ? "invalid"
            : "rejected";
        this.cursors = [null];
        this.page = null;
      }
    } finally {
      if (this.epoch === seq) {
        this.busy = false;
        if (!this.pending) await this.refresh();
        if (!this.fetching) this.render();
      }
    }
  }
  tick() {
    if (!this.data) return;
    const now = Date.parse(this.data.as_of_utc) + performance.now() - this.anchor;
    for (const el of this.main.querySelectorAll("time[data-start]"))
      el.textContent = duration(Math.max(0, (now - Number(el.dataset.start)) / 1000));
  }
  timer(e) {
    return `<time data-start="${Date.parse(e.start_utc)}">${duration(e.duration_seconds)}</time>`;
  }
  date(at, full = false) {
    if (!at) return "–";
    if (!full && this.data)
      full =
        this.data.as_of_utc.slice(0, 10) !== new Date(at).toISOString().slice(0, 10) &&
        Math.abs(Date.parse(this.data.as_of_utc) - Date.parse(at)) > 86400000;
    return new Date(at).toLocaleString(this.langIndex ? "en-CA" : "fr-CA", {
      ...(full ? { month: "short", day: "numeric" } : {}),
      hour: "2-digit",
      minute: "2-digit",
      hourCycle: "h23",
      timeZone: this.h.config.time_zone,
    });
  }
  render() {
    if (!this.h) return;
    const t = (k) => this.t(k),
      b = (...a) => this.button(...a);
    if (!this.h?.user || this.notice === "denied") {
      this.main.innerHTML = `<p role="alert">${t("denied")}</p>`;
      return;
    }
    const focus = this.shadowRoot.activeElement;
    const blocked = this.busy || !!this.pending;
    const status = this.busy
      ? "sending"
      : !this.online
        ? "offline"
        : this.pending
          ? "unknown"
          : this.notice;
    const error = status && !["ok", "sending", "loading", "verified", "download"].includes(status);
    const tabs = ["baby", "health", "history", "stats"];
    const content = !this.pid
      ? `<div class="stack panel"><h2>${t("select")}</h2>${this.profiles.map((p, i) => b("pick:" + i, p.label, "big")).join("")}${this.admin ? b("create_profile", t("create_profile"), "primary big", "plus") : ""}</div>`
      : this.tab === "history"
        ? this.history()
        : this.tab === "stats"
          ? this.stats()
          : !this.data
            ? t("loading")
            : this.tab === "baby"
              ? this.baby()
              : this.health();
    this.main.innerHTML = `<header>
   <select id="profile" aria-label="${t("profile")}" ${blocked ? "disabled" : ""}><option value="">${t("select")}</option>${this.profiles.map((p) => `<option value="${esc(p.id)}" ${p.id === this.pid ? "selected" : ""}>${esc(p.label)}</option>`).join("")}</select>
   <button data-action="language" lang="${this.langIndex ? "fr" : "en"}" aria-label="${this.langIndex ? "Français" : "English"}">${this.langIndex ? "FR" : "EN"}</button>
   ${this.admin ? b("manage", "", "", "manage", blocked || !this.online) : ""}${b("refresh", "", "", "refresh", this.busy || !this.online)}</header>
   ${this.pid ? `<nav>${tabs.map((k) => `<button data-action="tab:${k}" aria-pressed="${k === this.tab}" ${blocked ? "disabled" : ""}>${icon(k)}${k === "health" ? (this.langIndex ? "Health" : "Santé") : k === "stats" ? "Stats" : t(k)}</button>`).join("")}</nav>` : ""}
   <div class="status ${error ? "error" : ""}" role="${error ? "alert" : "status"}">${status ? t(status) : ""}${this.pending && !this.busy && this.online ? b("retry", t("retry"), "primary") : ""}</div>
   <section ${blocked || !this.online ? "inert" : ""}>${content}
   ${this.pid && this.preferenceKey && this.tab === "baby" ? `<div class="stack panel">${b("defaultProfile", t(this.defaultId === this.pid ? "unpin" : "pin"))}</div>` : ""}
   ${this.admin && (this.tab === "history" || !this.pid) ? `<div class="stack panel">${b("backup", t("backup"))}${this.pid || this.archive.length ? b("export_csv", t("export_csv")) : ""}</div>` : ""}</section>`;
    if (focus?.dataset.action)
      this.main
        .querySelector(`[data-action="${focus.dataset.action}"]`)
        ?.focus({ preventScroll: true });
    else if (focus?.id === "profile")
      this.main.querySelector("#profile").focus({ preventScroll: true });
    this.tick();
  }
  openEvent(kind) {
    const e = this.data?.latest[kind];
    return e && e.end_utc === null ? e : null;
  }
  tile(title, value, sub = "", svg = "") {
    return `<div class="tile"><div class="caption">${icon(svg)}${this.t(title)}</div><b>${value}</b>${sub ? `<small>${sub}</small>` : ""}</div>`;
  }
  baby() {
    const d = this.data,
      l = d.latest,
      f = d.last_feed,
      n = this.openEvent("nursing"),
      s = this.openEvent("sleep"),
      p = this.openEvent("pump");
    const t = (k) => this.t(k),
      b = (...a) => this.button(...a),
      a = d.last_24h;
    const toggle = b("mode", t(this.simple ? "advanced" : "simple"));
    const bottle = b("bottle", t("bottle"), "mint", "bottle");
    const diapers = ["urine", "stool", "both"].map((k) => b(k, t(k), "sand", "diaper")).join("");
    if (this.simple) {
      const lastSleep = [l.sleep?.start_utc, l.sleep_start?.start_utc].filter(Boolean).sort().at(-1);
      return `<div class="stack">
        <div class="panel stack">
          ${this.line(t("feed"), this.date(f?.start_utc))}
          ${n ? b(n.last_side, t("stop") + " · " + t("nursing")) : b("feeding", t("nowFeed"), "mint big", "bottle")}
          ${bottle}
        </div>
        <div class="panel stack">
          ${this.line(t("change"), this.date(l.diaper?.start_utc))}
          <div class="quick">${diapers}</div>
        </div>
        <div class="panel stack">
          ${this.line(t("sleep_start"), this.date(lastSleep))}
          ${s ? b("sleep", t("wake"), "blue big", "sleep") : b("sleep_start", t("nowSleep"), "blue big", "sleep")}
        </div>
        ${toggle}</div>`;
    }
    const side = (k) =>
      b(
        k,
        n?.last_side === k
          ? t("stop")
          : this.langIndex
            ? t(k) + " breast"
            : "Sein " + t(k).toLowerCase(),
        n?.last_side === k ? "primary" : "mint",
        n?.last_side === k ? "check" : "nursing",
      );
    return `<div class="stack columns"><div class="stack">
   ${toggle}<div class="grid">${this.tile("feed", n ? this.timer(n) : this.date(f?.start_utc), f ? (f.kind === "bottle" ? f.volume_ml + " mL" : t(f.kind)) : "", "bottle")}
    ${this.tile("lastSide", l.nursing ? t(l.nursing.last_side) : "–", n ? t("flow") : this.date(l.nursing?.start_utc), "nursing")}
    ${this.tile("change", this.date(l.diaper?.start_utc), l.diaper ? t(l.diaper.contents) : "", "diaper")}
    ${this.tile("sleep", s ? this.timer(s) : this.date(l.sleep?.end_utc), s ? t("flow") : l.sleep ? t("wake") : "", "sleep")}</div>
   <div class="quick">${side("left")}${side("right")}${bottle}
    ${diapers}
   </div>
   ${b("sleep", t(s ? "wake" : "nap"), "blue big", "sleep")}
  </div><div class="stack">
   <div class="row">${b("pump", p ? t("stop") + " · " + t("pump") : t("pump"), "", "pump")}${b("past", t("past"), "", "clock")}</div>
   ${p ? `<div class="panel spread">${t("pump")} ${this.timer(p)}</div>` : ""}
   <div class="panel stack"><h3>24 h</h3>${this.line(t("feeds"), a.feed_count)}${this.line(t("drunk"), a.bottle_ml + " mL")}${this.line(t("expressed"), a.expressed_ml + " mL")}${this.line(t("diapers"), a.diaper_count)}${this.line(t("sleep"), duration(a.sleep_seconds))}</div>
  </div></div>`;
  }
  line(k, v) {
    return `<div class="spread"><span class="muted">${esc(k)}</span><strong>${esc(v)}</strong></div>`;
  }
  health() {
    const l = this.data.latest,
      t = (k) => this.t(k),
      b = (...a) => this.button(...a);
    const session = (k) => {
      const e = l[k],
        o = this.openEvent(k);
      return `<div class="panel stack"><div class="spread"><h3>${t(k)}</h3>${o ? this.timer(o) : e ? duration(e.duration_seconds) : "–"}</div>
    ${k === "contraction" ? this.line(t("interval"), e?.interval_seconds == null ? "–" : duration(e.interval_seconds)) + this.line(t("mean") + " (" + (e?.sample_size || 0) + ")", e?.average_seconds == null ? "–" : duration(e.average_seconds)) : this.line(t(k), e?.count ?? "–")}
    ${o && k === "movements" ? `<div class="row">${b("add_movement", t("add"), "primary big", "plus")}${b("undo_movement", t("undo"), "", "", !o.count)}</div>` : ""}
    ${b(k, t(o ? "stop" : "start"), o ? "sand big" : "mint big", "clock")}</div>`;
    };
    return `<div class="stack"><h2>${t("health")}</h2><div class="stack columns">${session("contraction")}${session("movements")}</div>
    <div class="panel stack">${this.line(t("blood_pressure"), l.blood_pressure ? this.details(l.blood_pressure) : "–")}${b("blood_pressure", t("add"), "blue", "plus")}</div>${b("past", t("past"), "", "clock")}</div>`;
  }

  details(e) {
    const t = (k) => this.t(k);
    switch (e.kind) {
      case "blood_pressure":
        return e.systolic + "/" + e.diastolic + " mmHg" + (e.pulse ? " · " + e.pulse + " bpm" : "");
      case "diaper":
        return t(e.contents);
      case "feeding":
      case "sleep_start":
        return t("instant");
      case "bottle":
        return t(e.milk_type) + " · " + e.volume_ml + " mL";
      case "nursing":
        return (
          t("left") +
          " " +
          duration(e.left_seconds) +
          " · " +
          t("right") +
          " " +
          duration(e.right_seconds)
        );
      default:
        return (
          (e.end_utc ? duration(e.duration_seconds) : t("flow")) +
          (e.volume_ml ? " · " + e.volume_ml + " mL" : "") +
          (e.count != null ? " · " + e.count : "")
        );
    }
  }
  history() {
    const t = (k) => this.t(k),
      b = (...a) => this.button(...a);
    const entries = this.page?.events || [];
    return `<div class="stack"><div class="row">${b("filter", t("apply"))}${b("past", t("past"), "mint", "plus")}</div>
   ${this.notice === "older" ? b("first", t("first")) : ""}
   ${
     entries
       .map(
         (e, i) => `<article class="panel stack">
   <div class="spread"><h3>${t(e.kind)}</h3><small>${this.date(e.at_utc, true)}</small></div>
   <div>${esc(this.details(e))}${e.note ? `<p>${esc(e.note)}</p>` : ""}</div>
   ${(e.movements || e.segments || [])
     .map(
       (
         c,
         j,
       ) => `<div class="spread"><span>${t(c.side || "movement")} · ${this.date(c.at_utc || c.start_utc)}</span>
   <div class="row">${b("edit:" + i + ":" + j, t("edit"))}${b("remove:" + i + ":" + j, t("remove"), "danger")}</div></div>`,
     )
     .join("")}
   <div class="row">${b("edit:" + i, t("edit"), "", "edit")}${b("remove:" + i, t("remove"), "danger", "remove")}</div></article>`,
       )
       .join("") || (!this.page ? t("loading") : t("empty"))
   }
   <div class="row">${b("prev", t("prev"), "", "", this.cursors.length < 2)}${b("next", t("next"), "", "", !this.page?.next_cursor)}</div></div>`;
  }
  stats() {
    const t = (k) => this.t(k),
      r = this.report;
    const tabs = `<div class="row">${[7, 14, 30].map((n) => this.button("range:" + n + "d", n + " " + t("days"), this.window === n + "d" ? "primary" : "")).join("")}</div>`;
    if (!r) return tabs + t("loading");
    const a = r.totals;
    const lines = [
      [t("drunk"), a.bottle_ml + " mL"],
      [t("expressed"), a.expressed_ml + " mL"],
      [t("left"), duration(a.left_seconds)],
      [t("right"), duration(a.right_seconds)],
      [t("pump"), duration(a.pump_seconds)],
      [t("urine"), a.urine_count],
      [t("stool"), a.stool_count],
      [t("contraction"), r.counts.contraction],
      [t("movements"), r.movement_count],
      [t("blood_pressure"), r.counts.blood_pressure],
    ];
    const daily = new Map();
    for (const e of r.points)
      if (e.started_in_window && ["nursing", "bottle", "feeding"].includes(e.kind)) {
        const key = new Date(e.at_utc).toLocaleDateString(this.langIndex ? "en-CA" : "fr-CA", {
          month: "short",
          day: "numeric",
          timeZone: r.zone,
        });
        daily.set(key, (daily.get(key) || 0) + 1);
      }
    const max = Math.max(1, ...daily.values());
    return `<div class="stack">${tabs}<div class="grid">${this.tile("feeds", a.feed_count, "", "bottle")}${this.tile("sleep", duration(a.sleep_seconds), "", "sleep")}</div>
   <div class="stack columns"><div class="panel stack"><h3>${t("feeds")} · ${t("daily")}</h3>
   ${
     [...daily]
       .reverse()
       .map(
         ([k, v]) =>
           `<div>${this.line(k, v)}<div aria-hidden="true" class="bar"><div style="width:${(100 * v) / max}%"></div></div></div>`,
       )
       .join("") || t("noData")
   }</div>
   <div class="panel stack">${this.line(t("diapers"), a.diaper_count)}${lines.map((x) => this.line(...x)).join("")}</div></div></div>`;
  }
  navigate() {
    this.epoch++;
    this.fetching = false;
    this.page = null;
    this.report = null;
    this.notice = "";
    this.render();
    this.refresh();
  }
  act(action) {
    if (!this.h?.user || !this.online || this.busy) return;
    if (action === "retry" && this.pending) return this.write();
    if (action === "refresh") {
      this.notice = "";
      return this.refresh(true);
    }
    if (this.pending) return;
    if (
      [
        "feeding",
        "sleep_start",
        "urine",
        "stool",
        "both",
        "sleep",
        "left",
        "right",
        "pump",
        "contraction",
        "movements",
        "add_movement",
        "undo_movement",
      ].includes(action)
    ) {
      const now = performance.now();
      if (this.lastTap?.action === action && now - this.lastTap.time < 550) return;
      this.lastTap = { action, time: now };
    }
    const [key, i, j] = action.split(":");
    if (key === "language") {
      this.languageOverride = this.langIndex ? "fr" : "en";
      this.applyLanguage(this.languageOverride);
      return this.render();
    }
    if (key === "defaultProfile" && this.pid && this.preferenceKey) {
      this.saveDefault(this.defaultId === this.pid ? "" : this.pid);
      return this.render();
    }
    if (key === "manage" && this.admin) return this.manageProfiles();
    if (key === "mode") {
      this.selectedSimple = !this.simple;
      try {
        if (this.modeKey) localStorage.setItem(this.modeKey, this.simple ? "simple" : "advanced");
      } catch {
        // Keep the selection in memory when browser storage is unavailable.
      }
      return this.render();
    }
    if (key === "feeding" || key === "sleep_start") return this.write("add_" + key, {});
    if (key === "pick") return this.choose(this.profiles[i].id);
    if (key === "tab") {
      this.tab = i;
      this.cursors = [null];
      return this.navigate();
    }
    if (key === "range") {
      this.window = i;
      return this.navigate();
    }
    if (["prev", "next", "first"].includes(key)) {
      if (key === "next") this.cursors.push(this.page.next_cursor);
      else if (key === "prev") this.cursors.pop();
      else this.cursors = [null];
      return this.navigate();
    }
    if (key === "edit" || key === "remove") {
      const e = this.page.events[i],
        child = (e.movements || e.segments || [])[j];
      return this.form(key, e, child);
    }
    const target = (e) => ({ session_id: e.id, revision: e.revision });
    if (["left", "right"].includes(key)) {
      const e = this.openEvent("nursing");
      if (!e) return this.write("start_nursing", { side: key });
      return e.last_side === key
        ? this.write("stop_nursing", target(e))
        : this.write("switch_side", { ...target(e), side: key });
    }
    if (["urine", "stool", "both"].includes(key))
      return this.write("add_diaper", { contents: key });
    if (key === "sleep" || key === "pump") {
      const e = this.openEvent(key);
      if (!e) return this.write("start_" + key, {});
      return key === "pump" ? this.form("stop_pump", e) : this.write("stop_sleep", target(e));
    }
    if (key === "contraction" || key === "movements") {
      const e = this.openEvent(key);
      return e
        ? this.write("stop_activity", target(e))
        : this.write("start_activity", { kind: key });
    }
    if (key === "add_movement" || key === "undo_movement")
      return this.write(key, target(this.openEvent("movements")));
    this.form(key);
  }
  async manageProfiles(service = "list_profiles", args = { counts: true }) {
    if (!this.admin || !this.online || this.busy || this.pending) return;
    const seq = ++this.epoch;
    this.fetching = false;
    this.busy = true;
    this.modal.close();
    this.render();
    try {
      const result = await this.api(service, args);
      if (seq !== this.epoch) return;
      this.notice = "";
      if (service === "list_profiles") {
        this.busy = false;
        if (this.updateProfiles(result)) this.profileList();
      } else {
        this.notice = "ok";
      }
    } catch (err) {
      if (seq !== this.epoch) return;
      const key = err.translation_key;
      if (key === "admin_required") {
        this.reset();
        this.notice = "denied";
        this.render();
      } else if (["profile_changed", "profile_archived", "profile_not_found"].includes(key)) {
        this.notice = "changed";
      } else {
        this.notice = key === "already_open" ? key : key ? "rejected" : "uncertain";
      }
    } finally {
      if (seq === this.epoch) {
        this.busy = false;
        this.render();
        if (!this.modal.open && this.notice !== "denied") this.refresh(true);
      }
    }
  }
  profileList() {
    const t = (k) => this.t(k);
    const rows = (profiles, actions) =>
      profiles
        .map(
          (p, i) =>
            `<div class="stack panel"><strong class="profileName">${esc(p.label)}</strong>
      ${p.archived_at ? `<small>${t("count")} · ${p.count} · ${this.date(p.archived_at, true)}</small>` : ""}
      <div class="row">${actions.map((k) => this.button(k + ":" + i, t(k), k === "delete_profile" ? "danger" : "")).join("")}</div></div>`,
        )
        .join("");
    this.modal.innerHTML = `<div class="stack"><h2 id="heading">${t("manage")}</h2>
      <h3>${t("activeProfiles")}</h3>${rows(this.profiles, ["rename_profile", "archive_profile"])}
      ${this.button("create_profile", t("create_profile"), "primary", "plus")}
      <details><summary>${t("archivedProfiles")} (${this.archive.length})</summary>
      <div class="stack">${rows(this.archive, ["restore_profile", "delete_profile"])}</div></details>
      <div role="alert" class="danger"></div>${this.button("back", t("back"))}</div>`;
    this.modal.firstElementChild.onclick = (ev) => {
      const button = ev.target.closest("button");
      if (!button) return;
      const [mode, i] = button.dataset.action.split(":");
      if (mode === "back") return this.modal.close();
      if (mode === "create_profile") return this.form(mode);
      const archived = mode === "restore_profile" || mode === "delete_profile";
      this.profileForm(mode, (archived ? this.archive : this.profiles)[i]);
    };
    if (!this.modal.open) this.modal.showModal();
  }
  profileForm(mode, p) {
    const t = (k) => this.t(k);
    const erase = mode === "delete_profile",
      rename = mode === "rename_profile";
    const info = erase
      ? `<strong>${t("count")} · ${p.count}</strong><p>${t("eraseInfo")}</p>
      ${this.button("copyAll", t("copyAll"))}<small>${t("privateFile")}</small>`
      : mode === "archive_profile"
        ? `<p>${t("archiveInfo")}</p>`
        : "";
    this.modal.innerHTML = `<form class="stack" autocomplete="off">
      <h2 id="heading">${t(mode)}</h2><strong class="profileName">${esc(p.label)}</strong>${info}
      ${erase || rename ? `<label>${t(erase ? "exactName" : "label")}<input required name="label" autocapitalize="off" spellcheck="false"></label>` : ""}
      <div role="alert" class="danger"></div>
      ${this.button("cancel", t("cancel"))}
      <button type="submit" class="${erase ? "erase" : "primary"}">${t(mode)}</button></form>`;
    const form = this.modal.firstElementChild;
    const input = form.elements.label;
    const submit = form.querySelector('[type="submit"]');
    form.querySelector('[data-action="cancel"]').onclick = () => this.profileList();
    if (erase)
      form.querySelector('[data-action="copyAll"]').onclick = () =>
        this.transfer("backup", { download: true });
    if (input) {
      if (rename) input.value = p.label;
      input.oninput = () => {
        const name = input.value.trim();
        submit.disabled = erase ? input.value !== p.label : !name || [...name].length > 80;
      };
      input.oninput();
      input.focus();
    } else form.querySelector("button").focus();
    form.onsubmit = (ev) => {
      ev.preventDefault();
      if (submit.disabled || !this.online) return;
      const args = { profile_id: p.id };
      if (p.archived_at) args.archived_at = p.archived_at;
      else args.expected_label = p.label;
      if (rename) args.label = input.value.trim();
      if (erase) args.confirm_label = input.value;
      this.manageProfiles(mode, args);
    };
  }
  async transfer(mode, args) {
    if (this.busy || this.pending || !this.admin || !this.online) return;
    const seq = ++this.epoch;
    this.fetching = false;
    this.busy = true;
    this.modal.close();
    this.render();
    try {
      const result = await this.api(mode, args);
      if (this.epoch !== seq) return;
      if (mode === "export_csv" || args.download) {
        const a = document.createElement("a");
        const blob = args.download
          ? new Blob([Uint8Array.from(atob(result.content), (c) => c.charCodeAt(0))], {
              type: "application/octet-stream",
            })
          : new Blob([result.csv], { type: "text/csv;charset=utf-8" });
        a.href = URL.createObjectURL(blob);
        a.download = args.download ? "family-tracker.bak" : "family-tracker.csv";
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 30000);
      }
      this.notice = mode === "backup" && !args.download ? "verified" : "download";
    } catch (err) {
      if (seq !== this.epoch) return;
      if (err?.translation_key === "admin_required") {
        this.reset();
        this.notice = "denied";
        this.render();
        return;
      }
      this.notice = "failed";
    } finally {
      if (seq === this.epoch) {
        this.busy = false;
        this.render();
      }
    }
  }
  form(mode, e, child, pastKind) {
    const t = (k) => this.t(k),
      past = mode === "past",
      edit = mode === "edit",
      remove = mode === "remove",
      filter = mode === "filter";
    const kind = pastKind || e?.kind || mode;
    const title = t(mode === "stop_pump" ? "pump" : mode === "filter" ? "apply" : mode);
    const fields = [];
    const input = (name, type = "text", value = "", required = true, label = name) => {
      const extra =
        type === "number"
          ? 'min="1" step="1" inputmode="numeric"'
          : type === "datetime-local"
            ? 'step="1"'
            : name === "label"
              ? 'maxlength="80"'
              : 'maxlength="500"';
      fields.push(
        `<label>${t(label)}${required ? "" : " · " + t("optional")}<input autocomplete="off" type="${type}" name="${name}" value="${esc(value)}" ${extra} ${required ? "required" : ""}></label>`,
      );
    };
    const select = (name, options, value, label = name) =>
      fields.push(
        `<label>${t(label)}<select name="${name}">${options.map((k) => `<option value="${k}" ${k === value ? "selected" : ""}>${t(k)}</option>`).join("")}</select></label>`,
      );
    const dateField = (name, value, req, label) =>
      input(name, "datetime-local", value ? local(value) : "", req, label);
    const point = ["feeding", "sleep_start", "bottle", "diaper", "blood_pressure"].includes(kind);
    if (mode === "backup" || mode === "export_csv") {
      fields.push(`<p>${t("privateFile")}</p>`);
      if (mode === "export_csv") {
        dateField("from_at", null, true, "from");
        dateField("until", null, true, "to");
      }
    } else if (filter) {
      select("kind", ["all", ...kinds], this.filters.kind, "type");
      dateField("from_at", this.filters.from_at, false, "from");
      dateField("until", this.filters.until, false, "to");
    } else if (remove) {
      fields.push(
        `<p>${t(kind)} · ${this.date(child?.at_utc || child?.start_utc || e.at_utc, true)}</p><p>${child ? t(child.side || "movement") : t("deleting")}</p>`,
      );
    } else if (mode === "create_profile") input("label");
    else if (mode === "stop_pump") input("volume_ml", "number");
    else if (past && !pastKind) select("kind", kinds, "nursing", "type");
    else {
      if (edit || past)
        dateField(
          "at",
          child?.at_utc || child?.start_utc || e?.at_utc || new Date(),
          true,
          point || child ? "at" : "begin",
        );
      if (!child && !point && (past || edit)) dateField("end_at", e?.end_utc, !!e?.end_utc || past);
      if (kind === "nursing" && (past || child)) select("side", ["left", "right"], child?.side);
      if (kind === "nursing" && edit && !child)
        fields.push(`<label>${t("flip")}<input type="checkbox" name="flip_sides"></label>`);
      if (kind === "diaper") select("contents", ["urine", "stool", "both"], e?.contents);
      if (kind === "bottle") select("milk_type", ["breast", "formula", "mixed"], e?.milk_type);
      if (kind === "bottle" || kind === "pump")
        input("volume_ml", "number", e?.volume_ml, past || point || !!e?.end_utc);
      if (kind === "blood_pressure") {
        for (const name of ["systolic", "diastolic", "pulse"])
          input(name, "number", e?.[name], name !== "pulse");
        input("note", "text", e?.note, false);
      }
      if (kind === "movements" && !child) {
        if (past)
          fields.push(
            `<label>${t("movements")} · ${this.langIndex ? "one time per line" : "une heure par ligne"}<textarea name="times" placeholder="YYYY-MM-DDThh:mm"></textarea></label>`,
          );
        else dateField("add_at", null, false);
      }
    }
    const ok = remove
      ? t("confirm")
      : filter
        ? t("apply")
        : past && !pastKind
          ? t("next")
          : t("save");
    this.modal.innerHTML = `<form class="stack" autocomplete="off"><h2 id="heading">${title}${pastKind || edit ? " · " + t(kind) : ""}</h2>
   <small>${esc(this.profiles.find((p) => p.id === this.pid)?.label)}${edit || past || filter ? " · " + t("timeZone") : ""}</small>
   ${fields.join("")}<div role="alert" class="danger"></div>
   <div class="row buttons"><button type="button">${t("cancel")}</button><button type="submit" class="${remove ? "danger" : "primary"}">${ok}</button></div></form>`;
    const form = this.modal.querySelector("form");
    form.querySelector("button").onclick = () => this.modal.close();
    const initial = new FormData(form);
    form.onsubmit = (ev) => {
      ev.preventDefault();
      const warn = (key) => (form.querySelector('[role="alert"]').textContent = t(key));
      if (!this.online) return warn("offline");
      const at = (value) => {
        const d = new Date(value);
        if (!value.includes("T") || !local(d).startsWith(value.slice(0, 16))) throw Error();
        const delta = new Date(+d + 86400000).getTimezoneOffset() - d.getTimezoneOffset();
        if (delta > 0 && local(new Date(+d + delta * 60000)) === local(d))
          throw new Error("ambiguous");
        return d.toISOString();
      };
      try {
        const values = {};
        for (const [k, v] of new FormData(form)) {
          if (edit && v === initial.get(k)) continue;
          if (!v) {
            if (edit && ["pulse", "note"].includes(k)) values[k] = null;
            continue;
          }
          if (["at", "end_at", "from_at", "until", "add_at"].includes(k)) values[k] = at(v);
          else if (["volume_ml", "systolic", "diastolic", "pulse"].includes(k))
            values[k] = Number(v);
          else if (k === "flip_sides") values[k] = true;
          else if (k === "times")
            values.movements = v
              .trim()
              .split(/\n/)
              .map((s) => at(s.trim()));
          else if (v !== "all" || k !== "kind") values[k] = v.trim();
        }
        if (mode === "backup") return this.transfer(mode, {});
        if (mode === "export_csv") {
          if (values.from_at >= values.until) return warn("invalid");
          return this.transfer(mode, { profile_id: this.pid, ...values });
        }
        if (filter) {
          if (values.from_at && values.until && values.from_at >= values.until)
            return warn("invalid");
          this.filters = values;
          this.cursors = [null];
          this.modal.close();
          return this.navigate();
        }
        if (past && !pastKind) return this.form("past", null, null, values.kind);
        if (edit || remove) {
          if (edit && !Object.keys(values).length) return warn("invalid");
          const target = {
            event_id: e.id,
            revision: e.revision,
            ...(child ? { child_id: child.id } : {}),
          };
          return remove
            ? this.write("delete_event", { ...target, confirm: true })
            : this.write("update_event", { ...target, changes: values });
        }
        if (mode === "stop_pump")
          return this.write(mode, { session_id: e.id, revision: e.revision, ...values });
        if (mode === "create_profile") return this.write(mode, values);
        if (kind === "contraction" || kind === "movements")
          return this.write("add_session", { kind, ...values });
        return this.write((point ? "add_" : "start_") + kind, values);
      } catch (err) {
        warn(err.message === "ambiguous" ? "ambiguous" : "invalid");
      }
    };
    if (!this.modal.open) this.modal.showModal();
    else form.querySelector("input,select,button")?.focus();
  }
}
if (!customElements.get("family-tracker-card")) {
  customElements.define("family-tracker-card", FamilyTracker);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "family-tracker-card", name: "Family Tracker", preview: false });
}
