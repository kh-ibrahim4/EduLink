(function () {
  const root = document.documentElement;
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = window.matchMedia('(pointer: fine)').matches;

  function countUp(element) {
    const target = Number(element.dataset.count);
    const start = performance.now();
    function frame(now) {
      const progress = Math.min((now - start) / 1400, 1);
      element.textContent = Math.round(target * (1 - Math.pow(1 - progress, 3)));
      if (progress < 1) {
        requestAnimationFrame(frame);
      }
    }
    requestAnimationFrame(frame);
  }

  function reveal() {
    const items = document.querySelectorAll('[data-reveal], main .card, main .panel, main .lesson-row');
    if (calm || !('IntersectionObserver' in window)) {
      return;
    }
    const observer = new IntersectionObserver(
      function (entries) {
        let order = 0;
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) {
            return;
          }
          const element = entry.target;
          element.style.animationDelay = Math.min(order++ * 80, 480) + 'ms';
          element.classList.add('revealed');
          element.classList.remove('pending-reveal');
          element.querySelectorAll('[data-count]').forEach(countUp);
          observer.unobserve(element);
        });
      },
      { threshold: 0.08 }
    );
    items.forEach(function (element) {
      element.classList.add('pending-reveal');
      observer.observe(element);
    });
  }

  function scrollEffects() {
    const navbar = document.querySelector('.navbar-edulink');
    function update() {
      const max = root.scrollHeight - window.innerHeight;
      root.style.setProperty('--scrolled', max > 0 ? window.scrollY / max : 0);
      navbar.classList.toggle('is-scrolled', window.scrollY > 12);
    }
    window.addEventListener('scroll', update, { passive: true });
    update();
  }

  function pointerEffects() {
    if (calm || !fine) {
      return;
    }
    document.querySelectorAll('.lift').forEach(function (card) {
      card.addEventListener('pointermove', function (event) {
        const box = card.getBoundingClientRect();
        const x = (event.clientX - box.left) / box.width;
        const y = (event.clientY - box.top) / box.height;
        card.style.setProperty('--mx', x * 100 + '%');
        card.style.setProperty('--my', y * 100 + '%');
        card.style.transform =
          'perspective(900px) rotateX(' + (0.5 - y) * 5 + 'deg) rotateY(' + (x - 0.5) * 5 + 'deg) translateY(-6px)';
      });
      card.addEventListener('pointerleave', function () {
        card.style.transform = '';
      });
    });
    const stage = document.querySelector('[data-parallax]');
    if (stage) {
      stage.closest('.showcase').addEventListener('pointermove', function (event) {
        const x = event.clientX / window.innerWidth - 0.5;
        const y = event.clientY / window.innerHeight - 0.5;
        stage.querySelectorAll('[data-depth]').forEach(function (layer) {
          const depth = Number(layer.dataset.depth);
          layer.style.translate = x * depth + 'px ' + y * depth + 'px';
        });
      });
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    reveal();
    scrollEffects();
    pointerEffects();
  });
})();
