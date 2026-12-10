(() => {
  "use strict";

  const USERNAME = "AhmerKhanNiazi";
  const SNAPSHOT_URL = "./data/github_data.json";
  const THREATS_URL = "./data/threats.json";
  const NEWS_URL = "./data/infosec_news.json";
  const API_BASE = "https://api.github.com";
  const PREFS_KEY = "akn_mono_theme_v1";

  const THEMES = ["light", "dark"];
  const THEME_LABELS = {
    light: "Light",
    dark: "Dark"
  };

  const STACK_DATA = {
    languages: [
      "C++", "C", "Python", "Java", "Rust", "Go",
      "JavaScript", "TypeScript", "Bash", "SQL", "HTML5", "CSS3"
    ],
    cloud: [
      "AWS Lambda", "API Gateway", "DynamoDB", "Fargate",
      "Terraform IaC", "Docker", "Kubernetes", "GitHub Actions", "Linux"
    ],
    exploitation: [
      "IDA Pro", "Ghidra", "Frida", "AFL++", "Angr & Z3",
      "eBPF (kprobes/uprobes/XDP)", "FPGA / PCILeech", "WinDbg", "NTOSKRNL / KMDF"
    ]
  };

  const CHART_TOKENS = [
    "var(--chart-1)",
    "var(--chart-2)",
    "var(--chart-3)",
    "var(--chart-4)",
    "var(--chart-5)"
  ];

  const TERMINAL_COMMANDS = [
    "help", "whoami", "skills", "arsenal", "projects", "ls",
    "inspect", "activity", "threats", "news", "hash",
    "b64", "hex", "jwt", "cidr", "theme",
    "social", "contact", "status", "clear"
  ];

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function loadSavedTheme() {
    try {
      const saved = window.localStorage.getItem(PREFS_KEY);
      return THEMES.includes(saved) ? saved : "light";
    } catch {
      return "light";
    }
  }

  function saveTheme(theme) {
    try {
      window.localStorage.setItem(PREFS_KEY, theme);
    } catch {
      // Ignore storage failures in restricted contexts
    }
  }

  const state = {
    data: null,
    threats: null,
    news: null,
    activeLang: "ALL",
    searchQuery: "",
    sortBy: "stars",
    activeStackTab: "languages",
    activeIntelTab: "activity",
    activeLabTab: "hash",
    history: [],
    historyIndex: -1,
    theme: loadSavedTheme(),
    paletteItems: [],
    paletteIndex: 0,
    lastFocusedEl: null
  };

  const el = {
    scrollProgress: document.getElementById("scroll-progress"),
    pktClock: document.getElementById("pkt-clock"),
    navToggle: document.getElementById("nav-toggle"),
    hudLinks: document.getElementById("hud-links"),
    openCmdPalette: document.getElementById("open-cmd-palette"),
    toggleThemeBtn: document.getElementById("toggle-theme-btn"),
    cmdPalette: document.getElementById("cmd-palette"),
    closeCmdPalette: document.getElementById("close-cmd-palette"),
    cmdPaletteInput: document.getElementById("cmd-palette-input"),
    cmdPaletteList: document.getElementById("cmd-palette-list"),
    backToTop: document.getElementById("back-to-top"),
    toastRegion: document.getElementById("toast-region"),
    statRepos: document.getElementById("stat-repos"),
    statStars: document.getElementById("stat-stars"),
    statForks: document.getElementById("stat-forks"),
    statFollowers: document.getElementById("stat-followers"),
    profileAvatar: document.getElementById("profile-avatar"),
    terminalOutput: document.getElementById("terminal-output"),
    terminalForm: document.getElementById("terminal-form"),
    terminalInput: document.getElementById("terminal-input"),
    termSyncBadge: document.getElementById("term-sync-badge"),
    termClearBtn: document.getElementById("term-clear-btn"),
    repoSearch: document.getElementById("repo-search"),
    repoSort: document.getElementById("repo-sort"),
    liveSyncBtn: document.getElementById("live-sync-btn"),
    languageFilters: document.getElementById("language-filters"),
    repoCount: document.getElementById("repo-count"),
    syncStatus: document.getElementById("sync-status"),
    repoGrid: document.getElementById("repo-grid"),
    countActivity: document.getElementById("count-activity"),
    countThreats: document.getElementById("count-threats"),
    countNews: document.getElementById("count-news"),
    activityTimeline: document.getElementById("activity-timeline"),
    threatsMeta: document.getElementById("threats-meta"),
    threatsList: document.getElementById("threats-list"),
    newsMeta: document.getElementById("news-meta"),
    newsList: document.getElementById("news-list"),
    labHashInput: document.getElementById("lab-hash-input"),
    hashOut256: document.getElementById("hash-out-256"),
    hashOut384: document.getElementById("hash-out-384"),
    hashOut512: document.getElementById("hash-out-512"),
    labEncInput: document.getElementById("lab-enc-input"),
    labEncCodec: document.getElementById("lab-enc-codec"),
    labEncEncode: document.getElementById("lab-enc-encode"),
    labEncDecode: document.getElementById("lab-enc-decode"),
    labEncSwap: document.getElementById("lab-enc-swap"),
    labEncOutput: document.getElementById("lab-enc-output"),
    labEncStatus: document.getElementById("lab-enc-status"),
    labJwtInput: document.getElementById("lab-jwt-input"),
    labJwtDecode: document.getElementById("lab-jwt-decode"),
    labJwtSample: document.getElementById("lab-jwt-sample"),
    labJwtHeader: document.getElementById("lab-jwt-header"),
    labJwtPayload: document.getElementById("lab-jwt-payload"),
    labJwtStatus: document.getElementById("lab-jwt-status"),
    labCidrInput: document.getElementById("lab-cidr-input"),
    labCidrCalc: document.getElementById("lab-cidr-calc"),
    labCidrStatus: document.getElementById("lab-cidr-status"),
    labCidrGrid: document.getElementById("lab-cidr-grid"),
    langTotalLabel: document.getElementById("lang-total-label"),
    langBar: document.getElementById("lang-bar"),
    langLegend: document.getElementById("lang-legend"),
    stackContent: document.getElementById("stack-content"),
    printResumeBtn: document.getElementById("print-resume-btn"),
    copyPortfolioBtn: document.getElementById("copy-portfolio-url"),
    modal: document.getElementById("repo-modal"),
    modalClose: document.getElementById("modal-close"),
    modalLang: document.getElementById("modal-lang"),
    modalTitle: document.getElementById("modal-title"),
    modalDesc: document.getElementById("modal-desc"),
    modalStats: document.getElementById("modal-stats"),
    modalTopics: document.getElementById("modal-topics"),
    modalCloneCmd: document.getElementById("modal-clone-cmd"),
    modalCopyClone: document.getElementById("modal-copy-clone"),
    modalGithubLink: document.getElementById("modal-github-link"),
    modalHomepageLink: document.getElementById("modal-homepage-link")
  };

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(message) {
    if (!el.toastRegion || !message) return;
    const item = document.createElement("div");
    item.className = "toast-msg";
    item.textContent = message;
    el.toastRegion.appendChild(item);
    window.setTimeout(() => {
      item.remove();
    }, 2500);
  }

  function formatPktDate(isoString) {
    if (!isoString) return "N/A";
    const dt = new Date(isoString);
    if (Number.isNaN(dt.getTime())) return String(isoString).slice(0, 10);
    try {
      return new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Karachi",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).format(dt);
    } catch {
      return isoString.slice(0, 10);
    }
  }

  function updatePktClock() {
    if (!el.pktClock) return;
    try {
      const nowStr = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Karachi",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false
      }).format(new Date());
      el.pktClock.textContent = `PKT ${nowStr}`;
    } catch {
      el.pktClock.textContent = "PKT LIVE";
    }
  }

  function applyTheme(persist = true) {
    document.documentElement.setAttribute("data-theme", state.theme);

    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute("content", state.theme === "dark" ? "#000000" : "#ffffff");
    }

    if (el.toggleThemeBtn) {
      el.toggleThemeBtn.textContent = state.theme === "dark" ? "☀ Light" : "☾ Dark";
      el.toggleThemeBtn.setAttribute(
        "aria-label",
        state.theme === "dark" ? "Switch to Light theme" : "Switch to Dark theme"
      );
    }

    if (persist) saveTheme(state.theme);
  }

  /* Tab Controllers */
  function activateIntelTab(targetName) {
    state.activeIntelTab = targetName;
    document.querySelectorAll(".intel-tab[data-intel-tab]").forEach((tab) => {
      const active = tab.getAttribute("data-intel-tab") === targetName;
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    ["activity", "threats", "news"].forEach((name) => {
      const pane = document.getElementById(`intel-${name}`);
      if (pane) pane.hidden = name !== targetName;
    });
  }

  function activateLabTab(targetName) {
    state.activeLabTab = targetName;
    document.querySelectorAll(".lab-tab[data-lab-tab]").forEach((tab) => {
      const active = tab.getAttribute("data-lab-tab") === targetName;
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    ["hash", "encoder", "jwt", "cidr"].forEach((name) => {
      const pane = document.getElementById(`lab-${name}`);
      if (pane) pane.hidden = name !== targetName;
    });
  }

  /* Data Normalization & Fetching */
  function buildPayloadFromApi(userData, rawRepos, rawEvents) {
    const publicRepos = (rawRepos || [])
      .filter((r) => !r.private && !r.fork && String(r.name || "").toLowerCase() !== USERNAME.toLowerCase())
      .sort((a, b) => {
        const starDiff = (b.stargazers_count || 0) - (a.stargazers_count || 0);
        if (starDiff !== 0) return starDiff;
        return String(b.pushed_at || "").localeCompare(String(a.pushed_at || ""));
      });

    const publicNames = new Set(publicRepos.map((r) => r.full_name));
    const repoMap = new Map(publicRepos.map((r) => [r.full_name, r]));
    const languages = {};
    let totalStars = 0;
    let totalForks = 0;

    const formattedRepos = publicRepos.map((repo) => {
      const lang = repo.language || "Other";
      languages[lang] = (languages[lang] || 0) + 1;
      totalStars += Number(repo.stargazers_count || 0);
      totalForks += Number(repo.forks_count || 0);
      return {
        name: repo.name || "",
        full_name: repo.full_name || "",
        html_url: repo.html_url || "",
        description: repo.description || "Active public repository.",
        language: lang,
        stargazers_count: Number(repo.stargazers_count || 0),
        forks_count: Number(repo.forks_count || 0),
        topics: Array.isArray(repo.topics) ? repo.topics : [],
        homepage: repo.homepage || "",
        created_at: repo.created_at || "",
        updated_at: repo.updated_at || "",
        pushed_at: repo.pushed_at || ""
      };
    });

    const activity = [];
    for (const ev of rawEvents || []) {
      if (ev.public !== true) continue;
      const fullName = ev.repo?.name || "";
      if (!publicNames.has(fullName)) continue;
      const repoObj = repoMap.get(fullName);
      const date = formatPktDate(ev.created_at);
      let action = ev.type;
      let detail = ev.type;

      if (ev.type === "PushEvent") {
        const commits = ev.payload?.size || ev.payload?.commits?.length || 1;
        action = "Push";
        detail = `Pushed ${commits} ${commits === 1 ? "commit" : "commits"}`;
      } else if (ev.type === "CreateEvent") {
        action = "Create";
        detail = `Created ${ev.payload?.ref_type || "resource"}`;
      } else if (ev.type === "WatchEvent") {
        action = "Starred";
        detail = "Starred repository";
      } else if (ev.type === "ReleaseEvent") {
        action = "Release";
        detail = `Published release ${ev.payload?.release?.tag_name || ""}`.trim();
      } else if (ev.type === "PullRequestEvent") {
        action = "PR";
        detail = `${ev.payload?.action || "Updated"} PR`;
      }

      if (activity.length && activity[activity.length - 1].repo_name === repoObj.name && activity[activity.length - 1].action === action) {
        continue;
      }

      activity.push({
        date,
        action,
        repo_name: repoObj.name,
        repo_url: repoObj.html_url,
        detail
      });
      if (activity.length >= 6) break;
    }

    if (activity.length < 6) {
      const seen = new Set(activity.map((a) => a.repo_name));
      const byPush = [...formattedRepos].sort((a, b) => String(b.pushed_at).localeCompare(String(a.pushed_at)));
      for (const repo of byPush) {
        if (activity.length >= 6) break;
        if (seen.has(repo.name)) continue;
        activity.push({
          date: formatPktDate(repo.pushed_at || repo.updated_at),
          action: "Updated",
          repo_name: repo.name,
          repo_url: repo.html_url,
          detail: `Active repository (${repo.language || "Code"})`
        });
        seen.add(repo.name);
      }
    }

    return {
      generated_date: formatPktDate(new Date().toISOString()),
      profile: {
        login: userData?.login || USERNAME,
        name: userData?.name || "Ahmer Khan Niazi",
        avatar_url: userData?.avatar_url || `https://github.com/${USERNAME}.png`,
        html_url: userData?.html_url || `https://github.com/${USERNAME}`,
        public_repos: Number(userData?.public_repos ?? formattedRepos.length),
        followers: Number(userData?.followers ?? 0),
        following: Number(userData?.following ?? 0),
        bio: userData?.bio || "",
        location: userData?.location || "Karachi, Pakistan"
      },
      stats: {
        total_public_repos: formattedRepos.length,
        total_stars: totalStars,
        total_forks: totalForks,
        languages
      },
      repos: formattedRepos,
      recent_activity: activity
    };
  }

  async function fetchLiveFromGitHub() {
    const headers = { Accept: "application/vnd.github+json" };
    const [userRes, reposRes, eventsRes] = await Promise.all([
      fetch(`${API_BASE}/users/${USERNAME}`, { headers }),
      fetch(`${API_BASE}/users/${USERNAME}/repos?type=owner&sort=updated&per_page=100`, { headers }),
      fetch(`${API_BASE}/users/${USERNAME}/events/public?per_page=50`, { headers })
    ]);

    if (!reposRes.ok) {
      if (reposRes.status === 403) {
        throw new Error("GitHub API rate limit reached. Showing snapshot if available.");
      }
      throw new Error(`GitHub API error (${reposRes.status})`);
    }

    const userData = userRes.ok ? await userRes.json() : {};
    const rawRepos = await reposRes.json();
    const rawEvents = eventsRes.ok ? await eventsRes.json() : [];
    return buildPayloadFromApi(userData, rawRepos, rawEvents);
  }

  async function loadInitialData() {
    try {
      const res = await fetch(SNAPSHOT_URL, { cache: "no-store" });
      if (!res.ok) throw new Error("Snapshot unavailable");
      const snapshot = await res.json();
      applyData(snapshot, `Snapshot synced ${snapshot.generated_date} (PKT)`);
    } catch {
      try {
        el.syncStatus.textContent = "Fetching live data from GitHub API...";
        const live = await fetchLiveFromGitHub();
        applyData(live, `Live GitHub API synced (${live.generated_date})`);
      } catch (err) {
        el.syncStatus.textContent = err.message || "Unable to load repositories.";
        el.repoGrid.innerHTML = `<div class="empty-state">Unable to load repository telemetry right now. Use Sync or check network access.</div>`;
      }
    }
  }

  function applyData(data, statusMessage) {
    state.data = data;
    if (data.profile?.avatar_url && el.profileAvatar) {
      el.profileAvatar.src = data.profile.avatar_url;
    }
    el.statRepos.textContent = String(data.stats?.total_public_repos ?? data.repos?.length ?? 0);
    el.statStars.textContent = String(data.stats?.total_stars ?? 0);
    el.statForks.textContent = String(data.stats?.total_forks ?? 0);
    el.statFollowers.textContent = String(data.profile?.followers ?? 0);
    el.syncStatus.textContent = statusMessage;
    if (el.termSyncBadge) {
      el.termSyncBadge.textContent = `${data.repos?.length || 0} REPOS`;
    }

    renderLanguagePills();
    renderRepos();
    renderActivity();
    renderLanguageTelemetry();
  }

  /* Rendering */
  function renderLanguagePills() {
    const langs = Object.keys(state.data?.stats?.languages || {});
    if (!langs.includes(state.activeLang) && state.activeLang !== "ALL") {
      state.activeLang = "ALL";
    }

    const buttons = [
      `<button type="button" class="pill ${state.activeLang === "ALL" ? "active" : ""}" data-lang="ALL">ALL</button>`
    ];
    for (const lang of langs) {
      const safeLang = escapeHtml(lang);
      const count = state.data.stats.languages[lang];
      const activeClass = state.activeLang === lang ? "active" : "";
      buttons.push(
        `<button type="button" class="pill ${activeClass}" data-lang="${safeLang}">${safeLang} (${count})</button>`
      );
    }
    el.languageFilters.innerHTML = buttons.join("");
  }

  function getFilteredRepos() {
    const repos = [...(state.data?.repos || [])];
    const q = state.searchQuery.trim().toLowerCase();

    const filtered = repos.filter((repo) => {
      const matchesLang = state.activeLang === "ALL" || (repo.language || "Other") === state.activeLang;
      if (!matchesLang) return false;
      if (!q) return true;
      const haystack = [
        repo.name,
        repo.description,
        repo.language,
        ...(repo.topics || [])
      ].join(" ").toLowerCase();
      return haystack.includes(q);
    });

    filtered.sort((a, b) => {
      if (state.sortBy === "updated") {
        return String(b.pushed_at || b.updated_at).localeCompare(String(a.pushed_at || a.updated_at));
      }
      if (state.sortBy === "name") {
        return String(a.name).localeCompare(String(b.name));
      }
      const starDiff = (b.stargazers_count || 0) - (a.stargazers_count || 0);
      if (starDiff !== 0) return starDiff;
      return String(b.pushed_at || "").localeCompare(String(a.pushed_at || ""));
    });

    return filtered;
  }

  function resetRepoFilters() {
    state.activeLang = "ALL";
    state.searchQuery = "";
    if (el.repoSearch) el.repoSearch.value = "";
    renderLanguagePills();
    renderRepos();
  }

  function renderRepos() {
    const total = (state.data?.repos || []).length;
    const repos = getFilteredRepos();

    if (el.repoCount) {
      el.repoCount.textContent = repos.length === total
        ? `${total} repositories`
        : `Showing ${repos.length} of ${total}`;
    }

    if (!repos.length) {
      el.repoGrid.innerHTML = `
        <div class="surface-card empty-state">
          <div>No public repositories match your current filter.</div>
          <button type="button" class="hud-btn empty-reset-btn" data-reset-filter="true">Reset Filter</button>
        </div>
      `;
      return;
    }

    el.repoGrid.innerHTML = repos.map((repo) => {
      const name = escapeHtml(repo.name);
      const lang = escapeHtml(repo.language || "Code");
      const desc = escapeHtml(repo.description || "Active public repository.");
      const updated = escapeHtml(formatPktDate(repo.pushed_at || repo.updated_at));
      return `
        <article class="surface-card repo-card" tabindex="0" role="button" data-repo="${name}" aria-label="Inspect ${name}">
          <div>
            <div class="repo-card-head">
              <h3 class="repo-name">${name}</h3>
              <span class="repo-lang">${lang}</span>
            </div>
            <p class="repo-desc">${desc}</p>
          </div>
          <div class="repo-footer">
            <div class="repo-metrics">
              <span>★ ${Number(repo.stargazers_count || 0)}</span>
              <span>⑂ ${Number(repo.forks_count || 0)}</span>
              <span>${updated}</span>
            </div>
            <span class="repo-inspect-hint">Inspect ↗</span>
          </div>
        </article>
      `;
    }).join("");
  }

  function renderActivity() {
    const list = state.data?.recent_activity || [];
    if (el.countActivity) el.countActivity.textContent = String(list.length);
    if (!list.length) {
      el.activityTimeline.innerHTML = `<li class="activity-item"><span class="activity-badge">INFO</span><div class="activity-main">No recent public activity available.</div><span class="activity-date">--</span></li>`;
      return;
    }

    el.activityTimeline.innerHTML = list.map((item) => {
      const action = escapeHtml(item.action || "Event");
      const detail = escapeHtml(item.detail || action);
      const repoName = escapeHtml(item.repo_name || "");
      const repoUrl = escapeHtml(item.repo_url || "#");
      const date = escapeHtml(item.date || "");
      return `
        <li class="activity-item">
          <span class="activity-badge">${action}</span>
          <div class="activity-main">
            ${detail} in <a href="${repoUrl}" target="_blank" rel="noopener noreferrer"><strong>${repoName}</strong></a>
          </div>
          <span class="activity-date">${date} (PKT)</span>
        </li>
      `;
    }).join("");
  }

  function renderLanguageTelemetry() {
    const langs = state.data?.stats?.languages || {};
    const entries = Object.entries(langs);
    const total = entries.reduce((sum, [, count]) => sum + count, 0);

    el.langTotalLabel.textContent = `${total} public repos analyzed`;
    if (!total) {
      el.langBar.innerHTML = "";
      el.langLegend.innerHTML = "";
      return;
    }

    el.langBar.innerHTML = entries.map(([lang, count], idx) => {
      const pct = ((count / total) * 100).toFixed(2);
      const color = CHART_TOKENS[idx % CHART_TOKENS.length];
      return `<div class="lang-segment" style="width:${pct}%;background:${color};" title="${escapeHtml(lang)}: ${pct}%"></div>`;
    }).join("");

    el.langLegend.innerHTML = entries.map(([lang, count], idx) => {
      const pct = Math.round((count / total) * 100);
      const color = CHART_TOKENS[idx % CHART_TOKENS.length];
      return `
        <span class="legend-item">
          <span class="legend-swatch" style="background:${color};"></span>
          <span>${escapeHtml(lang)} (${pct}%)</span>
        </span>
      `;
    }).join("");
  }

  function renderStackTab() {
    const items = STACK_DATA[state.activeStackTab] || [];
    el.stackContent.innerHTML = items
      .map((item) => `<span class="stack-item">${escapeHtml(item)}</span>`)
      .join("");
  }

  function renderThreats(payload) {
    if (!el.threatsList || !el.threatsMeta) return;
    const list = payload?.threats || [];
    if (el.countThreats) el.countThreats.textContent = String(list.length);
    if (!list.length) {
      el.threatsMeta.textContent = "Threat intel snapshot unavailable.";
      el.threatsList.innerHTML = `<div class="empty-state">No CISA KEV entries loaded.</div>`;
      return;
    }

    el.threatsMeta.textContent = `${payload.source || "CISA KEV"} · ${payload.total_kev_count ?? list.length} tracked vulnerabilities · Synced ${payload.generated_date || "--"} (PKT)`;
    el.threatsList.innerHTML = list.map((item) => {
      const cve = escapeHtml(item.cve_id || "");
      const url = escapeHtml(item.nvd_url || `https://nvd.nist.gov/vuln/detail/${cve}`);
      const isRansomware = String(item.ransomware || "").toLowerCase() === "known";
      const statusLabel = isRansomware ? "RANSOMWARE" : "EXPLOITED";
      const vendor = escapeHtml(item.vendor_product || "Unknown Vendor");
      const dateAdded = escapeHtml(item.date_added || "--");
      const summary = escapeHtml(item.summary || "");
      return `
        <article class="threat-card">
          <div class="threat-head">
            <div class="threat-id-group">
              <a class="threat-cve" href="${url}" target="_blank" rel="noopener noreferrer">${cve} ↗</a>
              <span class="threat-badge ${isRansomware ? "ransomware" : ""}">${statusLabel}</span>
            </div>
            <span class="activity-date">Added ${dateAdded}</span>
          </div>
          <div class="threat-vendor">${vendor}</div>
          <p class="threat-summary">${summary}</p>
        </article>
      `;
    }).join("");
  }

  function renderNews(payload) {
    if (!el.newsList || !el.newsMeta) return;
    const articles = payload?.articles || [];
    if (el.countNews) el.countNews.textContent = String(articles.length);
    if (!articles.length) {
      el.newsMeta.textContent = "InfoSec briefings snapshot unavailable.";
      el.newsList.innerHTML = `<div class="empty-state">No InfoSec briefings loaded.</div>`;
      return;
    }

    const sources = (payload.sources || []).join(" · ") || "InfoSec RSS";
    el.newsMeta.textContent = `${sources} · Synced ${payload.generated_date || "--"} (PKT)`;
    el.newsList.innerHTML = articles.map((item) => {
      const title = escapeHtml(item.title || "");
      const url = escapeHtml(item.url || "#");
      const source = escapeHtml(item.source || "Advisory");
      const date = escapeHtml(item.published_pkt || "--");
      const summary = escapeHtml(item.summary || "");
      return `
        <article class="news-card">
          <div class="news-head">
            <span class="news-source">${source}</span>
            <span class="activity-date">${date} (PKT)</span>
          </div>
          <a class="news-title" href="${url}" target="_blank" rel="noopener noreferrer">${title} ↗</a>
          <p class="threat-summary">${summary}</p>
        </article>
      `;
    }).join("");
  }

  async function loadSecondaryFeeds() {
    try {
      const res = await fetch(THREATS_URL, { cache: "no-store" });
      if (!res.ok) throw new Error("Threats snapshot unavailable");
      const data = await res.json();
      state.threats = data;
      renderThreats(data);
    } catch {
      renderThreats(null);
    }

    try {
      const res = await fetch(NEWS_URL, { cache: "no-store" });
      if (!res.ok) throw new Error("News snapshot unavailable");
      const data = await res.json();
      state.news = data;
      renderNews(data);
    } catch {
      renderNews(null);
    }
  }

  /* Cyber Security Workbench Utilities (Client-Side) */
  async function computeHash(algo, text) {
    if (!window.crypto?.subtle) {
      throw new Error("Web Crypto API requires HTTPS or localhost.");
    }
    const bytes = new TextEncoder().encode(text);
    const digest = await window.crypto.subtle.digest(algo, bytes);
    return Array.from(new Uint8Array(digest))
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
  }

  function encodeBase64Utf8(str) {
    const bytes = new TextEncoder().encode(str);
    let binary = "";
    bytes.forEach((b) => { binary += String.fromCharCode(b); });
    return btoa(binary);
  }

  function decodeBase64Utf8(b64) {
    const clean = b64.trim().replace(/-/g, "+").replace(/_/g, "/");
    const padded = clean + "=".repeat((4 - (clean.length % 4)) % 4);
    const binary = atob(padded);
    const bytes = Uint8Array.from(binary, (c) => c.charCodeAt(0));
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  }

  function encodeHex(str) {
    const bytes = new TextEncoder().encode(str);
    return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  }

  function decodeHex(hexStr) {
    const clean = hexStr.replace(/\s+/g, "");
    if (!clean || clean.length % 2 !== 0 || !/^[0-9a-fA-F]+$/.test(clean)) {
      throw new Error("Invalid hex string.");
    }
    const bytes = new Uint8Array(clean.length / 2);
    for (let i = 0; i < clean.length; i += 2) {
      bytes[i / 2] = parseInt(clean.slice(i, i + 2), 16);
    }
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  }

  function decodeJwt(token) {
    const parts = String(token || "").trim().split(".");
    if (parts.length !== 3) {
      throw new Error("JWT must contain 3 dot-separated segments.");
    }
    const header = JSON.parse(decodeBase64Utf8(parts[0]));
    const payload = JSON.parse(decodeBase64Utf8(parts[1]));
    let statusLabel = "VALID STRUCTURE";
    if (typeof payload.exp === "number") {
      const nowSec = Math.floor(Date.now() / 1000);
      statusLabel = payload.exp < nowSec ? "EXPIRED" : "ACTIVE";
    }
    return { header, payload, statusLabel };
  }

  function intToIpv4(num) {
    return [
      (num >>> 24) & 255,
      (num >>> 16) & 255,
      (num >>> 8) & 255,
      num & 255
    ].join(".");
  }

  function classifyIpv4(ipInt) {
    const o1 = (ipInt >>> 24) & 255;
    const o2 = (ipInt >>> 16) & 255;
    if (o1 === 10 || (o1 === 172 && o2 >= 16 && o2 <= 31) || (o1 === 192 && o2 === 168)) {
      return "Private (RFC1918)";
    }
    if (o1 === 127) return "Loopback";
    if (o1 === 169 && o2 === 254) return "Link-Local";
    return "Public";
  }

  function calculateCidr(input) {
    const match = String(input || "").trim().match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\/(\d{1,2})$/);
    if (!match) throw new Error("Use IPv4/CIDR format, e.g. 192.168.1.42/24");

    const octets = match.slice(1, 5).map(Number);
    const prefix = Number(match[5]);
    if (octets.some((o) => o < 0 || o > 255) || prefix < 0 || prefix > 32) {
      throw new Error("Invalid IPv4 octet (0-255) or prefix (0-32).");
    }

    const ipInt = (((octets[0] << 24) | (octets[1] << 16) | (octets[2] << 8) | octets[3]) >>> 0);
    const maskInt = prefix === 0 ? 0 : ((0xffffffff << (32 - prefix)) >>> 0);
    const wildcardInt = (~maskInt) >>> 0;
    const networkInt = (ipInt & maskInt) >>> 0;
    const broadcastInt = (networkInt | wildcardInt) >>> 0;

    let firstHost = "N/A";
    let lastHost = "N/A";
    let usableHosts = 0;

    if (prefix === 32) {
      firstHost = intToIpv4(networkInt);
      lastHost = intToIpv4(networkInt);
      usableHosts = 1;
    } else if (prefix === 31) {
      firstHost = intToIpv4(networkInt);
      lastHost = intToIpv4(broadcastInt);
      usableHosts = 2;
    } else {
      firstHost = intToIpv4((networkInt + 1) >>> 0);
      lastHost = intToIpv4((broadcastInt - 1) >>> 0);
      usableHosts = Math.pow(2, 32 - prefix) - 2;
    }

    return {
      network: `${intToIpv4(networkInt)}/${prefix}`,
      broadcast: intToIpv4(broadcastInt),
      netmask: intToIpv4(maskInt),
      wildcard: intToIpv4(wildcardInt),
      firstHost,
      lastHost,
      usableHosts: usableHosts.toLocaleString("en-US"),
      scope: classifyIpv4(networkInt)
    };
  }

  async function updateLabHashes() {
    if (!el.labHashInput) return;
    const text = el.labHashInput.value || "";
    try {
      const [h256, h384, h512] = await Promise.all([
        computeHash("SHA-256", text),
        computeHash("SHA-384", text),
        computeHash("SHA-512", text)
      ]);
      el.hashOut256.textContent = h256;
      el.hashOut384.textContent = h384;
      el.hashOut512.textContent = h512;
    } catch (err) {
      const msg = err.message || "Unavailable";
      el.hashOut256.textContent = msg;
      el.hashOut384.textContent = msg;
      el.hashOut512.textContent = msg;
    }
  }

  function runLabCodec(mode) {
    if (!el.labEncInput || !el.labEncOutput) return;
    const input = el.labEncInput.value || "";
    const codec = el.labEncCodec.value;
    try {
      let out = "";
      if (codec === "base64") {
        out = mode === "encode" ? encodeBase64Utf8(input) : decodeBase64Utf8(input);
      } else if (codec === "hex") {
        out = mode === "encode" ? encodeHex(input) : decodeHex(input);
      } else {
        out = mode === "encode" ? encodeURIComponent(input) : decodeURIComponent(input);
      }
      el.labEncOutput.value = out;
      el.labEncStatus.textContent = `${mode === "encode" ? "Encoded" : "Decoded"} (${codec.toUpperCase()})`;
    } catch (err) {
      el.labEncOutput.value = "";
      el.labEncStatus.textContent = err.message || "Codec error";
    }
  }

  function runLabJwt() {
    if (!el.labJwtInput) return;
    try {
      const { header, payload, statusLabel } = decodeJwt(el.labJwtInput.value);
      el.labJwtHeader.textContent = JSON.stringify(header, null, 2);
      el.labJwtPayload.textContent = JSON.stringify(payload, null, 2);
      el.labJwtStatus.textContent = statusLabel;
    } catch (err) {
      el.labJwtHeader.textContent = "{}";
      el.labJwtPayload.textContent = err.message || "Invalid JWT";
      el.labJwtStatus.textContent = "INVALID";
    }
  }

  function runLabCidr() {
    if (!el.labCidrInput || !el.labCidrGrid) return;
    try {
      const res = calculateCidr(el.labCidrInput.value);
      el.labCidrStatus.textContent = "Calculated";
      const rows = [
        ["Network", res.network],
        ["Broadcast", res.broadcast],
        ["Subnet Mask", res.netmask],
        ["Wildcard", res.wildcard],
        ["First Host", res.firstHost],
        ["Last Host", res.lastHost],
        ["Usable Hosts", res.usableHosts],
        ["Scope", res.scope]
      ];
      el.labCidrGrid.innerHTML = rows.map(([k, v]) => `
        <div class="cidr-cell">
          <span class="cidr-key">${escapeHtml(k)}</span>
          <span class="cidr-val">${escapeHtml(v)}</span>
        </div>
      `).join("");
    } catch (err) {
      el.labCidrStatus.textContent = err.message || "Invalid CIDR";
      el.labCidrGrid.innerHTML = "";
    }
  }

  /* Modals & Focus Restoration */
  function restoreFocus() {
    if (state.lastFocusedEl && typeof state.lastFocusedEl.focus === "function") {
      state.lastFocusedEl.focus();
    }
    state.lastFocusedEl = null;
  }

  function openRepoModal(repoName) {
    const repo = (state.data?.repos || []).find(
      (r) => r.name.toLowerCase() === String(repoName).toLowerCase()
    );
    if (!repo) return;

    state.lastFocusedEl = document.activeElement;
    el.modalLang.textContent = `REPOSITORY DOSSIER // ${(repo.language || "CODE").toUpperCase()}`;
    el.modalTitle.textContent = repo.name;
    el.modalDesc.textContent = repo.description || "Active public repository.";

    el.modalStats.innerHTML = [
      `<span>★ ${repo.stargazers_count} Stars</span>`,
      `<span>⑂ ${repo.forks_count} Forks</span>`,
      `<span>Pushed ${escapeHtml(formatPktDate(repo.pushed_at || repo.updated_at))}</span>`
    ].join("");

    const topics = Array.isArray(repo.topics) ? repo.topics : [];
    el.modalTopics.innerHTML = topics.length
      ? topics.map((t) => `<span>#${escapeHtml(t)}</span>`).join("")
      : `<span>#public-repo</span>`;

    el.modalCloneCmd.textContent = `git clone ${repo.html_url}.git`;
    el.modalGithubLink.href = repo.html_url;

    if (repo.homepage && /^https?:\/\//i.test(repo.homepage)) {
      el.modalHomepageLink.href = repo.homepage;
      el.modalHomepageLink.hidden = false;
    } else {
      el.modalHomepageLink.hidden = true;
    }

    el.modal.hidden = false;
    el.modalClose.focus();
  }

  function closeRepoModal() {
    if (!el.modal || el.modal.hidden) return;
    el.modal.hidden = true;
    restoreFocus();
  }

  /* Command Palette (Ctrl+K / Cmd+K) */
  function getPaletteCatalog() {
    const items = [
      { title: "Overview & Terminal", kind: "Section", run: () => document.getElementById("hero")?.scrollIntoView() },
      { title: "Projects Showcase", kind: "Section", run: () => document.getElementById("projects")?.scrollIntoView() },
      { title: "Intel Hub — GitHub Activity", kind: "Intel", run: () => { activateIntelTab("activity"); document.getElementById("intel-hub")?.scrollIntoView(); } },
      { title: "Intel Hub — CISA KEV Threats", kind: "Intel", run: () => { activateIntelTab("threats"); document.getElementById("intel-hub")?.scrollIntoView(); } },
      { title: "Intel Hub — InfoSec Briefings", kind: "Intel", run: () => { activateIntelTab("news"); document.getElementById("intel-hub")?.scrollIntoView(); } },
      { title: "Cyber Lab — Hash Generator", kind: "Lab", run: () => { activateLabTab("hash"); document.getElementById("cyber-lab")?.scrollIntoView(); } },
      { title: "Cyber Lab — Encoder / Decoder", kind: "Lab", run: () => { activateLabTab("encoder"); document.getElementById("cyber-lab")?.scrollIntoView(); } },
      { title: "Cyber Lab — JWT Inspector", kind: "Lab", run: () => { activateLabTab("jwt"); document.getElementById("cyber-lab")?.scrollIntoView(); } },
      { title: "Cyber Lab — CIDR Calculator", kind: "Lab", run: () => { activateLabTab("cidr"); document.getElementById("cyber-lab")?.scrollIntoView(); } },
      { title: "Capabilities & Profile", kind: "Section", run: () => document.getElementById("profile-section")?.scrollIntoView() },
      { title: "Print / Save Portfolio as PDF", kind: "Action", run: () => window.print() },
      {
        title: "Switch to Light Theme",
        kind: "Theme",
        run: () => {
          state.theme = "light";
          applyTheme();
          showToast("Theme: Light");
        }
      },
      {
        title: "Switch to Dark Theme",
        kind: "Theme",
        run: () => {
          state.theme = "dark";
          applyTheme();
          showToast("Theme: Dark");
        }
      }
    ];

    (state.data?.repos || []).forEach((r) => {
      items.push({
        title: `Inspect Repo: ${r.name}`,
        kind: r.language || "Repo",
        run: () => openRepoModal(r.name)
      });
    });

    return items;
  }

  function renderPaletteResults(query = "") {
    if (!el.cmdPaletteList) return;
    const q = query.trim().toLowerCase();
    const all = getPaletteCatalog();
    state.paletteItems = q
      ? all.filter((item) => `${item.title} ${item.kind}`.toLowerCase().includes(q)).slice(0, 14)
      : all.slice(0, 14);
    state.paletteIndex = 0;

    if (!state.paletteItems.length) {
      el.cmdPaletteList.innerHTML = `<li class="empty-state">No matching commands or repositories.</li>`;
      return;
    }

    el.cmdPaletteList.innerHTML = state.paletteItems.map((item, idx) => `
      <li>
        <button type="button" class="palette-item ${idx === 0 ? "selected" : ""}" data-palette-idx="${idx}" role="option" aria-selected="${idx === 0}">
          <span class="palette-item-title">${escapeHtml(item.title)}</span>
          <span class="palette-item-kind">${escapeHtml(item.kind)}</span>
        </button>
      </li>
    `).join("");
  }

  function openCommandPalette() {
    if (!el.cmdPalette) return;
    state.lastFocusedEl = document.activeElement;
    el.cmdPalette.hidden = false;
    el.cmdPaletteInput.value = "";
    renderPaletteResults("");
    el.cmdPaletteInput.focus();
  }

  function closeCommandPalette(shouldRestore = true) {
    if (!el.cmdPalette || el.cmdPalette.hidden) return;
    el.cmdPalette.hidden = true;
    if (shouldRestore) restoreFocus();
  }

  function runSelectedPaletteItem(index) {
    const item = state.paletteItems[index];
    if (!item) return;
    const opensModal = item.title.startsWith("Inspect Repo:");
    closeCommandPalette(!opensModal);
    item.run();
  }

  /* Interactive Terminal */
  function appendTermLine(text, variant = "") {
    const div = document.createElement("div");
    div.className = `term-line ${variant}`.trim();
    div.textContent = text;
    el.terminalOutput.appendChild(div);
    el.terminalOutput.scrollTop = el.terminalOutput.scrollHeight;
  }

  function runBootSequence() {
    const lines = [
      { text: "ahmer:~$ ./init.sh", cls: "cmd" },
      { text: "[OK] Portfolio, Intel Hub & Security Lab ready.", cls: "muted" },
      { text: "[OK] Type 'help' | Press Ctrl+K to jump | Press / to search repos.", cls: "" }
    ];
    lines.forEach((line, idx) => {
      window.setTimeout(() => appendTermLine(line.text, line.cls), prefersReducedMotion ? 0 : idx * 90);
    });
  }

  function handleTerminalCommand(rawInput) {
    const input = rawInput.trim();
    if (!input) return;

    state.history.unshift(input);
    state.historyIndex = -1;
    appendTermLine(`ahmer:~$ ${input}`, "cmd");

    const [cmd, ...args] = input.split(/\s+/);
    const lower = cmd.toLowerCase();
    const argStr = args.join(" ").trim();

    switch (lower) {
      case "help":
        appendTermLine("Available commands:");
        appendTermLine("  whoami          -> Operator dossier & mission");
        appendTermLine("  arsenal         -> Core systems & security capabilities");
        appendTermLine("  projects / ls   -> List live public repositories");
        appendTermLine("  inspect <repo>  -> Open repository dossier modal");
        appendTermLine("  activity        -> Show recent public GitHub activity");
        appendTermLine("  threats         -> Latest CISA KEV exploited CVEs");
        appendTermLine("  news            -> Latest InfoSec briefings");
        appendTermLine("  hash <text>     -> Compute SHA-256 / SHA-512 digests");
        appendTermLine("  b64 <enc|dec>   -> Base64 encode or decode text");
        appendTermLine("  hex <enc|dec>   -> Hex encode or decode text");
        appendTermLine("  jwt <token>     -> Decode JWT header & payload");
        appendTermLine("  cidr <ip/mask>  -> Calculate IPv4 subnet range");
        appendTermLine("  theme <mode>    -> Switch theme (light | dark)");
        appendTermLine("  skills          -> Print languages, cloud & RE toolkit");
        appendTermLine("  status          -> Live profile & repository telemetry");
        appendTermLine("  social / contact-> Links for GitHub, LinkedIn, Instagram");
        appendTermLine("  clear           -> Clear terminal output");
        break;

      case "whoami":
        appendTermLine("Name       : Ahmer Khan Niazi");
        appendTermLine("Role       : Kernel Engineer · Cloud-Native Architect · Security Researcher");
        appendTermLine("University : IQRA University (Cyber Security)");
        appendTermLine("Location   : Karachi, Pakistan (PKT / UTC+5)");
        appendTermLine("Status     : Open To Work");
        break;

      case "arsenal":
        appendTermLine("[01] Anti-Cheat & Hypervisor Research (EAC, BattlEye, EL2/Ring-1)");
        appendTermLine("[02] Kernel Engineering (NTOSKRNL, KMDF/WDM, KPP, UEFI/SMM)");
        appendTermLine("[03] Hardware DMA & Firmware (FPGA Raptor/Screamer PCIe Leech)");
        appendTermLine("[04] Reverse Engineering (IDA Pro, Ghidra, AFL++, Angr/Z3)");
        appendTermLine("[05] Serverless Cloud Architecture (AWS Lambda, Terraform, Docker)");
        appendTermLine("[06] Dynamic Instrumentation (Frida, eBPF kprobes/uprobes/XDP)");
        break;

      case "projects":
      case "ls": {
        const repos = state.data?.repos || [];
        if (!repos.length) {
          appendTermLine("No public repositories loaded yet.", "warn");
          break;
        }
        repos.slice(0, 10).forEach((r) => {
          appendTermLine(`  ${r.name} [${r.language || "Code"}] ★ ${r.stargazers_count}`);
        });
        appendTermLine("Tip: run 'inspect <repo-name>' to open its full dossier.", "muted");
        break;
      }

      case "inspect": {
        if (!argStr) {
          appendTermLine("Usage: inspect <repo-name>", "warn");
          break;
        }
        const match = (state.data?.repos || []).find(
          (r) => r.name.toLowerCase().includes(argStr.toLowerCase())
        );
        if (!match) {
          appendTermLine(`Repository '${argStr}' not found in public showcase.`, "warn");
        } else {
          appendTermLine(`Opening dossier for ${match.name}...`);
          openRepoModal(match.name);
        }
        break;
      }

      case "activity": {
        const act = state.data?.recent_activity || [];
        if (!act.length) {
          appendTermLine("No recent public activity loaded.", "warn");
          break;
        }
        act.forEach((a) => {
          appendTermLine(`  [${a.date}] ${a.detail} -> ${a.repo_name}`);
        });
        break;
      }

      case "threats": {
        const list = state.threats?.threats || [];
        if (!list.length) {
          appendTermLine("No CISA KEV threat data loaded.", "warn");
          break;
        }
        list.forEach((t) => {
          appendTermLine(`  [${t.date_added}] ${t.cve_id} — ${t.vendor_product}`);
        });
        break;
      }

      case "news": {
        const articles = state.news?.articles || [];
        if (!articles.length) {
          appendTermLine("No InfoSec news briefings loaded.", "warn");
          break;
        }
        articles.forEach((a) => {
          appendTermLine(`  [${a.published_pkt}] (${a.source}) ${a.title}`);
        });
        break;
      }

      case "hash": {
        if (!argStr) {
          appendTermLine("Usage: hash <text>", "warn");
          break;
        }
        Promise.all([computeHash("SHA-256", argStr), computeHash("SHA-512", argStr)])
          .then(([h256, h512]) => {
            appendTermLine(`SHA-256 : ${h256}`);
            appendTermLine(`SHA-512 : ${h512}`);
          })
          .catch((err) => appendTermLine(err.message || "Hashing unavailable.", "warn"));
        break;
      }

      case "b64":
      case "hex": {
        const sub = (args[0] || "").toLowerCase();
        const payload = args.slice(1).join(" ");
        if (!payload || !["encode", "enc", "decode", "dec"].includes(sub)) {
          appendTermLine(`Usage: ${lower} <encode|decode> <text>`, "warn");
          break;
        }
        try {
          const isEnc = sub === "encode" || sub === "enc";
          const out = lower === "b64"
            ? (isEnc ? encodeBase64Utf8(payload) : decodeBase64Utf8(payload))
            : (isEnc ? encodeHex(payload) : decodeHex(payload));
          appendTermLine(out);
        } catch (err) {
          appendTermLine(err.message || "Codec error.", "warn");
        }
        break;
      }

      case "jwt": {
        if (!argStr) {
          appendTermLine("Usage: jwt <token>", "warn");
          break;
        }
        try {
          const { header, payload, statusLabel } = decodeJwt(argStr);
          appendTermLine(`Status  : ${statusLabel}`);
          appendTermLine(`Header  : ${JSON.stringify(header)}`);
          appendTermLine(`Payload : ${JSON.stringify(payload)}`);
        } catch (err) {
          appendTermLine(err.message || "Invalid JWT.", "warn");
        }
        break;
      }

      case "cidr": {
        if (!argStr) {
          appendTermLine("Usage: cidr <ip/prefix> (e.g. cidr 192.168.1.42/24)", "warn");
          break;
        }
        try {
          const res = calculateCidr(argStr);
          appendTermLine(`Network   : ${res.network} (${res.scope})`);
          appendTermLine(`Mask/Wild : ${res.netmask} / ${res.wildcard}`);
          appendTermLine(`Broadcast : ${res.broadcast}`);
          appendTermLine(`Hosts     : ${res.firstHost} - ${res.lastHost} (${res.usableHosts} usable)`);
        } catch (err) {
          appendTermLine(err.message || "Invalid CIDR.", "warn");
        }
        break;
      }

      case "theme": {
        const next = argStr.toLowerCase();
        if (!THEMES.includes(next)) {
          appendTermLine("Usage: theme <light|dark>", "warn");
          break;
        }
        state.theme = next;
        applyTheme();
        appendTermLine(`Theme switched to ${THEME_LABELS[next]}.`);
        showToast(`Theme: ${THEME_LABELS[next]}`);
        break;
      }

      case "skills":
        appendTermLine(`Languages : ${STACK_DATA.languages.join(", ")}`);
        appendTermLine(`Cloud     : ${STACK_DATA.cloud.join(", ")}`);
        appendTermLine(`RE & Sec  : ${STACK_DATA.exploitation.join(", ")}`);
        break;

      case "status": {
        const s = state.data?.stats || {};
        appendTermLine(`Public Repos : ${s.total_public_repos ?? "--"}`);
        appendTermLine(`Total Stars  : ${s.total_stars ?? "--"}`);
        appendTermLine(`Total Forks  : ${s.total_forks ?? "--"}`);
        appendTermLine(`Followers    : ${state.data?.profile?.followers ?? "--"}`);
        appendTermLine(`Theme        : ${THEME_LABELS[state.theme]}`);
        appendTermLine(`Last Sync    : ${state.data?.generated_date ?? "--"} (PKT)`);
        break;
      }

      case "social":
      case "contact":
        appendTermLine("GitHub    : https://github.com/AhmerKhanNiazi");
        appendTermLine("LinkedIn  : https://linkedin.com/in/AhmerKhanNiazi");
        appendTermLine("Instagram : https://instagram.com/igahmerkhan");
        break;

      case "clear":
        el.terminalOutput.innerHTML = "";
        break;

      default:
        appendTermLine(`bash: ${cmd}: command not found. Type 'help'.`, "warn");
    }
  }

  /* Scroll Progress, Scroll-Spy & Subtle Section Reveal */
  function initNavigationObservers() {
    window.addEventListener("scroll", () => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
      if (el.scrollProgress) el.scrollProgress.style.width = `${pct.toFixed(1)}%`;
      if (el.backToTop) el.backToTop.hidden = scrollTop < 420;
    }, { passive: true });

    const revealEls = Array.from(document.querySelectorAll(".reveal"));
    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      revealEls.forEach((node) => node.classList.add("is-visible"));
    } else {
      const revealObserver = new IntersectionObserver((entries, obs) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-visible");
          obs.unobserve(entry.target);
        });
      }, { threshold: 0.08 });
      revealEls.forEach((node) => revealObserver.observe(node));
    }

    if (!("IntersectionObserver" in window)) return;
    const navLinks = Array.from(el.hudLinks?.querySelectorAll("a") || []);
    const spyObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const id = entry.target.getAttribute("id");
        navLinks.forEach((link) => {
          link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
        });
      });
    }, { rootMargin: "-25% 0px -60% 0px" });

    document.querySelectorAll(".section-anchor[id]").forEach((sec) => spyObserver.observe(sec));
  }

  /* Event Bindings */
  function bindEvents() {
    el.navToggle?.addEventListener("click", () => {
      const open = el.hudLinks.classList.toggle("open");
      el.navToggle.setAttribute("aria-expanded", String(open));
    });

    el.hudLinks?.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        el.hudLinks.classList.remove("open");
        el.navToggle?.setAttribute("aria-expanded", "false");
      });
    });

    el.toggleThemeBtn?.addEventListener("click", () => {
      state.theme = state.theme === "light" ? "dark" : "light";
      applyTheme();
      showToast(`Theme: ${THEME_LABELS[state.theme]}`);
    });

    /* Command Palette */
    el.openCmdPalette?.addEventListener("click", openCommandPalette);
    document.querySelectorAll("[data-open-palette]").forEach((btn) => {
      btn.addEventListener("click", openCommandPalette);
    });
    el.closeCmdPalette?.addEventListener("click", () => closeCommandPalette(true));
    el.cmdPalette?.addEventListener("click", (e) => {
      if (e.target === el.cmdPalette) closeCommandPalette(true);
    });

    el.cmdPaletteInput?.addEventListener("input", (e) => {
      renderPaletteResults(e.target.value || "");
    });

    el.cmdPaletteInput?.addEventListener("keydown", (e) => {
      if (!state.paletteItems.length) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        state.paletteIndex = (state.paletteIndex + 1) % state.paletteItems.length;
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        state.paletteIndex = (state.paletteIndex - 1 + state.paletteItems.length) % state.paletteItems.length;
      } else if (e.key === "Enter") {
        e.preventDefault();
        runSelectedPaletteItem(state.paletteIndex);
        return;
      } else {
        return;
      }
      el.cmdPaletteList.querySelectorAll(".palette-item").forEach((itemEl, idx) => {
        const selected = idx === state.paletteIndex;
        itemEl.classList.toggle("selected", selected);
        itemEl.setAttribute("aria-selected", String(selected));
        if (selected) itemEl.scrollIntoView({ block: "nearest" });
      });
    });

    el.cmdPaletteList?.addEventListener("click", (e) => {
      const btn = e.target.closest(".palette-item[data-palette-idx]");
      if (!btn) return;
      runSelectedPaletteItem(Number(btn.getAttribute("data-palette-idx")));
    });

    /* Global Keyboard Shortcuts */
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (el.cmdPalette?.hidden) openCommandPalette();
        else closeCommandPalette(true);
        return;
      }
      if (e.key === "Escape") {
        if (el.cmdPalette && !el.cmdPalette.hidden) closeCommandPalette(true);
        else if (el.modal && !el.modal.hidden) closeRepoModal();
        return;
      }
      if (e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey) {
        const tag = (document.activeElement?.tagName || "").toLowerCase();
        if (tag === "input" || tag === "textarea" || tag === "select") return;
        if (el.cmdPalette?.hidden && el.modal?.hidden) {
          e.preventDefault();
          document.getElementById("projects")?.scrollIntoView();
          el.repoSearch?.focus();
        }
      }
    });

    /* Terminal */
    el.terminalForm?.addEventListener("submit", (e) => {
      e.preventDefault();
      handleTerminalCommand(el.terminalInput.value);
      el.terminalInput.value = "";
    });

    el.termClearBtn?.addEventListener("click", () => {
      if (el.terminalOutput) el.terminalOutput.innerHTML = "";
      el.terminalInput?.focus();
    });

    el.terminalInput?.addEventListener("keydown", (e) => {
      if (e.key === "ArrowUp") {
        if (!state.history.length) return;
        e.preventDefault();
        state.historyIndex = Math.min(state.historyIndex + 1, state.history.length - 1);
        el.terminalInput.value = state.history[state.historyIndex];
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        if (state.historyIndex <= 0) {
          state.historyIndex = -1;
          el.terminalInput.value = "";
        } else {
          state.historyIndex -= 1;
          el.terminalInput.value = state.history[state.historyIndex];
        }
      } else if (e.key === "Tab") {
        e.preventDefault();
        const current = el.terminalInput.value.trim().toLowerCase();
        if (!current) return;
        const match = TERMINAL_COMMANDS.find((c) => c.startsWith(current));
        if (match) el.terminalInput.value = match;
      }
    });

    document.querySelectorAll(".chip[data-cmd]").forEach((chip) => {
      chip.addEventListener("click", () => {
        const cmd = chip.getAttribute("data-cmd") || "";
        handleTerminalCommand(cmd);
        el.terminalInput?.focus();
      });
    });

    /* Repo Controls */
    el.repoSearch?.addEventListener("input", (e) => {
      state.searchQuery = e.target.value || "";
      renderRepos();
    });

    el.repoSort?.addEventListener("change", (e) => {
      state.sortBy = e.target.value || "stars";
      renderRepos();
    });

    el.languageFilters?.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-lang]");
      if (!btn) return;
      state.activeLang = btn.getAttribute("data-lang") || "ALL";
      renderLanguagePills();
      renderRepos();
    });

    el.liveSyncBtn?.addEventListener("click", async () => {
      el.liveSyncBtn.disabled = true;
      el.liveSyncBtn.textContent = "Syncing...";
      try {
        const live = await fetchLiveFromGitHub();
        applyData(live, `Live GitHub API synced (${live.generated_date} PKT)`);
        showToast("Live GitHub telemetry synced");
      } catch (err) {
        el.syncStatus.textContent = err.message || "Live sync failed.";
        showToast(err.message || "Live sync failed");
      } finally {
        el.liveSyncBtn.disabled = false;
        el.liveSyncBtn.textContent = "Sync";
      }
    });

    el.repoGrid?.addEventListener("click", (e) => {
      if (e.target.closest("[data-reset-filter]")) {
        resetRepoFilters();
        return;
      }
      const card = e.target.closest("[data-repo]");
      if (!card) return;
      openRepoModal(card.getAttribute("data-repo"));
    });

    el.repoGrid?.addEventListener("keydown", (e) => {
      if (e.key !== "Enter" && e.key !== " ") return;
      const card = e.target.closest("[data-repo]");
      if (!card) return;
      e.preventDefault();
      openRepoModal(card.getAttribute("data-repo"));
    });

    /* Intel Hub Tabs */
    const intelTabs = Array.from(document.querySelectorAll(".intel-tab[data-intel-tab]"));
    intelTabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => activateIntelTab(tab.getAttribute("data-intel-tab")));
      tab.addEventListener("keydown", (e) => {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        e.preventDefault();
        const nextIdx = e.key === "ArrowRight"
          ? (idx + 1) % intelTabs.length
          : (idx - 1 + intelTabs.length) % intelTabs.length;
        const nextTab = intelTabs[nextIdx];
        activateIntelTab(nextTab.getAttribute("data-intel-tab"));
        nextTab.focus();
      });
    });

    /* Stack Tabs */
    document.querySelectorAll(".stack-tab[data-tab]").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".stack-tab[data-tab]").forEach((t) => {
          t.classList.remove("active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("active");
        tab.setAttribute("aria-selected", "true");
        state.activeStackTab = tab.getAttribute("data-tab") || "languages";
        renderStackTab();
      });
    });

    /* Modal, Print & Copy */
    el.modalClose?.addEventListener("click", closeRepoModal);
    el.modal?.addEventListener("click", (e) => {
      if (e.target === el.modal) closeRepoModal();
    });

    el.modalCopyClone?.addEventListener("click", async () => {
      const cmd = el.modalCloneCmd.textContent || "";
      try {
        await navigator.clipboard.writeText(cmd);
        el.modalCopyClone.textContent = "Copied!";
        showToast("git clone command copied");
        window.setTimeout(() => { el.modalCopyClone.textContent = "Copy"; }, 1400);
      } catch {
        el.modalCopyClone.textContent = "Select & Copy";
      }
    });

    el.printResumeBtn?.addEventListener("click", () => {
      window.print();
    });

    el.copyPortfolioBtn?.addEventListener("click", async () => {
      const url = "https://ahmerkhanniazi.github.io/AhmerKhanNiazi/";
      try {
        await navigator.clipboard.writeText(url);
        el.copyPortfolioBtn.textContent = "Copied Portfolio URL!";
        showToast("Portfolio URL copied to clipboard");
        window.setTimeout(() => { el.copyPortfolioBtn.textContent = "Copy Portfolio URL"; }, 1600);
      } catch {
        el.copyPortfolioBtn.textContent = url;
      }
    });

    el.backToTop?.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion ? "auto" : "smooth" });
    });

    /* Cyber Security Lab Events */
    document.querySelectorAll(".lab-tab[data-lab-tab]").forEach((tab) => {
      tab.addEventListener("click", () => {
        activateLabTab(tab.getAttribute("data-lab-tab"));
      });
    });

    el.labHashInput?.addEventListener("input", updateLabHashes);
    el.labEncEncode?.addEventListener("click", () => runLabCodec("encode"));
    el.labEncDecode?.addEventListener("click", () => runLabCodec("decode"));
    el.labEncSwap?.addEventListener("click", () => {
      if (!el.labEncOutput.value) return;
      el.labEncInput.value = el.labEncOutput.value;
      el.labEncOutput.value = "";
      el.labEncStatus.textContent = "Swapped output to input";
    });

    el.labJwtDecode?.addEventListener("click", runLabJwt);
    el.labJwtSample?.addEventListener("click", () => {
      const sampleHeader = encodeBase64Utf8(JSON.stringify({ alg: "HS256", typ: "JWT" }))
        .replace(/=+$/, "").replace(/\+/g, "-").replace(/\//g, "_");
      const samplePayload = encodeBase64Utf8(JSON.stringify({
        sub: "ahmer-khan-niazi",
        role: "security-researcher",
        org: "IQRA-University",
        iat: 1765368000,
        exp: 1893456000
      })).replace(/=+$/, "").replace(/\+/g, "-").replace(/\//g, "_");
      el.labJwtInput.value = `${sampleHeader}.${samplePayload}.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c`;
      runLabJwt();
      showToast("Sample JWT loaded & decoded");
    });

    el.labCidrCalc?.addEventListener("click", runLabCidr);
    el.labCidrInput?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        runLabCidr();
      }
    });

    document.querySelectorAll(".cidr-preset[data-cidr]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!el.labCidrInput) return;
        el.labCidrInput.value = btn.getAttribute("data-cidr") || "192.168.1.42/24";
        runLabCidr();
      });
    });

    document.querySelectorAll("[data-copy-target]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const targetEl = document.getElementById(btn.getAttribute("data-copy-target"));
        const text = targetEl ? (targetEl.value ?? targetEl.textContent ?? "") : "";
        if (!text) return;
        try {
          await navigator.clipboard.writeText(text);
          const orig = btn.textContent;
          btn.textContent = "Copied!";
          showToast("Copied to clipboard");
          window.setTimeout(() => { btn.textContent = orig; }, 1300);
        } catch {
          btn.textContent = "Failed";
        }
      });
    });
  }

  /* Init */
  updatePktClock();
  window.setInterval(updatePktClock, 1000);
  applyTheme(false);
  renderStackTab();
  bindEvents();
  initNavigationObservers();
  updateLabHashes();
  runLabCidr();
  runBootSequence();
  loadInitialData();
  loadSecondaryFeeds();
})();
