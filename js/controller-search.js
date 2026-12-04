/* Live candidate preview for the Atlanta controller page.
   Skills:  GET https://100xrecruiting.com/api/public/search-filters?title=
   Results: GET https://100xrecruiting.com/api/public/candidate-search?title=&zip=&miles=&min_years=&skills=&edu=
   Titles:  GET https://100xrecruiting.com/api/public/search-titles?q=  (max 10, titles only).
   If that call fails, suggestions fall back to the public title catalog.
   Cards show at most 9: ref, title, city, state, degree, and titles when the API sends it.
   The count uses the real total key. It never invents a larger number.
   SEARCH_CITY_FIRST_v1: the search needs a ZIP, so on load it uses the page's own
   data-zip and data-miles (Buckhead, Marietta...). If that comes back empty it widens
   to metro Atlanta and says so. A ZIP the visitor enters is searched as is.
   SEARCH_MILES_FIX_v1: the search takes 10, 25 or 50 miles (anything else runs as 25),
   so metro Atlanta is 50 miles and the radius menu offers only those three. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (typeof document !== "undefined") api.mount();
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  /* Staff Financial Group main number. The banner text and its tel: link both come from this. */
  var RECRUITER_PHONE = "404-250-0790";
  var FILTERS_URL = "https://100xrecruiting.com/api/public/search-filters";
  var SEARCH_URL = "https://100xrecruiting.com/api/public/candidate-search";
  var TITLES_URL = "https://100xrecruiting.com/api/public/search-titles";
  /* Titles published on https://100xrecruiting.com/search (window.PCS_TITLES). Used only if search-titles fails. */
  var PUBLIC_CATALOG = [
    "Controller", "Assistant Controller", "Corporate Controller", "Accounting Controller",
    "Staff Accountant", "Senior Accountant", "General Accountant", "Accountant",
    "Payroll Specialist", "Payroll Manager", "Payroll Administrator", "Payroll Accountant", "Payroll Supervisor",
    "Full Charge Bookkeeper", "Bookkeeper", "Accounting Clerk",
    "Tax Accountant", "Tax Analyst", "Tax Manager", "Tax Senior", "Tax Preparer", "Senior Tax Accountant", "Tax Associate",
    "Accounts Payable Specialist", "Accounts Payable Manager", "Accounts Receivable Specialist", "Accounts Receivable Manager",
    "AP Specialist", "AR Specialist",
    "CFO", "Chief Financial Officer", "VP of Finance", "VP Finance",
    "Financial Analyst", "Senior Financial Analyst", "FP&A Analyst",
    "Auditor", "Senior Auditor", "Audit Manager", "Internal Auditor", "Staff Auditor",
    "Legal Assistant", "Paralegal", "Litigation Paralegal", "Legal Secretary", "Docketing Clerk", "Legal Administrator",
    "Attorney", "Associate Attorney", "Litigation Assistant"
  ];
  var MAX_SELECT = 5;
  var MAX_CARDS = 9;
  var MAX_SUGGEST = 10;
  var REF_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$/;
  var ZIP_PATTERN = /^\d{5}(?:-\d{4})?$/;
  var DEFAULT_EDU = ["Associate", "Bachelors", "Masters", "Doctorate"];
  var DEFAULT_YEARS = ["1", "3", "5", "7", "10"];

  function recruiterTelHref(display) {
    var digits = String(display == null ? "" : display).replace(/\D/g, "");
    if (digits.length === 10) digits = "1" + digits;
    return digits ? "tel:+" + digits : "";
  }

  function cleanText(value, max) {
    if (typeof value !== "string") return "";
    var text = value.replace(/\s+/g, " ").trim();
    if (!text) return "";
    return text.slice(0, max || 120);
  }

  function stringList(value) {
    var source = value;
    if (typeof source === "string") source = source.split(",");
    if (!Array.isArray(source)) return [];
    var out = [];
    source.forEach(function (item) {
      var text = "";
      if (typeof item === "string") text = item;
      else if (typeof item === "number" && isFinite(item)) text = String(item);
      else if (item && typeof item.name === "string") text = item.name;
      else if (item && typeof item.label === "string") text = item.label;
      else if (item && typeof item.value === "string") text = item.value;
      text = cleanText(text, 80);
      if (text && out.indexOf(text) === -1) out.push(text);
    });
    return out;
  }

  function educationChoices(raw) {
    var list = Array.isArray(raw) ? raw : [];
    var out = [];
    list.forEach(function (item) {
      if (typeof item === "string") {
        var text = cleanText(item, 80);
        if (text) out.push({ value: text, label: text });
        return;
      }
      if (!item || typeof item !== "object") return;
      var value = item.value == null ? "" : String(item.value).trim();
      var label = cleanText(item.label || item.name || value, 80);
      if (!value) return;
      out.push({ value: value, label: label || value });
    });
    if (!out.length) {
      return DEFAULT_EDU.map(function (text) { return { value: text, label: text }; });
    }
    return out;
  }

  function filtersFrom(data) {
    var bag = data && typeof data === "object" && !Array.isArray(data) ? data : {};
    var nested = bag.filters && typeof bag.filters === "object" ? bag.filters : {};
    var skills = stringList(Array.isArray(data) ? data : (bag.skills || nested.skills));
    var education = educationChoices(bag.education || bag.edu || nested.education || nested.edu);
    var years = stringList(bag.years || bag.min_years || nested.years || nested.min_years).filter(function (item) {
      return /^\d+$/.test(item);
    });
    return {
      skills: skills,
      education: education.length ? education : DEFAULT_EDU.slice(),
      years: years.length ? years : DEFAULT_YEARS.slice()
    };
  }

  function resultItems(data) {
    var list = [];
    if (Array.isArray(data)) list = data;
    else if (data && typeof data === "object") {
      if (Array.isArray(data.results)) list = data.results;
      else if (Array.isArray(data.candidates)) list = data.candidates;
      else if (Array.isArray(data.items)) list = data.items;
    }
    return list.filter(function (item) {
      return item && typeof item === "object";
    }).slice(0, MAX_CARDS);
  }

  function resultTotal(data) {
    if (!data || typeof data !== "object" || Array.isArray(data)) return null;
    if (!Object.prototype.hasOwnProperty.call(data, "total")) return null;
    var n = data.total;
    if (typeof n === "string" && /^\d+$/.test(n.trim())) n = Number(n.trim());
    if (typeof n !== "number" || !isFinite(n) || n < 0 || Math.floor(n) !== n) return null;
    return n;
  }

  function resultCity(data) {
    if (!data || typeof data !== "object" || Array.isArray(data)) return "";
    return cleanText(data.city, 80) || cleanText(data.near, 80);
  }

  function countLine(shown, total) {
    if (typeof total === "number") return "Top " + shown + " of " + total + " candidates";
    if (shown < MAX_CARDS) return "Top " + shown + " of " + shown + " candidates";
    return "Top " + shown + " candidates";
  }

  /* search-titles sometimes returns a Python dict as text, such as {'name': 'staff accountant'}. */
  function plainTitle(value) {
    var text = "";
    var fromDict = false;
    if (typeof value === "string") text = value;
    else if (value && typeof value === "object") {
      fromDict = true;
      if (typeof value.name === "string") text = value.name;
      else if (typeof value.title === "string") text = value.title;
      else if (typeof value.label === "string") text = value.label;
    }
    text = String(text || "").replace(/\s+/g, " ").trim();
    if (!text) return "";
    if (/[{[\]]/.test(text) || /['"]\s*(?:name|title)\s*['"]\s*:/i.test(text)) {
      var match = text.match(/['"]\s*(?:name|title)\s*['"]\s*:\s*['"]([^'"]+)/i);
      if (!match) return "";
      text = match[1].replace(/\s+/g, " ").trim();
      fromDict = true;
    }
    if (fromDict && text && text === text.toLowerCase()) {
      text = text.replace(/\b([a-z])/g, function (letter) { return letter.toUpperCase(); });
    }
    if (!text || text.length < 2) return "";
    if (/[{}[\]<>]/.test(text) || /['"]\s*:/.test(text)) return "";
    if (!/[A-Za-z]/.test(text)) return "";
    if (/^(null|none|undefined|nan|n\/a)$/i.test(text)) return "";
    return text.slice(0, 90);
  }

  function suggestTitles(data) {
    var list = [];
    if (Array.isArray(data)) list = data;
    else if (data && Array.isArray(data.titles)) list = data.titles;
    else if (data && Array.isArray(data.results)) list = data.results;
    var out = [];
    var seen = {};
    list.forEach(function (item) {
      var text = plainTitle(item);
      var key = text.toLowerCase();
      if (!text || seen[key]) return;
      seen[key] = true;
      out.push(text);
    });
    return out.slice(0, MAX_SUGGEST);
  }

  function catalogTitles(query) {
    var q = String(query || "").trim().toLowerCase().replace(/\s+/g, " ");
    if (q.length < 2) return [];
    var words = q.match(/[a-z0-9]+/g) || [];
    function rank(title) {
      var text = title.toLowerCase();
      if (text.indexOf(q) === 0) return 3;
      if (text.indexOf(q) !== -1) return 2;
      var tokens = text.match(/[a-z0-9]+/g) || [];
      var at = 0;
      var i;
      for (i = 0; i < tokens.length && at < words.length; i++) {
        if (tokens[i].indexOf(words[at]) === 0) at++;
      }
      return words.length && at === words.length ? 1 : 0;
    }
    var scored = [];
    PUBLIC_CATALOG.forEach(function (title) {
      var score = rank(title);
      if (score) scored.push({ score: score, title: title });
    });
    scored.sort(function (a, b) {
      if (b.score !== a.score) return b.score - a.score;
      return a.title.toLowerCase() < b.title.toLowerCase() ? -1 : 1;
    });
    var out = [];
    scored.forEach(function (item) {
      if (out.length < MAX_SUGGEST && out.indexOf(item.title) === -1) out.push(item.title);
    });
    return out;
  }

  /* For a ZIP the visitor entered. Page searches use the page's own wording (data-place). */
  function placePhrase(city) {
    return city ? "near " + city : "near your ZIP";
  }

  /* Where the search goes when this page loads: the page's own ZIP first, then metro
     Atlanta if that is empty. The 100X search needs a ZIP, so pages without one
     (remote roles, the role index) start at metro Atlanta. */
  /* The 100X search takes 10, 25 or 50 miles and reads anything else as 25
     (MILES_CHOICES in its public_candidate_search.py), so metro Atlanta is 50. */
  var API_MILES = ["10", "25", "50"];
  var METRO_STEP = { zip: "30303", miles: "50", place: "in metro Atlanta" };

  function apiMiles(miles) {
    miles = cleanText(miles, 3);
    return API_MILES.indexOf(miles) !== -1 ? miles : "25";
  }

  function locationSteps(zip, miles, place) {
    zip = cleanText(zip, 10);
    place = cleanText(place, 80);
    var steps = [];
    /* A page that already says "in metro Atlanta" (the role hubs) searches metro Atlanta. */
    if (ZIP_PATTERN.test(zip) && place !== METRO_STEP.place) {
      steps.push({ zip: zip, miles: apiMiles(miles), place: place || "near " + zip });
    }
    var first = steps[0];
    if (!first || first.zip !== METRO_STEP.zip || Number(first.miles) < Number(METRO_STEP.miles)) {
      steps.push(METRO_STEP);
    }
    return steps;
  }

  function widenNote(role, from, to) {
    return "No " + role + " candidates " + from.place + " right now, so these are " + to.place + ".";
  }

  function emptyNote(role, place, ownZip) {
    var line = "No matching " + role + " candidates " + place + " right now.";
    if (ownZip) line += " Try a wider radius, or call " + RECRUITER_PHONE + " and a recruiter will look for you.";
    else line += " Call " + RECRUITER_PHONE + " and a recruiter will look for you.";
    return line;
  }

  function refId(item) {
    var ref = item && item.ref;
    if (typeof ref === "number" && isFinite(ref)) ref = String(Math.trunc(ref));
    if (typeof ref !== "string") return "";
    ref = ref.trim();
    return REF_PATTERN.test(ref) ? ref : "";
  }

  /* PUBLIC_CARD_FACTS_v1 sends rank (A, B, or C) and star_rating (1 to 5). Anything else stays hidden. */
  function cardRank(item) {
    if (!item || typeof item !== "object" || !Object.prototype.hasOwnProperty.call(item, "rank")) return "";
    var text = String(item.rank == null ? "" : item.rank).trim().toUpperCase();
    return text === "A" || text === "B" || text === "C" ? text : "";
  }

  function cardStars(item) {
    if (!item || typeof item !== "object" || !Object.prototype.hasOwnProperty.call(item, "star_rating")) return null;
    var value = item.star_rating;
    if (typeof value === "string" && /^\d+$/.test(value.trim())) value = Number(value.trim());
    if (typeof value !== "number" || !isFinite(value) || Math.floor(value) !== value) return null;
    if (value < 1 || value > 5) return null;
    return value;
  }

  function titlesHeld(item) {
    var titles = item && item.titles;
    if (Array.isArray(titles)) {
      var parts = stringList(titles);
      if (parts.length) return parts.join(", ");
    } else {
      var asText = cleanText(titles, 200);
      if (asText) return asText;
    }
    return cleanText(item && item.title, 120);
  }

  function whereText(item) {
    var city = cleanText(item && item.city, 80);
    var state = cleanText(item && item.state, 40);
    if (city && state) return city + ", " + state;
    return city || state;
  }

  function yearsText(item) {
    var years = item && item.years;
    if (typeof years === "string" && /^\d+$/.test(years.trim())) years = Number(years.trim());
    if (typeof years !== "number" || !isFinite(years) || years < 0) return "";
    var n = Math.round(years);
    return n === 1 ? "1 year of experience" : n + " years of experience";
  }

  function svgIcon(paths) {
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("class", "talent-ico");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "2");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
    paths.forEach(function (d) {
      var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      svg.appendChild(path);
    });
    return svg;
  }

  var BUILDING_PATHS = [
    "M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18",
    "M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2",
    "M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2",
    "M10 6h4",
    "M10 10h4",
    "M10 14h4",
    "M10 18h4"
  ];
  var CAP_PATHS = [
    "M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z",
    "M22 10v6",
    "M6 12.5V16a6 3 0 0 0 12 0v-3.5"
  ];

  function mount() {
    var rootEl = document.getElementById("talent-results");
    if (!rootEl) return;

    var roleEl = document.getElementById("talent-role");
    var placeEl = document.getElementById("talent-place");
    var titleInput = document.getElementById("talent-title");
    var heroTitle = document.getElementById("ctrl-title");
    var countEl = document.getElementById("talent-count");
    var emptyEl = document.getElementById("talent-empty");
    var fallbackEl = document.getElementById("talent-fallback");
    var bannerEl = document.getElementById("talent-banner");
    var connectEl = document.getElementById("talent-connect");
    var gridEl = document.getElementById("talent-grid");
    var limitEl = document.getElementById("talent-limit");
    var zipInput = document.getElementById("talent-zip");
    var milesInput = document.getElementById("talent-miles");
    var zipError = document.getElementById("talent-zip-error");
    var skillsList = document.getElementById("talent-skills-list");
    var skillsMsg = document.getElementById("talent-skills-msg");
    var eduList = document.getElementById("talent-edu");
    var yearsList = document.getElementById("talent-years");
    var suggestList = document.getElementById("talent-suggest");
    var clearTitleBtn = document.getElementById("talent-clear-title");
    var previewBtn = document.getElementById("talent-preview");

    var pageSteps = locationSteps(
      rootEl.getAttribute("data-zip"),
      rootEl.getAttribute("data-miles"),
      rootEl.getAttribute("data-place")
    );
    var applied = { zip: pageSteps[0].zip, miles: pageSteps[0].miles, skills: [], edu: "", minYears: "" };
    /* True once the visitor applies a ZIP of their own; then there is no widening. */
    var ownLocation = false;
    var searchSeq = 0;
    var widenEl = null;
    var selected = [];
    var skillChoices = [];
    var searchTimer = 0;
    var searchAbort = null;
    var skillsAbort = null;
    var openName = "";

    function titleValue() {
      return titleInput ? titleInput.value.trim() : "";
    }

    /* The page's own wording ("Controller", or "accounting" ... "by role" on the role index),
       kept when no job title is chosen. */
    var defaultRole = (roleEl && roleEl.textContent.trim()) || "Controller";
    var defaultPlace = placeEl ? placeEl.textContent : "";

    function roleName() {
      return titleValue() || defaultRole;
    }

    function updateRole() {
      if (roleEl) roleEl.textContent = roleName();
    }

    function setWidened(text) {
      if (!widenEl && text && countEl && countEl.parentNode) {
        widenEl = document.createElement("p");
        widenEl.id = "talent-widened";
        widenEl.className = "talent-count";
        countEl.parentNode.insertBefore(widenEl, countEl.nextSibling);
      }
      if (!widenEl) return;
      widenEl.textContent = text;
      widenEl.hidden = !text;
    }

    function optInHref(withRefs) {
      var params = new URLSearchParams();
      var title = titleValue();
      if (title) params.set("title", title);
      if (applied.zip) params.set("zip", applied.zip);
      if (withRefs && selected.length) params.set("refs", selected.join(","));
      var query = params.toString();
      return "opt-in.html" + (query ? "?" + query : "");
    }

    function updateLinks() {
      if (fallbackEl) fallbackEl.setAttribute("href", optInHref(false));
      if (connectEl) connectEl.setAttribute("href", optInHref(true));
    }

    function syncTitle(source) {
      var value = source.value;
      if (titleInput && titleInput !== source && titleInput.value !== value) titleInput.value = value;
      if (heroTitle && heroTitle !== source && heroTitle.value !== value) heroTitle.value = value;
      updateLinks();
    }

    function setPill(name, on) {
      var button = rootEl.querySelector('[data-panel-open="' + name + '"]');
      if (button) button.classList.toggle("is-set", on);
    }

    function syncPills() {
      setPill("location", !!applied.zip);
      setPill("skills", applied.skills.length > 0);
      setPill("education", !!applied.edu);
      setPill("years", !!applied.minYears);
    }

    function closePanels() {
      openName = "";
      rootEl.querySelectorAll(".talent-panel").forEach(function (panel) {
        panel.hidden = true;
      });
      rootEl.querySelectorAll("[data-panel-open]").forEach(function (button) {
        button.setAttribute("aria-expanded", "false");
      });
    }

    function placePanel(panel) {
      panel.style.left = "0px";
      var rect = panel.getBoundingClientRect();
      var overflow = rect.right - (window.innerWidth - 12);
      if (overflow > 0) panel.style.left = (-overflow) + "px";
      var left = panel.getBoundingClientRect().left;
      if (left < 12) panel.style.left = (parseFloat(panel.style.left) + (12 - left)) + "px";
    }

    function openPanel(name) {
      if (openName === name) {
        closePanels();
        return;
      }
      closePanels();
      var panel = document.getElementById("talent-panel-" + name);
      var button = rootEl.querySelector('[data-panel-open="' + name + '"]');
      if (!panel || !button) return;
      if (name === "location" && zipInput && milesInput) {
        zipInput.value = applied.zip;
        milesInput.value = applied.miles || "25";
        if (zipError) zipError.hidden = true;
      }
      if (name === "skills") syncSkillChecks();
      if (name === "education") syncChoice(eduList, "talent-edu", applied.edu);
      if (name === "years") syncChoice(yearsList, "talent-years", applied.minYears);
      panel.hidden = false;
      button.setAttribute("aria-expanded", "true");
      openName = name;
      placePanel(panel);
      var focusTarget = panel.querySelector("input, select, button");
      if (focusTarget) focusTarget.focus();
    }

    function syncChoice(list, groupName, value) {
      if (!list) return;
      var radios = list.querySelectorAll('input[name="' + groupName + '"]');
      radios.forEach(function (radio) {
        radio.checked = radio.value === value;
      });
    }

    function fillChoices(list, groupName, options, current) {
      if (!list) return;
      list.textContent = "";
      var any = document.createElement("label");
      var anyInput = document.createElement("input");
      anyInput.type = "radio";
      anyInput.name = groupName;
      anyInput.value = "";
      anyInput.checked = !current;
      any.appendChild(anyInput);
      any.appendChild(document.createTextNode("Any"));
      list.appendChild(any);
      options.forEach(function (option) {
        var value = typeof option === "string" ? option : String((option && option.value) || "");
        var text = typeof option === "string" ? option : String((option && (option.label || option.value)) || "");
        if (!value) return;
        var label = document.createElement("label");
        var input = document.createElement("input");
        input.type = "radio";
        input.name = groupName;
        input.value = value;
        input.checked = value === current;
        label.appendChild(input);
        label.appendChild(document.createTextNode(groupName === "talent-years" ? value + "+ years" : text));
        list.appendChild(label);
      });
    }

    function syncSkillChecks() {
      if (!skillsList) return;
      skillsList.querySelectorAll('input[type="checkbox"]').forEach(function (box) {
        box.checked = applied.skills.indexOf(box.value) !== -1;
      });
    }

    function renderSkillChoices() {
      if (!skillsList || !skillsMsg) return;
      skillsList.textContent = "";
      if (!skillChoices.length) {
        skillsList.hidden = true;
        skillsMsg.hidden = false;
        return;
      }
      skillsMsg.hidden = true;
      skillsList.hidden = false;
      skillChoices.forEach(function (skill) {
        var label = document.createElement("label");
        var input = document.createElement("input");
        input.type = "checkbox";
        input.value = skill;
        input.checked = applied.skills.indexOf(skill) !== -1;
        label.appendChild(input);
        label.appendChild(document.createTextNode(skill));
        skillsList.appendChild(label);
      });
    }

    function readCheckedSkills() {
      if (!skillsList) return [];
      var values = [];
      skillsList.querySelectorAll('input[type="checkbox"]:checked').forEach(function (box) {
        values.push(box.value);
      });
      return values;
    }

    function showLoading() {
      if (countEl) {
        countEl.hidden = false;
        countEl.textContent = "Loading candidates…";
      }
      if (emptyEl) emptyEl.hidden = true;
      if (bannerEl) bannerEl.hidden = true;
      if (gridEl) {
        gridEl.hidden = true;
        gridEl.textContent = "";
      }
      if (limitEl) limitEl.hidden = true;
      setWidened("");
    }

    function showEmpty(message, place) {
      selected = [];
      if (countEl) countEl.hidden = true;
      if (bannerEl) bannerEl.hidden = true;
      if (gridEl) {
        gridEl.hidden = true;
        gridEl.textContent = "";
      }
      if (limitEl) limitEl.hidden = true;
      setWidened("");
      if (placeEl && place) placeEl.textContent = place;
      if (emptyEl) {
        emptyEl.textContent = "";
        if (message) {
          var line = document.createElement("p");
          line.className = "talent-empty";
          line.textContent = message;
          emptyEl.appendChild(line);
        }
        emptyEl.hidden = false;
      }
      updateLinks();
    }

    function showResults(data, step, widenedFrom) {
      var items = resultItems(data);
      var keep = {};
      items.forEach(function (item) {
        var ref = refId(item);
        if (ref) keep[ref] = true;
      });
      selected = selected.filter(function (ref) { return keep[ref]; }).slice(0, MAX_SELECT);
      if (placeEl) placeEl.textContent = ownLocation ? placePhrase(resultCity(data)) : step.place;
      setWidened(widenedFrom ? widenNote(roleName(), widenedFrom, step) : "");
      if (countEl) {
        countEl.hidden = false;
        countEl.textContent = countLine(items.length, resultTotal(data));
      }
      if (emptyEl) emptyEl.hidden = true;
      if (limitEl) limitEl.hidden = true;
      if (bannerEl) bannerEl.hidden = false;
      if (gridEl) {
        gridEl.hidden = false;
        gridEl.textContent = "";
        items.forEach(function (item) { gridEl.appendChild(renderCard(item)); });
      }
      updateLinks();
    }

    function renderCard(item) {
      var card = document.createElement("article");
      card.className = "talent-card";
      var ref = refId(item);
      var title = cleanText(item.title, 120) || "Controller";
      var where = whereText(item);
      var held = titlesHeld(item);
      var degree = cleanText(item.degree, 80);

      var top = document.createElement("div");
      top.className = "talent-card-top";
      var wrap = document.createElement("div");
      wrap.className = "talent-title-wrap";
      var mark = document.createElement("img");
      mark.className = "talent-mark";
      mark.src = "/img/sfg-mark.png";
      mark.alt = "Staff Financial Group";
      mark.width = 22;
      mark.height = 26;
      wrap.appendChild(mark);
      var heading = document.createElement("h3");
      heading.textContent = title;
      wrap.appendChild(heading);
      top.appendChild(wrap);

      if (ref) {
        var box = document.createElement("input");
        box.type = "checkbox";
        box.className = "talent-check";
        box.checked = selected.indexOf(ref) !== -1;
        box.setAttribute("aria-label", "Select this " + title);
        if (box.checked) card.classList.add("is-selected");
        box.addEventListener("change", function () {
          if (box.checked) {
            if (selected.length >= MAX_SELECT) {
              box.checked = false;
              if (limitEl) {
                limitEl.hidden = false;
                limitEl.textContent = "Select up to 5 candidates.";
              }
              return;
            }
            selected.push(ref);
          } else {
            selected = selected.filter(function (id) { return id !== ref; });
            if (limitEl) limitEl.hidden = true;
          }
          card.classList.toggle("is-selected", box.checked);
          updateLinks();
        });
        top.appendChild(box);
      }
      card.appendChild(top);

      if (where) {
        var place = document.createElement("p");
        place.className = "talent-where";
        place.textContent = where;
        card.appendChild(place);
      }

      var rank = cardRank(item);
      var stars = cardStars(item);
      if (rank || stars != null) {
        var grade = document.createElement("p");
        grade.className = "talent-grade";
        if (rank) {
          var badge = document.createElement("span");
          badge.className = "talent-rank";
          badge.textContent = rank;
          badge.setAttribute("aria-label", "Grade " + rank);
          grade.appendChild(badge);
        }
        if (stars != null) {
          var glyphs = document.createElement("span");
          glyphs.className = "talent-stars";
          glyphs.setAttribute("aria-label", stars + " out of 5 stars");
          glyphs.appendChild(document.createTextNode("★★★★★".slice(0, stars)));
          var emptyStars = document.createElement("span");
          emptyStars.className = "is-empty";
          emptyStars.textContent = "☆☆☆☆☆".slice(0, 5 - stars);
          glyphs.appendChild(emptyStars);
          grade.appendChild(glyphs);
        }
        card.appendChild(grade);
      }

      var rule = document.createElement("hr");
      rule.className = "talent-rule";
      card.appendChild(rule);

      if (held) {
        var titles = document.createElement("p");
        titles.className = "talent-meta";
        titles.appendChild(svgIcon(BUILDING_PATHS));
        var titlesText = document.createElement("span");
        titlesText.textContent = held;
        titles.appendChild(titlesText);
        card.appendChild(titles);
      }
      if (degree) {
        var school = document.createElement("p");
        school.className = "talent-meta";
        school.appendChild(svgIcon(CAP_PATHS));
        var degreeText = document.createElement("span");
        degreeText.textContent = degree;
        school.appendChild(degreeText);
        card.appendChild(school);
      }
      return card;
    }

    /* stepIndex walks pageSteps (the page's city, then metro Atlanta) until one has
       candidates. A ZIP the visitor entered is a single step. */
    function search(stepIndex) {
      if (searchAbort) searchAbort.abort();
      searchAbort = typeof AbortController !== "undefined" ? new AbortController() : null;
      var seq = ++searchSeq;
      var steps = ownLocation
        ? [{ zip: applied.zip, miles: applied.miles || "25", place: "" }]
        : pageSteps;
      var index = typeof stepIndex === "number" ? stepIndex : 0;
      var step = steps[index];
      if (!ownLocation) {
        applied.zip = step.zip;
        applied.miles = step.miles;
        if (placeEl) placeEl.textContent = step.place;
        syncPills();
      }
      showLoading();
      updateRole();
      updateLinks();
      if (!titleValue()) {
        showEmpty("Choose a job title to preview candidates.", defaultPlace);
        return;
      }
      var params = new URLSearchParams();
      params.set("title", titleValue());
      params.set("zip", step.zip);
      params.set("miles", step.miles);
      params.set("min_years", applied.minYears);
      params.set("skills", applied.skills.join(","));
      params.set("edu", applied.edu);
      var options = { headers: { Accept: "application/json" } };
      if (searchAbort) options.signal = searchAbort.signal;
      fetch(SEARCH_URL + "?" + params.toString(), options)
        .then(function (res) {
          if (!res.ok) throw new Error("search failed");
          return res.json();
        })
        .then(function (data) {
          if (seq !== searchSeq) return;
          if (resultItems(data).length) {
            showResults(data, step, index > 0 ? steps[0] : null);
          } else if (index + 1 < steps.length) {
            search(index + 1);
          } else {
            var place = ownLocation ? placePhrase(resultCity(data)) : step.place;
            showEmpty(emptyNote(roleName(), place, ownLocation), place);
          }
        })
        .catch(function (err) {
          if (err && err.name === "AbortError") return;
          if (seq !== searchSeq) return;
          showEmpty("The candidate preview is not loading right now. Call " + RECRUITER_PHONE + " and a recruiter will look for you.");
        });
    }

    function loadSkills() {
      if (skillsAbort) skillsAbort.abort();
      skillsAbort = typeof AbortController !== "undefined" ? new AbortController() : null;
      if (skillsMsg) {
        skillsMsg.hidden = false;
        skillsMsg.textContent = "Loading skills…";
      }
      if (skillsList) skillsList.hidden = true;
      var params = new URLSearchParams();
      params.set("title", titleValue());
      var options = { headers: { Accept: "application/json" } };
      if (skillsAbort) options.signal = skillsAbort.signal;
      fetch(FILTERS_URL + "?" + params.toString(), options)
        .then(function (res) {
          if (!res.ok) throw new Error("filters failed");
          return res.json();
        })
        .then(function (data) {
          var filters = filtersFrom(data);
          skillChoices = filters.skills;
          applied.skills = applied.skills.filter(function (skill) {
            return skillChoices.indexOf(skill) !== -1;
          });
          if (!skillChoices.length && skillsMsg) skillsMsg.textContent = "No skills listed for this title.";
          renderSkillChoices();
          fillChoices(eduList, "talent-edu", filters.education, applied.edu);
          fillChoices(yearsList, "talent-years", filters.years, applied.minYears);
          syncPills();
        })
        .catch(function (err) {
          if (err && err.name === "AbortError") return;
          skillChoices = [];
          if (skillsMsg) skillsMsg.textContent = "Skills are unavailable right now.";
          renderSkillChoices();
          fillChoices(eduList, "talent-edu", DEFAULT_EDU, applied.edu);
          fillChoices(yearsList, "talent-years", DEFAULT_YEARS, applied.minYears);
        });
    }

    function schedule() {
      applied.skills = [];
      syncPills();
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(function () {
        loadSkills();
        search();
      }, 300);
    }

    function applyLocation() {
      var zip = zipInput ? zipInput.value.trim() : "";
      if (zip && !ZIP_PATTERN.test(zip)) {
        if (zipError) zipError.hidden = false;
        return;
      }
      if (zipError) zipError.hidden = true;
      /* An empty ZIP goes back to the page's own location. */
      ownLocation = !!zip;
      applied.zip = zip;
      applied.miles = zip && milesInput ? milesInput.value : "";
      closePanels();
      syncPills();
      updateLinks();
      search();
    }

    function applySkills() {
      applied.skills = readCheckedSkills();
      closePanels();
      syncPills();
      search();
    }

    function checkedValue(list, groupName) {
      if (!list) return "";
      var chosen = list.querySelector('input[name="' + groupName + '"]:checked');
      return chosen ? chosen.value : "";
    }

    function applyEducation() {
      applied.edu = checkedValue(eduList, "talent-edu");
      closePanels();
      syncPills();
      search();
    }

    function applyYears() {
      applied.minYears = checkedValue(yearsList, "talent-years");
      closePanels();
      syncPills();
      search();
    }

    function clearLocation() {
      ownLocation = false;
      applied.zip = "";
      applied.miles = "";
      if (zipInput) zipInput.value = "";
      if (milesInput) milesInput.value = "25";
      if (zipError) zipError.hidden = true;
      closePanels();
      syncPills();
      updateLinks();
      search();
    }

    function clearSkills() {
      applied.skills = [];
      syncSkillChecks();
      closePanels();
      syncPills();
      search();
    }

    function clearEducation() {
      applied.edu = "";
      syncChoice(eduList, "talent-edu", "");
      closePanels();
      syncPills();
      search();
    }

    function clearYears() {
      applied.minYears = "";
      syncChoice(yearsList, "talent-years", "");
      closePanels();
      syncPills();
      search();
    }

    function clearAll() {
      ownLocation = false;
      applied.zip = "";
      applied.miles = "";
      applied.skills = [];
      applied.edu = "";
      applied.minYears = "";
      if (zipInput) zipInput.value = "";
      if (milesInput) milesInput.value = "25";
      if (zipError) zipError.hidden = true;
      syncSkillChecks();
      syncChoice(eduList, "talent-edu", "");
      syncChoice(yearsList, "talent-years", "");
      closePanels();
      syncPills();
      updateLinks();
      search();
    }

    rootEl.addEventListener("click", function (event) {
      var openBtn = event.target.closest("[data-panel-open]");
      if (openBtn && rootEl.contains(openBtn)) {
        openPanel(openBtn.getAttribute("data-panel-open"));
        return;
      }
      var closeBtn = event.target.closest("[data-panel-close]");
      if (closeBtn) {
        closePanels();
        return;
      }
      var applyBtn = event.target.closest("[data-apply]");
      if (applyBtn) {
        var which = applyBtn.getAttribute("data-apply");
        if (which === "location") applyLocation();
        if (which === "skills") applySkills();
        if (which === "education") applyEducation();
        if (which === "years") applyYears();
        return;
      }
      var clearBtn = event.target.closest("[data-clear]");
      if (clearBtn) {
        var target = clearBtn.getAttribute("data-clear");
        if (target === "location") clearLocation();
        if (target === "skills") clearSkills();
        if (target === "education") clearEducation();
        if (target === "years") clearYears();
        if (target === "all") clearAll();
      }
    });

    document.addEventListener("click", function (event) {
      if (openName) {
        var insidePanel = event.target.closest && event.target.closest(".talent-panel, [data-panel-open]");
        if (!(rootEl.contains(event.target) && insidePanel)) closePanels();
      }
      if (suggestList && !suggestList.hidden) {
        var insideTitle = event.target.closest && event.target.closest(".talent-title-wrap");
        if (!insideTitle) hideSuggest();
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        closePanels();
        hideSuggest();
      }
    });

    window.addEventListener("resize", function () {
      if (!openName) return;
      var panel = document.getElementById("talent-panel-" + openName);
      if (panel && !panel.hidden) placePanel(panel);
    });

    var SUGGEST_WAIT = 200;
    var suggestTimer = 0;
    var suggestAbort = null;
    var suggestActive = -1;

    function cancelSuggest() {
      window.clearTimeout(suggestTimer);
      suggestTimer = 0;
      if (suggestAbort) {
        suggestAbort.abort();
        suggestAbort = null;
      }
    }

    function syncClearTitle() {
      if (!clearTitleBtn) return;
      clearTitleBtn.hidden = !titleValue();
    }

    function hideSuggest() {
      suggestActive = -1;
      if (!suggestList) return;
      suggestList.hidden = true;
      suggestList.textContent = "";
      if (titleInput) titleInput.setAttribute("aria-expanded", "false");
    }

    function markMatches(title, query) {
      var frag = document.createDocumentFragment();
      var words = String(query || "").toLowerCase().split(/\s+/).filter(function (word) {
        return word.length >= 2;
      });
      var lower = title.toLowerCase();
      var ranges = [];
      words.forEach(function (word) {
        var from = 0;
        while (from < lower.length) {
          var at = lower.indexOf(word, from);
          if (at < 0) break;
          if (at === 0 || !/[a-z0-9]/i.test(title.charAt(at - 1))) ranges.push([at, at + word.length]);
          from = at + word.length;
        }
      });
      ranges.sort(function (a, b) { return a[0] - b[0]; });
      var merged = [];
      ranges.forEach(function (range) {
        if (!merged.length || range[0] > merged[merged.length - 1][1]) merged.push(range.slice());
        else merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], range[1]);
      });
      var cursor = 0;
      merged.forEach(function (range) {
        if (range[0] > cursor) frag.appendChild(document.createTextNode(title.slice(cursor, range[0])));
        var strong = document.createElement("strong");
        strong.textContent = title.slice(range[0], range[1]);
        frag.appendChild(strong);
        cursor = range[1];
      });
      if (cursor < title.length) frag.appendChild(document.createTextNode(title.slice(cursor)));
      if (!merged.length) frag.appendChild(document.createTextNode(title));
      return frag;
    }

    function showSuggest(titles, query) {
      if (!suggestList) return;
      suggestList.textContent = "";
      suggestActive = -1;
      if (!titles.length) {
        hideSuggest();
        return;
      }
      titles.forEach(function (title) {
        var item = document.createElement("li");
        item.setAttribute("role", "presentation");
        var button = document.createElement("button");
        button.type = "button";
        button.setAttribute("role", "option");
        button.setAttribute("data-suggest", title);
        button.appendChild(markMatches(title, query));
        item.appendChild(button);
        suggestList.appendChild(item);
      });
      suggestList.hidden = false;
      if (titleInput) titleInput.setAttribute("aria-expanded", "true");
    }

    function moveSuggest(step) {
      if (!suggestList || suggestList.hidden) return;
      var buttons = suggestList.querySelectorAll("[data-suggest]");
      if (!buttons.length) return;
      suggestActive = (suggestActive + step + buttons.length) % buttons.length;
      buttons.forEach(function (button, index) {
        button.classList.toggle("is-active", index === suggestActive);
      });
      if (buttons[suggestActive].scrollIntoView) buttons[suggestActive].scrollIntoView({ block: "nearest" });
    }

    function pickTitle(value) {
      cancelSuggest();
      if (titleInput) titleInput.value = value;
      if (heroTitle) heroTitle.value = value;
      updateRole();
      updateLinks();
      syncClearTitle();
      hideSuggest();
      applied.skills = [];
      syncPills();
      loadSkills();
      search();
    }

    function loadSuggest() {
      var query = titleValue();
      syncClearTitle();
      if (query.length < 2) {
        hideSuggest();
        return;
      }
      if (suggestAbort) suggestAbort.abort();
      suggestAbort = typeof AbortController !== "undefined" ? new AbortController() : null;
      var params = new URLSearchParams();
      params.set("q", query);
      var options = { headers: { Accept: "application/json" } };
      if (suggestAbort) options.signal = suggestAbort.signal;
      fetch(TITLES_URL + "?" + params.toString(), options)
        .then(function (res) {
          if (!res.ok) throw new Error("titles failed");
          return res.json();
        })
        .then(function (data) {
          if (titleValue() !== query) return;
          showSuggest(suggestTitles(data), query);
        })
        .catch(function (err) {
          if (err && err.name === "AbortError") return;
          if (titleValue() !== query) return;
          showSuggest(catalogTitles(query), query);
        });
    }

    function scheduleSuggest() {
      cancelSuggest();
      syncClearTitle();
      if (titleValue().length < 2) {
        hideSuggest();
        return;
      }
      suggestTimer = window.setTimeout(loadSuggest, SUGGEST_WAIT);
    }

    function onTitleInput(event) {
      syncTitle(event.target);
      syncClearTitle();
      scheduleSuggest();
    }
    if (titleInput) {
      titleInput.addEventListener("input", onTitleInput);
      titleInput.addEventListener("keydown", function (event) {
        if (event.key === "ArrowDown") {
          event.preventDefault();
          moveSuggest(1);
        } else if (event.key === "ArrowUp") {
          event.preventDefault();
          moveSuggest(-1);
        } else if (event.key === "Escape") {
          hideSuggest();
        } else if (event.key === "Enter") {
          var chosen = suggestList && suggestList.querySelectorAll("[data-suggest]")[suggestActive];
          if (chosen) {
            event.preventDefault();
            pickTitle(chosen.getAttribute("data-suggest"));
          } else {
            event.preventDefault();
            cancelSuggest();
            hideSuggest();
            loadSkills();
            search();
          }
        }
      });
      titleInput.addEventListener("focus", function () {
        if (titleValue().length >= 2) scheduleSuggest();
      });
    }
    if (heroTitle) heroTitle.addEventListener("input", onTitleInput);
    if (suggestList) {
      suggestList.addEventListener("click", function (event) {
        var button = event.target.closest("[data-suggest]");
        if (!button) return;
        pickTitle(button.getAttribute("data-suggest"));
      });
    }
    if (clearTitleBtn) {
      clearTitleBtn.addEventListener("click", function () {
        cancelSuggest();
        if (titleInput) titleInput.value = "";
        if (heroTitle) heroTitle.value = "";
        updateRole();
        updateLinks();
        syncClearTitle();
        hideSuggest();
        if (titleInput) titleInput.focus();
      });
    }
    if (previewBtn) {
      previewBtn.addEventListener("click", function () {
        hideSuggest();
        loadSkills();
        search();
      });
    }

    document.querySelectorAll("[data-title]").forEach(function (button) {
      button.addEventListener("click", function () {
        var value = button.getAttribute("data-title") || "";
        if (titleInput) titleInput.value = value;
        if (heroTitle) heroTitle.value = value;
        updateRole();
        updateLinks();
        syncClearTitle();
        cancelSuggest();
        hideSuggest();
        schedule();
      });
    });
    syncClearTitle();

    /* Built pages offer 40 and 100 miles, which the search runs as 25. Keep only real choices. */
    if (milesInput) {
      Array.prototype.slice.call(milesInput.options).forEach(function (option) {
        if (API_MILES.indexOf(option.value) === -1) option.parentNode.removeChild(option);
      });
      milesInput.value = applied.miles;
    }
    fillChoices(eduList, "talent-edu", DEFAULT_EDU, "");
    fillChoices(yearsList, "talent-years", DEFAULT_YEARS, "");
    updateRole();
    updateLinks();
    loadSkills();
    search();
  }

  return {
    mount: mount,
    RECRUITER_PHONE: RECRUITER_PHONE,
    recruiterTelHref: recruiterTelHref,
    filtersFrom: filtersFrom,
    resultItems: resultItems,
    resultTotal: resultTotal,
    resultCity: resultCity,
    countLine: countLine,
    placePhrase: placePhrase,
    locationSteps: locationSteps,
    widenNote: widenNote,
    emptyNote: emptyNote,
    refId: refId,
    titlesHeld: titlesHeld,
    whereText: whereText,
    yearsText: yearsText,
    suggestTitles: suggestTitles,
    catalogTitles: catalogTitles,
    cardRank: cardRank,
    cardStars: cardStars
  };
});
