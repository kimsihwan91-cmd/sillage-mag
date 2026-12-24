/* SILLAGE — pill filter (static, offline) */
(function () {
  'use strict';
  var pills = Array.prototype.slice.call(document.querySelectorAll('.pill[data-filter]'));
  var items = Array.prototype.slice.call(document.querySelectorAll('.filter-item'));
  var countEl = document.querySelector('[data-filter-count]');
  if (!pills.length) return;

  function matches(item, key) {
    if (key === 'all') return true;
    var tags = (item.getAttribute('data-tags') || '').split(/\s+/);
    return tags.indexOf(key) !== -1;
  }

  function apply(key, opts) {
    var visible = 0;
    items.forEach(function (el) {
      var ok = matches(el, key);
      if (ok) { el.removeAttribute('hidden'); visible++; }
      else { el.setAttribute('hidden', ''); }
    });
    // sections that only contain filter items: hide when empty
    Array.prototype.forEach.call(document.querySelectorAll('[data-filter-section]'), function (sec) {
      var own = sec.querySelectorAll('.filter-item');
      if (!own.length) return;
      var shown = sec.querySelectorAll('.filter-item:not([hidden])');
      if (shown.length) sec.removeAttribute('hidden');
      else sec.setAttribute('hidden', '');
    });
    // accordion groups holding filtered items: open matched groups, close others
    Array.prototype.forEach.call(document.querySelectorAll('details.filter-group'), function (d) {
      var own = d.querySelectorAll('.filter-item');
      if (!own.length) return;
      var shown = d.querySelectorAll('.filter-item:not([hidden])');
      var countEl = d.querySelector('[data-group-count]');
      if (countEl) countEl.textContent = String(shown.length);
      if (opts && opts.userAction) {
        if (key === 'all') d.open = true;
        else if (shown.length) d.open = true;
        else d.open = false;
      }
    });
    if (countEl) {
      countEl.textContent = key === 'all'
        ? '전체 ' + visible + '개'
        : visible + '개 항목';
    }
    pills.forEach(function (p) {
      var on = p.getAttribute('data-filter') === key;
      p.classList.toggle('is-active', on);
      p.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  pills.forEach(function (p) {
    p.addEventListener('click', function () {
      apply(p.getAttribute('data-filter'), { userAction: true });
    });
  });

  // initial state
  apply('all', { userAction: false });
})();
