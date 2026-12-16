"""
Tests de non-régression — Page d'accueil (index.html).
Vérifie le hero, les stats, les sections clés, le CTA.
"""
from playwright.sync_api import expect


def test_hero_title(page, base_url):
    """Le titre hero principal doit être visible."""
    page.goto(f"{base_url}/")
    h1 = page.locator("h1")
    expect(h1).to_be_visible()
    title = h1.inner_text().lower()
    assert "projet" in title and "pilotent" in title
    hero_text = page.locator(".hero-text").inner_text().lower()
    assert "leadership" in hero_text and "ia opérationnelle" in hero_text


def test_hero_cta_buttons(page, base_url):
    """Les boutons CTA du hero doivent exister."""
    page.goto(f"{base_url}/")
    cta = page.locator(".hero .btn, .hero-content .btn")
    assert cta.count() >= 1, "Au moins 1 bouton CTA dans le hero"


def test_stats_section(page, base_url):
    """La section stats (30 ans, etc.) doit être visible."""
    page.goto(f"{base_url}/")
    stats = page.locator(".hero-stat, .stat, [data-count]")
    assert stats.count() >= 1, "Au moins 1 stat sur la page d'accueil"


def test_formations_section(page, base_url):
    """La section formations phares doit exister."""
    page.goto(f"{base_url}/")
    assert "formation" in page.content().lower()


def test_temoignages_section(page, base_url):
    """La section témoignages doit exister."""
    page.goto(f"{base_url}/")
    assert "client" in page.content().lower() or "moignage" in page.content().lower()


def test_no_english_on_homepage(page, base_url):
    """Pas de texte en anglais visible sur l'accueil (hors code/attributs)."""
    page.goto(f"{base_url}/")
    body_text = page.locator("body").inner_text().lower()
    english_markers = ["thank you", "submit", "click here", "read more", "learn more"]
    for marker in english_markers:
        assert marker not in body_text, f"Texte anglais détecté : '{marker}'"

def test_hero_carousel_first_card_is_ia(page, base_url):
    """La première carte du hero met en avant l’IA opérationnelle."""
    page.goto(f"{base_url}/")
    first_card = page.locator(".hero-card.is-active")
    expect(first_card).to_be_visible()
    assert "ia" in first_card.inner_text().lower()


def test_hero_carousel_next_loops_after_last_card(page, base_url):
    """La flèche suivante revient à la première carte après la troisième."""
    page.goto(f"{base_url}/")
    next_button = page.locator("[data-carousel-next]")
    for expected in ["Management de projet", "Leadership & management", "Le projet augmenté par l’IA"]:
        next_button.click()
        active = page.locator(".hero-card.is-active")
        expect(active).to_be_visible()
        assert expected.lower() in active.inner_text().lower()


def test_hero_carousel_previous_loops_before_first_card(page, base_url):
    """La flèche précédente revient à la troisième carte depuis la première."""
    page.goto(f"{base_url}/")
    page.locator("[data-carousel-prev]").click()
    active = page.locator(".hero-card.is-active")
    expect(active).to_be_visible()
    assert "leadership" in active.inner_text().lower()


def test_hero_carousel_dots_select_each_card(page, base_url):
    """Chaque indicateur permet de sélectionner directement sa carte."""
    page.goto(f"{base_url}/")
    expected = ["ia", "management de projet", "leadership"]
    for index, keyword in enumerate(expected):
        page.locator("[data-carousel-to='{}']".format(index)).click()
        active = page.locator(".hero-card.is-active")
        expect(active).to_be_visible()
        assert keyword in active.inner_text().lower()
        assert page.locator("[data-carousel-to='{}']".format(index)).get_attribute("aria-current") == "true"

def test_hero_carousel_has_no_decorative_icons(page, base_url):
    """Le carrousel du hero reste sobre, sans pictogrammes décoratifs."""
    page.goto(f"{base_url}/")
    assert page.locator("[data-hero-carousel] .card-icon").count() == 0