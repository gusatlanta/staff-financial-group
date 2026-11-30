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
// websites - dont copy this - but ad someting similar", then "stafffinancial.com"): thin lines that sweep across a
// dark band, dip into a valley where they bunch up, and climb to the top right where they fan out. They sway slowly
// and a small light runs along two of them. Our own shape, not the picture's. Any band with a data-flow-lines
// attribute gets them (the home page's top band for now). Calm for visitors who ask for less motion (styles.css).
(function () {
  var hosts = document.querySelectorAll('[data-flow-lines]');
  if (!hosts.length) return;
  function f(v) { return v.toFixed(1); }
  hosts.forEach(function (host, k) {
    var id = 'fl' + k;
    var c1 = host.getAttribute('data-fl-c1') || '#6fc5d4';
    var c2 = host.getAttribute('data-fl-c2') || '#2a9cc0';
    var glow = host.getAttribute('data-fl-glow') || '#eafcff';
    // data-flow-lines="gap": the lines pour down the gap between words on the left and a photo on the right,
    // bunch up there, and fan out along the bottom. Plain data-flow-lines: they dip into a low valley mid-band
    // and climb to the top right.
    var gap = host.getAttribute('data-flow-lines') === 'gap';
    var n = 26, lines = '';
    for (var i = 0; i < n; i++) {
      var t = i / (n - 1), d;
      if (gap) {
        d = 'M' + f(180 + t * 520) + ' -60C' + f(260 + t * 480) + ' 140 ' + f(640 + t * 90) + ' 200 ' + f(690 + t * 80) + ' 330' +
            'C' + f(740 + t * 70) + ' 460 ' + f(800 + t * 300) + ' 600 ' + f(900 + t * 640) + ' 680';
      } else {
        d = 'M-60 ' + f(-40 + t * 380) + 'C260 ' + f(40 + t * 380) + ' 420 ' + f(470 + t * 110) + ' 700 ' + f(480 + t * 100) +
            'C980 ' + f(490 + t * 90) + ' 1200 ' + f(140 + t * 300) + ' 1500 ' + f(-60 + t * 420);
      }
      var delay = 'animation-delay:-' + (i * 0.42).toFixed(2) + 's;';
      lines += '<path class="fl-l" style="' + delay + 'stroke:url(#' + id + '-ln)" d="' + d + '"/>';
      if (i === 9 || i === 19) lines += '<path class="fl-l fl-gl" style="' + delay + 'stroke:url(#' + id + '-gl)" d="' + d + '"/>';
    }
    host.insertAdjacentHTML('afterbegin',
      '<svg class="fl" viewBox="0 0 1440 600" preserveAspectRatio="none" aria-hidden="true" focusable="false"><defs>' +
      '<linearGradient id="' + id + '-ln" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1440" y2="600">' +
      '<stop offset="0" stop-color="' + c1 + '"/><stop offset="1" stop-color="' + c2 + '"/></linearGradient>' +
      '<linearGradient id="' + id + '-gl" gradientUnits="userSpaceOnUse" x1="-400" y1="0" x2="0" y2="0">' +
      '<stop offset="0" stop-color="' + glow + '" stop-opacity="0"/><stop offset=".8" stop-color="' + glow + '" stop-opacity=".95"/>' +
      '<stop offset="1" stop-color="' + glow + '" stop-opacity="0"/>' +
      '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="2000 0" dur="7s" repeatCount="indefinite"/>' +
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
