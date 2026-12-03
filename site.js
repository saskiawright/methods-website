/* AI Qualitatively: menu drawer, shared by every page */
(function () {
  var b = document.body;
  var openBtn = document.getElementById('open');
  var closeBtn = document.getElementById('close');
  var scrim = document.getElementById('scrim');
  if (!openBtn) return;
  function open() { b.classList.add('open'); }
  function close() { b.classList.remove('open'); }
  openBtn.addEventListener('click', open);
  closeBtn.addEventListener('click', close);
  scrim.addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  openBtn.setAttribute('aria-label', 'Menu');
  /* wide screens: the same links as the drawer, always visible in the toolbar */
  var bar = document.querySelector('.topbar');
  var topnav = document.createElement('nav');
  topnav.className = 'topnav';
  document.querySelectorAll('#drawer a').forEach(function (a) {
    if (a.getAttribute('href') === 'index.html') return;
    topnav.appendChild(a.cloneNode(true));
  });
  bar.appendChild(topnav);
  var here = (location.pathname.split('/').pop() || 'index').replace(/\.html$/, '');
  document.querySelectorAll('#drawer a, .topnav a').forEach(function (a) {
    a.addEventListener('click', close);
    var href = a.getAttribute('href');
    if (href.replace(/\.html$/, '') === here) a.classList.add('cur');
  });
})();
