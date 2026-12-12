/* Gestion des formulaires ALO — scripts externes compatibles avec la CSP. */
(() => {
  const submitForm = async (form, successElement, titleElement, fallbackMessage) => {
    const button = form.querySelector('button[type="submit"]');
    const originalLabel = button ? button.textContent : '';
    const errorElement = form.querySelector('[data-form-error]');
    if (errorElement) { errorElement.hidden = true; errorElement.textContent = ''; }
    if (button) { button.disabled = true; button.textContent = 'Envoi en cours...'; }
    const params = new URLSearchParams();
    params.append('form-name', form.getAttribute('name') || '');
    form.querySelectorAll('input, textarea, select').forEach((input) => {
      if (!input.name || input.type === 'hidden' || input.type === 'submit') return;
      if (input.type === 'checkbox') { if (input.checked) params.append(input.name, input.value); }
      else params.append(input.name, input.value);
    });
    try {
      const response = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: params.toString() });
      if (!response.ok) throw new Error('Form submission failed');
      form.style.display = 'none';
      if (titleElement) titleElement.style.display = 'none';
      if (successElement) successElement.style.display = 'block';
      if (typeof window.aloTrack === 'function') {
        window.aloTrack(form.id === 'contact-form' ? 'contact_form_success' : 'lead_magnet_success', { form: form.id });
      }
    } catch (error) {
      if (errorElement) { errorElement.textContent = fallbackMessage; errorElement.hidden = false; }
      if (button) { button.disabled = false; button.textContent = originalLabel; }
    }
  };
  const contactForm = document.getElementById('contact-form');
  if (contactForm) contactForm.addEventListener('submit', (event) => {
    event.preventDefault();
    submitForm(contactForm, document.getElementById('form-success'), document.getElementById('form-title'),
      'Erreur lors de l’envoi. Veuillez réessayer ou me contacter au 06 80 92 32 59.');
  });
  const leadForm = document.getElementById('lead-magnet-form');
  if (leadForm) leadForm.addEventListener('submit', (event) => {
    event.preventDefault();
    submitForm(leadForm, document.getElementById('lead-form-success'), document.getElementById('lead-form-title'),
      'Erreur lors de l’envoi. Veuillez réessayer.');
  });
})();
