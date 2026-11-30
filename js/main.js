/* Staff Financial Group — Main JS (loaded on every page) */

// Mega menu tabs (called from onclick in the nav markup)
window.switchMegaTab = function (tab, btn) {
  var menu = btn.closest('.mega-menu') || document;
  menu.querySelectorAll('.mega-tab-btn').forEach(function (b) { b.classList.remove('active'); });
  menu.querySelectorAll('.mega-panel').forEach(function (p) { p.classList.remove('active'); });
  btn.classList.add('active');
  var panel = document.getElementById('mega-' + tab);
  if (panel) panel.classList.add('active');
};

// FLOW_LINES_v1 (Gus 11-29, sharing a picture of thin wavy lines on deep navy: "lets add some character to our
// websites - dont copy this - but ad someting similar", then "stafffinancial.com"; then "can we hav the lines going
// up ant to the right in line with our arrow" / "or play off our arrow in our logo"): thin lines that play off the
// arrow in our logo (img/sfg-mark.png). They sweep in low from the left and curl upward like the arrow's gray fold,
// bunch together, then launch up and to the right at the arrow's angle (about 55 degrees). Dark blue at the start
// into light teal toward the top right, like the arrow; the three lines on the fold's side are the logo's gray.
// They sway slowly and a small light runs up two of them. Any band with a data-flow-lines attribute gets them
// (the home page's top band for now). Calm for visitors who ask for less motion (styles.css).
(function () {
  var hosts = document.querySelectorAll('[data-flow-lines]');
  if (!hosts.length) return;
  function f(v) { return v.toFixed(1); }
  var DARK = '#1a76a7', LIGHT = '#6fc5d4', GRAY = '#83828a', GLOW = '#eafcff';
  hosts.forEach(function (host, k) {
    var id = 'fl' + k, n = 26, lines = '';
    for (var i = 0; i < n; i++) {
      var t = i / (n - 1);
      // low from the left, curl up through the middle, then a straight launch toward the top right
      var d = 'M-60 ' + f(470 + t * 200) + 'C' + f(300 + t * 60) + ' ' + f(520 + t * 120) + ' ' + f(560 + t * 40) + ' ' + f(470 + t * 60) +
              ' ' + f(650 + t * 50) + ' ' + f(330 + t * 30) + 'C' + f(740 + t * 60) + ' 190 ' + f(900 + t * 140) + ' -40 ' +
              f(1010 + t * 180) + ' -170';
      var delay = 'animation-delay:-' + (i * 0.42).toFixed(2) + 's;';
      var stroke = i < 3 ? GRAY : 'url(#' + id + '-ln)';
      lines += '<path class="fl-l' + (i < 3 ? ' fl-fold' : '') + '" style="' + delay + 'stroke:' + stroke + '" d="' + d + '"/>';
      if (i === 9 || i === 19) lines += '<path class="fl-l fl-gl" style="' + delay + 'stroke:url(#' + id + '-gl)" d="' + d + '"/>';
    }
    host.insertAdjacentHTML('afterbegin',
      '<svg class="fl" viewBox="0 0 1440 600" preserveAspectRatio="none" aria-hidden="true" focusable="false"><defs>' +
      // colour runs along the arrow's direction: dark blue low left, light teal high right
      '<linearGradient id="' + id + '-ln" gradientUnits="userSpaceOnUse" x1="200" y1="640" x2="1100" y2="-100">' +
      '<stop offset="0" stop-color="' + DARK + '"/><stop offset="1" stop-color="' + LIGHT + '"/></linearGradient>' +
      // the light: a short bright band that slides along the same direction
      '<linearGradient id="' + id + '-gl" gradientUnits="userSpaceOnUse" x1="-660" y1="1080" x2="-420" y2="760">' +
      '<stop offset="0" stop-color="' + GLOW + '" stop-opacity="0"/><stop offset=".8" stop-color="' + GLOW + '" stop-opacity=".95"/>' +
      '<stop offset="1" stop-color="' + GLOW + '" stop-opacity="0"/>' +
      '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="1056 -1408" dur="6s" repeatCount="indefinite"/>' +
      '</linearGradient></defs>' + lines + '</svg>');
  });
})();

(function () {
  // Scroll-aware navbar
  var navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', function () {
      navbar.classList.toggle('scrolled', window.scrollY > 10);
    }, { passive: true });
  }

  // Mobile nav toggle
  var toggle = document.querySelector('.nav-toggle');
  var menu = document.querySelector('.nav-menu');
  if (toggle && menu && navbar) {
    toggle.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      toggle.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', open);
    });
    document.addEventListener('click', function (e) {
      if (!navbar.contains(e.target)) {
        menu.classList.remove('open');
        toggle.classList.remove('open');
        toggle.setAttribute('aria-expanded', false);
      }
    });
  }

  // Highlight the current page in the nav
  var currentPath = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links > li > a').forEach(function (link) {
    var href = (link.getAttribute('href') || '').split('#')[0];
    if (href === currentPath || href === currentPath + '.html') link.classList.add('active');
  });

  // Form submit — posts to hundredx public inquiry API
  var HUNDREDX_API = 'https://100xrecruiting.com';
  document.querySelectorAll('form[data-form]').forEach(function (form) {
    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (window.HumanCheck && HumanCheck.blocked(form)) return;
      var btn = form.querySelector('button[type="submit"]');
      var successEl = form.querySelector('.alert-success');
      var orig = btn ? btn.textContent : '';
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }

      var d = Object.fromEntries(new FormData(form));
      var name = ((d.first_name || '') + ' ' + (d.last_name || '')).trim();
      var notes = [
        d.role_title   ? 'Role: '             + d.role_title   : '',
        d.hire_type    ? 'Type: '             + d.hire_type    : '',
        d.location     ? 'Location: '         + d.location     : '',
        d.timeline     ? 'Timeline: '         + d.timeline     : '',
        d.compensation ? 'Compensation: '     + d.compensation : '',
        d.your_title   ? 'Submitter title: '  + d.your_title   : '',
        d.phone        ? 'Phone: '            + d.phone        : '',
        d.message      ? 'Message: '          + d.message      : '',
        d.notes          ? 'Notes: '            + d.notes        : '',
        d.candidate_refs ? 'Candidates selected: ' + d.candidate_refs : '',
      ].filter(Boolean).join('\n');

      try {
        var res = await fetch(HUNDREDX_API + '/api/public/inquiry', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            employer_name:    name || d.name || '',
            employer_email:   d.email || '',
            employer_company: d.company || '',
            inquiry_type:     form.dataset.form,
            notes:            notes,
            hp_website:       d.hp_website || '',
            cf_turnstile_response: window.HumanCheck ? HumanCheck.token(form) : '',
          }),
        });
        var json = await res.json().catch(function () { return {}; });
        if (window.HumanCheck && HumanCheck.refused(form, json)) {
          if (btn) { btn.disabled = false; btn.textContent = orig; }
          return;
        }
        if (json.ok) {
          form.reset();
          if (successEl) successEl.style.display = 'block';
          if (btn) { btn.textContent = 'Sent ✓'; }
        } else {
          throw new Error(json.error || 'server error');
        }
      } catch (err) {
        if (btn) { btn.disabled = false; btn.textContent = orig; }
        alert('Something went wrong — please call 404-250-0790.');
      }
    });
  });
})();
