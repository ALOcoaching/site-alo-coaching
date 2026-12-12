"""
Contrôles transverses de qualité : liens internes, ressources, sitemap et instrumentation.
Ces tests n'envoient aucune donnée réelle et ne soumettent aucun formulaire à Netlify.
"""
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

import pytest

PAGES = [
    "/", "/formations.html", "/coaching.html", "/a-propos.html",
    "/contact.html", "/blog.html",
    "/blog-article-1.html", "/blog-article-2.html",
    "/blog-article-3.html", "/blog-article-4.html",
    "/blog-article-5.html", "/blog-article-6.html",
    "/faq.html", "/temoignages.html", "/forfait-it.html",
    "/lead-magnet.html", "/mentions-legales.html",
    "/politique-confidentialite.html",
]

def _page_url(base_url, path):
    return base_url.rstrip("/") + (path if path.startswith("/") else "/" + path)

@pytest.mark.parametrize("path", PAGES)
def test_internal_assets_load_without_http_errors(page, base_url, path):
    """Les ressources locales (CSS, JS, images) ne doivent pas répondre en erreur."""
    origin = urlparse(base_url)
    failures = []
    def inspect(response):
        parsed = urlparse(response.url)
        if parsed.netloc == origin.netloc and response.status >= 400:
            failures.append((response.status, response.url))
    page.on("response", inspect)
    response = page.goto(_page_url(base_url, path), wait_until="networkidle")
    assert response and response.status == 200
    assert not failures, f"Ressources locales en erreur sur {path}: {failures}"

@pytest.mark.parametrize("path", PAGES)
def test_internal_links_resolve(page, base_url, path):
    """Les liens internes vers des pages HTML doivent pointer vers une ressource existante."""
    page.goto(_page_url(base_url, path), wait_until="domcontentloaded")
    origin = urlparse(base_url)
    hrefs = page.locator("a[href]").evaluate_all("(els) => els.map(a => a.getAttribute('href'))")
    checked = set()
    broken = []
    for href in hrefs:
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        target = urljoin(page.url, href)
        parsed = urlparse(target)
        if parsed.netloc != origin.netloc:
            continue
        if parsed.path.endswith(("/", ".html")) or not parsed.path.rsplit("/", 1)[-1].count("."):
            if target in checked:
                continue
            checked.add(target)
            try:
                result = page.request.get(target, timeout=10000)
                if result.status >= 400:
                    broken.append((result.status, href, target))
            except Exception as exc:
                broken.append((str(exc), href, target))
    assert not broken, f"Liens internes cassés depuis {path}: {broken}"

def test_sitemap_is_valid_and_lists_all_recent_articles(page, base_url):
    """Le sitemap XML est valide et référence les six articles du blog."""
    response = page.request.get(_page_url(base_url, "/sitemap.xml"))
    assert response.status == 200
    root = ET.fromstring(response.text())
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [node.text or "" for node in root.findall(".//sm:loc", ns)]
    for number in range(1, 7):
        assert any(f"blog-article-{number}.html" in url for url in locations), \
            f"Article {number} absent du sitemap"

def test_blog_lists_articles_5_and_6(page, base_url):
    """Les deux articles récents sont accessibles depuis la liste du blog."""
    page.goto(_page_url(base_url, "/blog.html"))
    for number in (5, 6):
        link = page.locator(f"a[href='blog-article-{number}.html']")
        assert link.count() >= 1, f"Article {number} absent de la page blog"

def test_conversion_tracking_hooks_are_present(page, base_url):
    """Les principaux CTA portent un identifiant d'événement exploitable par un outil analytics."""
    page.goto(_page_url(base_url, "/"))
    tracked = page.locator("[data-track]")
    assert tracked.count() >= 1, "Aucun point de mesure data-track sur l'accueil"

def test_conversion_tracking_emits_event(page, base_url):
    """Un clic sur un CTA émet un événement local sans transmission réseau."""
    page.goto(_page_url(base_url, "/"))
    result = page.evaluate("""() => new Promise(resolve => {
      document.addEventListener('alo:conversion', event => resolve(event.detail), {once:true});
      const target = document.querySelector('[data-track]');
      if (!target) return resolve(null);
      target.addEventListener('click', event => event.preventDefault(), {once:true});
      target.click();
    })""")
    assert result and result.get("event"), "Aucun événement de conversion émis"
