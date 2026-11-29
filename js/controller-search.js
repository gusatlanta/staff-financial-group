/* Live candidate preview for the Atlanta controller page.
   Skills:  GET https://100xrecruiting.com/api/public/search-filters?title=
   Results: GET https://100xrecruiting.com/api/public/candidate-search?title=&zip=&miles=&min_years=&skills=&edu=
   Titles:  GET https://100xrecruiting.com/api/public/search-titles?q=
   Cards use only ref, title, city, state, years, and skills.
   total is shown only when that key is a real count. */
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
  var SHARE_URL = "https://100xrecruiting.com/share/";
  var MAX_SELECT = 5;
  var MAX_CARDS = 9;
  var REF_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$/;
  var ZIP_PATTERN = /^\d{5}(?:-\d{4})?$/;
  var DEFAULT_EDU = ["Associate", "Bachelors", "Masters", "Doctorate"];
  var DEFAULT_YEARS = ["1", "3", "5", "7", "10", "15"];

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

  function filtersFrom(data) {
    var bag = data && typeof data === "object" && !Array.isArray(data) ? data : {};
    var nested = bag.filters && typeof bag.filters === "object" ? bag.filters : {};
    var skills = stringList(Array.isArray(data) ? data : (bag.skills || nested.skills));
    var education = stringList(bag.education || bag.edu || nested.education || nested.edu);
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
    }).slice(0, 24);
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
    return cleanText(data.city, 80);
  }

  function countLine(shown, total) {
    if (typeof total === "number") return "Top " + shown + " of " + total + " candidates";
    return "Top " + shown + " candidates";
  }

  function placePhrase(city) {
    return city ? "near " + city : "in Atlanta";
  }

  function refId(item) {
    var ref = item && item.ref;
    if (typeof ref === "number" && isFinite(ref)) ref = String(Math.trunc(ref));
    if (typeof ref !== "string") return "";
    ref = ref.trim();
    return REF_PATTERN.test(ref) ? ref : "";
  }

  function cleanTitle(value) {
    var text = cleanText(typeof value === "string" ? value : "", 120);
    if (!text || text.charAt(0) === "{" || text.indexOf("'name'") !== -1) return "";
    return text;
  }

  function titleSuggestions(data) {
    var list = [];
    if (Array.isArray(data)) list = data;
    else if (data && typeof data === "object") {
      if (Array.isArray(data.titles)) list = data.titles;
      else if (Array.isArray(data.results)) list = data.results;
      else if (Array.isArray(data.suggestions)) list = data.suggestions;
    }
    return stringList(list).slice(0, 8);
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
    if (typeof years !== "number" || !isFinite(years) || years <= 0) return "";
    var n = Math.round(years);
    return n === 1 ? "1 year of experience" : n + " years of experience";
  }

  function shareHref(ref) {
    return REF_PATTERN.test(ref) ? SHARE_URL + encodeURIComponent(ref) + "#request-resume" : "";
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
    var phoneEl = document.getElementById("talent-phone");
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

    if (phoneEl) {
      phoneEl.textContent = RECRUITER_PHONE;
      phoneEl.setAttribute("href", recruiterTelHref(RECRUITER_PHONE));
    }

    var applied = { zip: "", miles: "", skills: [], edu: "", minYears: "" };
    var selected = [];
    var skillChoices = [];
    var searchTimer = 0;
    var searchAbort = null;
    var skillsAbort = null;
    var openName = "";

    function titleValue() {
      return titleInput ? titleInput.value.trim() : "";
    }

    function updateRole() {
      if (roleEl) roleEl.textContent = titleValue() || "Controller";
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
      updateRole();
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
        var label = document.createElement("label");
        var input = document.createElement("input");
        input.type = "radio";
        input.name = groupName;
        input.value = option;
        input.checked = option === current;
        label.appendChild(input);
        label.appendChild(document.createTextNode(groupName === "talent-years" ? option + "+ years" : option));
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
    }

    function showEmpty() {
      selected = [];
      if (countEl) countEl.hidden = true;
      if (bannerEl) bannerEl.hidden = true;
      if (gridEl) {
        gridEl.hidden = true;
        gridEl.textContent = "";
      }
      if (limitEl) limitEl.hidden = true;
      if (placeEl) placeEl.textContent = placePhrase("");
      if (emptyEl) emptyEl.hidden = false;
      updateLinks();
    }

    function showResults(data) {
      var items = resultItems(data).filter(function (item) {
        return cleanTitle(item.title);
      }).slice(0, MAX_CARDS);
      if (!items.length) {
        showEmpty();
        return;
      }
      var keep = {};
      items.forEach(function (item) {
        var ref = refId(item);
        if (ref) keep[ref] = true;
      });
      selected = selected.filter(function (ref) { return keep[ref]; }).slice(0, MAX_SELECT);
      if (placeEl) placeEl.textContent = placePhrase(resultCity(data));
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
        items.forEach(function (item) {
          if (!cleanTitle(item.title)) return;
          var card = renderCard(item);
          if (card && card.classList && card.classList.contains("talent-card")) gridEl.appendChild(card);
        });
      }
      updateLinks();
    }

    function renderCard(item) {
      var card = document.createElement("article");
      card.className = "talent-card";
      var ref = refId(item);
      var title = cleanTitle(item.title);
      if (!title) return document.createElement("span");
      var where = whereText(item);
      var years = yearsText(item);
      var skills = stringList(item.skills).slice(0, 6);

      var top = document.createElement("div");
      top.className = "talent-card-top";
      var heading = document.createElement("h3");
      heading.textContent = title;
      top.appendChild(heading);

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
      if (years) {
        var yearsEl = document.createElement("p");
        yearsEl.className = "talent-years";
        yearsEl.textContent = years;
        card.appendChild(yearsEl);
      }

      var rule = document.createElement("hr");
      rule.className = "talent-rule";
      card.appendChild(rule);

      if (skills.length) {
        var chips = document.createElement("div");
        chips.className = "talent-chips";
        skills.forEach(function (skill) {
          var chip = document.createElement("span");
          chip.className = "talent-chip";
          chip.textContent = skill;
          chips.appendChild(chip);
        });
        card.appendChild(chips);
      }
      if (ref) {
        var link = document.createElement("a");
        link.className = "talent-request";
        link.href = shareHref(ref);
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "Request this candidate";
        card.appendChild(link);
      }
      return card;
    }

    function search() {
      if (searchAbort) searchAbort.abort();
      searchAbort = typeof AbortController !== "undefined" ? new AbortController() : null;
      showLoading();
      updateRole();
      var params = new URLSearchParams();
      params.set("title", titleValue());
      params.set("zip", applied.zip);
      params.set("miles", applied.zip ? (applied.miles || "25") : "");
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
        .then(showResults)
        .catch(function (err) {
          if (err && err.name === "AbortError") return;
          showEmpty();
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
          if (!skillChoices.length && skillsMsg) {
            skillsMsg.textContent = "";
            skillsMsg.hidden = true;
          }
          renderSkillChoices();
          fillChoices(eduList, "talent-edu", filters.education, applied.edu);
          fillChoices(yearsList, "talent-years", filters.years, applied.minYears);
          syncPills();
        })
        .catch(function (err) {
          if (err && err.name === "AbortError") return;
          if (skillsList && skillsList.querySelector("input")) {
            if (skillsMsg) skillsMsg.hidden = true;
            return;
          }
          skillChoices = [];
          if (skillsMsg) {
            skillsMsg.textContent = "";
            skillsMsg.hidden = true;
          }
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
      if (!openName) return;
      if (rootEl.contains(event.target)) {
        var inside = event.target.closest(".talent-panel, [data-panel-open]");
        if (inside) return;
      }
      closePanels();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closePanels();
    });

    window.addEventListener("resize", function () {
      if (!openName) return;
      var panel = document.getElementById("talent-panel-" + openName);
      if (panel && !panel.hidden) placePanel(panel);
    });

    function onTitleInput(event) {
      syncTitle(event.target);
      schedule();
    }
    if (titleInput) titleInput.addEventListener("input", onTitleInput);
    if (heroTitle) heroTitle.addEventListener("input", onTitleInput);

    document.querySelectorAll("[data-title]").forEach(function (button) {
      button.addEventListener("click", function () {
        var value = button.getAttribute("data-title") || "";
        if (titleInput) titleInput.value = value;
        if (heroTitle) heroTitle.value = value;
        updateRole();
        updateLinks();
        schedule();
      });
    });

    function bindCard(card) {
      var box = card.querySelector(".talent-check");
      if (!box || box.getAttribute("data-bound") === "1") return;
      box.setAttribute("data-bound", "1");
      var ref = card.getAttribute("data-ref") || "";
      if (!ref) return;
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
          if (selected.indexOf(ref) === -1) selected.push(ref);
        } else {
          selected = selected.filter(function (id) { return id !== ref; });
          if (limitEl) limitEl.hidden = true;
        }
        card.classList.toggle("is-selected", box.checked);
        updateLinks();
      });
    }

    var prerendered = rootEl.getAttribute("data-prerendered") === "1";
    if (prerendered) {
      applied.zip = rootEl.getAttribute("data-zip") || "";
      applied.miles = rootEl.getAttribute("data-miles") || "";
      if (zipInput && applied.zip) zipInput.value = applied.zip;
      if (milesInput && applied.miles) milesInput.value = applied.miles;
      if (gridEl) gridEl.querySelectorAll(".talent-card").forEach(bindCard);
      syncPills();
    }
    if (eduList && !eduList.querySelector("input")) fillChoices(eduList, "talent-edu", DEFAULT_EDU, applied.edu);
    if (yearsList && !yearsList.querySelector("input")) fillChoices(yearsList, "talent-years", DEFAULT_YEARS, applied.minYears);

    var heroForm = document.querySelector("form.ctrl-search");
    if (heroForm) {
      heroForm.addEventListener("submit", function (event) {
        event.preventDefault();
        var zipField = document.getElementById("ctrl-zip");
        var zip = zipField ? zipField.value.trim() : "";
        if (zip && !ZIP_PATTERN.test(zip)) {
          if (zipError) zipError.hidden = false;
          return;
        }
        if (zipError) zipError.hidden = true;
        applied.zip = zip;
        applied.miles = zip ? ((milesInput && milesInput.value) || applied.miles || "25") : "";
        if (zipInput) zipInput.value = zip;
        syncPills();
        updateLinks();
        search();
        rootEl.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    function bindSuggest(input) {
      if (!input) return;
      var wrap = input.closest(".title-suggest") || input.parentElement;
      if (!wrap) return;
      var list = wrap.querySelector(".title-suggest-list");
      if (!list) return;
      var timer = 0;
      input.addEventListener("input", function () {
        window.clearTimeout(timer);
        var q = input.value.trim();
        if (q.length < 2) {
          list.hidden = true;
          list.textContent = "";
          return;
        }
        timer = window.setTimeout(function () {
          fetch(TITLES_URL + "?q=" + encodeURIComponent(q), { headers: { Accept: "application/json" } })
            .then(function (res) {
              if (!res.ok) throw new Error("titles");
              return res.json();
            })
            .then(function (data) {
              var titles = titleSuggestions(data);
              list.textContent = "";
              if (!titles.length) {
                list.hidden = true;
                return;
              }
              titles.forEach(function (title) {
                var item = document.createElement("li");
                var btn = document.createElement("button");
                btn.type = "button";
                btn.textContent = title;
                btn.addEventListener("click", function () {
                  if (titleInput) titleInput.value = title;
                  if (heroTitle) heroTitle.value = title;
                  list.hidden = true;
                  updateRole();
                  updateLinks();
                  schedule();
                });
                item.appendChild(btn);
                list.appendChild(item);
              });
              list.hidden = false;
            })
            .catch(function () { list.hidden = true; });
        }, 250);
      });
    }
    bindSuggest(titleInput);
    bindSuggest(heroTitle);

    updateRole();
    updateLinks();
    if (!(skillsList && skillsList.querySelector("input"))) loadSkills();
    else loadSkills();
    if (!prerendered) search();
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
    refId: refId,
    cleanTitle: cleanTitle,
    whereText: whereText,
    yearsText: yearsText,
    shareHref: shareHref
  };
});
