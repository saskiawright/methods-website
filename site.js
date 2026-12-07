/* AI Qualitatively: marks the current page, or its section, in the menu row. Shared by every page. */
(function () {
  var here = (location.pathname.split('/').pop() || 'index').replace(/\.html$/, '');
  var flow = ['transcription', 'cleaning', 'deidentify', 'coding', 'rag', 'data-security'];
  var sect = flow.indexOf(here) > -1 ? 'index.html#workflows' : here === 'bible' ? 'blog.html' : here.indexOf('resources-') === 0 ? 'resources.html' : '';
  document.querySelectorAll('.nav a').forEach(function (a) {
    var href = a.getAttribute('href');
    if (href.replace(/\.html$/, '') === here || href === sect) a.classList.add('cur');
  });
})();
