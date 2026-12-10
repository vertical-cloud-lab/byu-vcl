// On-screen preview only: fit the poster to the window, and press "g" to toggle region guides.
// build.py sets window.__POSTER_BUILD__ before load, so PDFs and PNGs are never scaled.
(function () {
  if (window.__POSTER_BUILD__) return;
  function fit() {
    var page = document.querySelector('.poster-page');
    if (!page) return;
    var s = Math.min(window.innerWidth / page.offsetWidth, window.innerHeight / page.offsetHeight, 1);
    document.documentElement.style.setProperty('--preview-scale', s);
  }
  window.addEventListener('resize', fit);
  window.addEventListener('load', fit);
  fit();
  document.addEventListener('keydown', function (e) {
    if (e.key === 'g') document.body.classList.toggle('show-guides');
  });
})();
