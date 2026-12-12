/* ============================================
   ALO Coaching & Formation — Scripts
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  // --- Navbar scroll effect ---
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 50);
    });
  }

  // --- Mobile menu toggle ---
  const navToggle = document.querySelector('.nav-toggle');
  const navLinks = document.querySelector('.nav-links');
  if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
      navLinks.classList.toggle('active');
      const spans = navToggle.querySelectorAll('span');
      navToggle.classList.toggle('open');
    });

    // Close menu on link click
    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        navLinks.classList.remove('active');
      });
    });
  }

  // --- Scroll reveal animations ---
  const fadeElements = document.querySelectorAll('.fade-in');
  if (fadeElements.length > 0) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

    fadeElements.forEach(el => observer.observe(el));
  }

  // --- Active nav link ---
  const currentPage = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(link => {
    const href = link.getAttribute('href');
    if (href === currentPage || (currentPage === '' && href === 'index.html')) {
      link.classList.add('active');
    }
  });

  // --- Hero expertise carousel ---
  const heroCarousel = document.querySelector('[data-hero-carousel]');
  if (heroCarousel) {
    const slides = Array.from(heroCarousel.querySelectorAll('[data-slide]'));
    const dots = Array.from(heroCarousel.querySelectorAll('[data-carousel-to]'));
    let activeIndex = 0;
    const normalizeIndex = (index) => {
      if (!slides.length) return 0;
      return ((index % slides.length) + slides.length) % slides.length;
    };
    const showSlide = (index) => {
      if (!slides.length) return;
      activeIndex = normalizeIndex(index);
      slides.forEach((slide, slideIndex) => {
        const offset = normalizeIndex(slideIndex - activeIndex);
        slide.classList.toggle('is-active', offset === 0);
        slide.classList.toggle('is-next', offset === 1);
        slide.classList.toggle('is-prev', offset === slides.length - 1);
        slide.setAttribute('aria-hidden', offset === 0 ? 'false' : 'true');
      });
      dots.forEach((dot, dotIndex) => {
        const isActive = dotIndex === activeIndex;
        dot.classList.toggle('is-active', isActive);
        if (isActive) dot.setAttribute('aria-current', 'true');
        else dot.removeAttribute('aria-current');
      });
      heroCarousel.dataset.activeIndex = String(activeIndex);
    };
    // Délégation d'événements : les contrôles restent actifs quel que soit l'index.
    heroCarousel.addEventListener('click', (event) => {
      const control = event.target.closest('[data-carousel-prev], [data-carousel-next], [data-carousel-to]');
      if (!control || !heroCarousel.contains(control)) return;
      if (control.hasAttribute('data-carousel-prev')) showSlide(activeIndex - 1);
      else if (control.hasAttribute('data-carousel-next')) showSlide(activeIndex + 1);
      else {
        const targetIndex = Number(control.dataset.carouselTo);
        if (Number.isInteger(targetIndex)) showSlide(targetIndex);
      }
    });
    showSlide(0);
  }
  // --- Contact form (Netlify) ---
  const contactForm = document.querySelector('.contact-form form');
  if (contactForm) {
    contactForm.addEventListener('submit', (e) => {
      const btn = contactForm.querySelector('button[type="submit"]');
      if (btn) {
        btn.textContent = 'Envoi en cours...';
        btn.disabled = true;
      }
    });
  }

  // --- Smooth scroll for anchor links ---
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', (e) => {
      const targetId = anchor.getAttribute('href');
      if (targetId === '#') return;
      const target = document.querySelector(targetId);
      if (target) {
        e.preventDefault();
        const navHeight = navbar ? navbar.offsetHeight : 0;
        const targetPos = target.getBoundingClientRect().top + window.pageYOffset - navHeight;
        window.scrollTo({ top: targetPos, behavior: 'smooth' });
      }
    });
  });

  // --- Counter animation for stats ---
  const counters = document.querySelectorAll('.hero-stat .number');
  if (counters.length > 0) {
    const animateCounter = (el) => {
      const target = parseInt(el.getAttribute('data-count'), 10);
      const suffix = el.getAttribute('data-suffix') || '';
      const prefix = el.getAttribute('data-prefix') || '';
      const duration = 2000;
      const step = target / (duration / 16);
      let current = 0;

      const timer = setInterval(() => {
        current += step;
        if (current >= target) {
          current = target;
          clearInterval(timer);
        }
        el.textContent = prefix + Math.floor(current) + suffix;
      }, 16);
    };

    // Animate counters immediately on load (no delay for hero section)
    counters.forEach(counter => {
      // Start animation after a small delay to ensure page is rendered
      setTimeout(() => animateCounter(counter), 100);
    });
  }

});
