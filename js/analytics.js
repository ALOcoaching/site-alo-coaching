/* Instrumentation ALO : événements locaux, sans cookie ni transmission de données.
   Un outil de mesure (Plausible, Matomo ou GA4) pourra être raccordé après choix du fournisseur. */
(() => {
  const emit = (element) => {
    const eventName = element.getAttribute('data-track');
    if (!eventName) return;
    const detail = {
      event: eventName,
      label: element.getAttribute('data-track-label') || element.textContent.trim().slice(0, 80),
      page: window.location.pathname
    };
    document.dispatchEvent(new CustomEvent('alo:conversion', { detail }));
    if (typeof window.plausible === 'function') {
      window.plausible(eventName, { props: { label: detail.label, page: detail.page } });
    }
  };
  document.addEventListener('click', (event) => {
    const target = event.target.closest('[data-track]');
    if (target) emit(target);
  });
})();
