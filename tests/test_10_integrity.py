"""
Tests d'intégrité — liens internes, ressources statiques et nouveaux articles.
Ces contrôles évitent les régressions silencieuses lors des évolutions du site.
"""
from pathlib import Path
from urllib.parse import urljoin, urlparse

import pytest


ROOT = Path(__file__).resolve().parents[1]
HTML_PAGES = sorted(path.name for path in ROOT.glob("*.html"))
IGNORED_SCHEMES = ("mailto:", "tel:", "javascript:", "data:")


@pytest.mark.parametrize("filename", HTML_PAGES)
def test_all_internal_references_return_success(page, base_url, filename):
    """Tous les liens et fichiers locaux référencés par les pages doivent exister."""
    response = page.goto(f"{base_url}/{filename}")
    assert response and response.status == 200, f"Page inaccessible : {filename}"

    references = page.locator(
        "a[href], img[src], script[src], link[href], source[src], video[poster]"
    )
    failures = []

    for index in range(references.count()):
        element = references.nth(index)
        attribute = "src" if element.get_attribute("src") else (
            "poster" if element.get_attribute("poster") else "href"
        )
        raw_url = (element.get_attribute(attribute) or "").strip()

        if not raw_url or raw_url.startswith(IGNORED_SCHEMES) or raw_url.startswith("#"):
            continue

        target = urljoin(page.url, raw_url)
        parsed = urlparse(target)
        if parsed.netloc and parsed.netloc != urlparse(base_url).netloc:
            continue

        result = page.request.get(target)
        if not result.ok:
            failures.append(f"{raw_url} -> HTTP {result.status}")

    assert not failures, f"Références cassées dans {filename} :\n" + "\n".join(failures)


@pytest.mark.parametrize("filename", HTML_PAGES)
def test_internal_fragment_targets_exist(page, base_url, filename):
    """Les ancres internes (#section) doivent pointer vers un élément existant."""
    page.goto(f"{base_url}/{filename}")
    fragments = page.locator("a[href^='#']")
    missing = []

    for index in range(fragments.count()):
        href = fragments.nth(index).get_attribute("href") or ""
        if href in ("", "#"):
            continue
        target_id = href[1:]
        if page.locator(f"#{target_id}").count() == 0:
            missing.append(href)

    assert not missing, f"Ancres inexistantes dans {filename} : {missing}"


def test_blog_lists_articles_five_and_six(page, base_url):
    """Les deux nouveaux articles doivent être accessibles depuis le blog."""
    page.goto(f"{base_url}/blog.html")
    for article in ("blog-article-5.html", "blog-article-6.html"):
        link = page.locator(f"a[href='{article}']")
        assert link.count() >= 1, f"{article} absent de la page blog"
        assert link.first.is_visible(), f"Lien vers {article} non visible"


@pytest.mark.parametrize(
    "filename, expected_terms",
    [
        ("blog-article-5.html", ("DIALOG", "risques", "chef de projet")),
        ("blog-article-6.html", ("posture", "confidentialité", "partenariat")),
        ("blog-article-7.html", ("psychologue", "consultant", "formateur", "coach", "manager")),
    ],
)
def test_new_articles_have_expected_content(page, base_url, filename, expected_terms):
    """Les articles 5 et 6 doivent conserver leurs messages clés."""
    page.goto(f"{base_url}/{filename}")
    body = page.locator("body").inner_text().casefold()
    for term in expected_terms:
        assert term.casefold() in body, f"Terme clé absent de {filename} : {term}"
