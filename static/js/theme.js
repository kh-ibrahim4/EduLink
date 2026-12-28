(function () {
  const root = document.documentElement;
  const key = 'edulink-theme';

  function read() {
    try {
      return localStorage.getItem(key);
    } catch (error) {
      return null;
    }
  }

  function apply(theme) {
    root.setAttribute('data-bs-theme', theme);
  }

  apply(read() || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));

  document.addEventListener('click', function (event) {
    if (!event.target.closest('[data-theme-toggle]')) {
      return;
    }
    const next = root.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
    apply(next);
    try {
      localStorage.setItem(key, next);
    } catch (error) {
      return;
    }
  });
})();
