// Script of the Drupal review pages: pasted inline in the <head>, right after the <style> that holds review-theme.css.
// How to use it: targets/drupal/README.md, "Review pages".
{
  const root = document.documentElement;

  // Light or dark: the reader's choice (data-review-mode, remembered) wins over the viewer's theme (data-theme), then the system's.
  const system = matchMedia('(prefers-color-scheme: dark)');
  const isDark = () => (root.dataset.reviewMode || root.dataset.theme || (system.matches ? 'dark' : 'light')) === 'dark';
  try {
    const saved = localStorage.getItem('mode');
    if (saved === 'dark' || saved === 'light') root.dataset.reviewMode = saved;
  } catch (e) {}

  document.addEventListener('DOMContentLoaded', () => {
    const button = document.createElement('button');
    button.id = 'mode';
    button.type = 'button';
    const moon = '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/>';
    const sun = '<circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/>';
    const draw = () => {
      const dark = isDark();
      const label = root.dataset.l === 'fr' ? (dark ? 'Mode clair' : 'Mode sombre') : (dark ? 'Light mode' : 'Dark mode');
      button.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${dark ? sun : moon}</svg>`;
      button.title = label;
      button.setAttribute('aria-label', label);
    };
    button.onclick = () => {
      root.dataset.reviewMode = isDark() ? 'light' : 'dark';
      try { localStorage.setItem('mode', root.dataset.reviewMode); } catch (e) {}
    };
    document.getElementById('lang').before(button);
    new MutationObserver(draw).observe(root, { attributeFilter: ['data-l', 'data-theme', 'data-review-mode'] });
    system.addEventListener('change', draw);
    draw();
  });
}
