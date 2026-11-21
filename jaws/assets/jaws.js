// JAWS tutorial helpers: copy buttons and C#/Python language tabs.
// Without JavaScript, both languages show in full; nothing is hidden.
(function () {
  'use strict';

  // Copy button for each code block.
  document.querySelectorAll('pre > code').forEach(function (code) {
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy';
    button.textContent = 'Copy';
    button.setAttribute('aria-label', 'Copy code to clipboard');
    button.addEventListener('click', function () {
      if (!navigator.clipboard) { return; }
      navigator.clipboard.writeText(code.innerText).then(function () {
        button.textContent = 'Copied';
        setTimeout(function () { button.textContent = 'Copy'; }, 1500);
      });
    });
    code.parentElement.appendChild(button);
  });

  // Language tabs. The choice applies to every tab group and is remembered across pages.
  var KEY = 'jaws-code-language';
  var groups = Array.prototype.slice.call(document.querySelectorAll('.code-tabs'));
  if (!groups.length) { return; }

  function saved() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function remember(lang) {
    try { localStorage.setItem(KEY, lang); } catch (e) { /* storage unavailable */ }
  }
  function select(group, lang, focus) {
    var tabs = group.querySelectorAll('[role="tab"]');
    var found = false;
    tabs.forEach(function (tab) { if (tab.dataset.lang === lang) { found = true; } });
    if (!found) { return; }
    tabs.forEach(function (tab) {
      var on = tab.dataset.lang === lang;
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
      tab.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(tab.getAttribute('aria-controls'));
      if (panel) { panel.hidden = !on; }
      if (on && focus) { tab.focus(); }
    });
  }
  function selectAll(lang, source, focus) {
    groups.forEach(function (group) { select(group, lang, focus && group === source); });
    remember(lang);
  }

  groups.forEach(function (group) {
    var tabs = Array.prototype.slice.call(group.querySelectorAll('[role="tab"]'));
    tabs.forEach(function (tab, index) {
      tab.addEventListener('click', function () { selectAll(tab.dataset.lang, group, false); });
      tab.addEventListener('keydown', function (event) {
        var next = null;
        if (event.key === 'ArrowRight') { next = tabs[(index + 1) % tabs.length]; }
        else if (event.key === 'ArrowLeft') { next = tabs[(index - 1 + tabs.length) % tabs.length]; }
        else if (event.key === 'Home') { next = tabs[0]; }
        else if (event.key === 'End') { next = tabs[tabs.length - 1]; }
        if (next) { event.preventDefault(); selectAll(next.dataset.lang, group, true); }
      });
    });
  });

  var initial = saved() || 'csharp';
  groups.forEach(function (group) { select(group, initial, false); });
})();
