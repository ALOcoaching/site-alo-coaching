"""Contrôles de rendu et interactions réelles, desktop + mobile.

Un simple HTTP 200 ou la présence de texte ne constitue pas un test de rendu.
"""
from pathlib import Path
import pytest
from playwright.sync_api import expect

VIEWPORTS = [
    pytest.param(1280, 900, id="desktop"),
    pytest.param(768, 900, id="tablette"),
    pytest.param(375, 667, id="mobile"),
]
REVIEW_DIR = Path("visual-review")


def use_viewport(page, width, height):
    page.set_viewport_size({"width": width, "height": height})


def check_page_width(page):
    assert page.evaluate("""() => document.documentElement.scrollWidth
        <= document.documentElement.clientWidth + 2"""), "Débordement horizontal de la page"


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_faq_all_questions_expand_and_collapse(page, base_url, width, height):
    use_viewport(page, width, height)
    page.goto(f"{base_url}/faq.html")
    items = page.locator("details.faq-item")
    assert items.count() == 13
    for i in range(items.count()):
        item = items.nth(i)
        summary = item.locator("summary.faq-question")
        answer = item.locator(".faq-answer")
        expect(summary).to_be_visible()
        expect(answer).to_be_hidden()
        assert not item.evaluate("(e) => e.open")
        box = summary.evaluate("""e => {
          const s = getComputedStyle(e), r=e.getBoundingClientRect();
          const label=e.firstElementChild.getBoundingClientRect();
          const icon=e.lastElementChild.getBoundingClientRect();
          return {display:s.display, cursor:s.cursor, padding:parseFloat(s.paddingLeft),
            width:r.width, height:r.height, gap:icon.left-label.right, left:r.left,
            right:r.right, viewport:document.documentElement.clientWidth};
        }""")
        assert box["display"] == "flex" and box["cursor"] == "pointer"
        assert box["padding"] >= 12 and box["height"] >= 44
        assert box["gap"] >= 8, f"Question {i+1} : le texte touche l'icône"
        assert box["left"] >= -1 and box["right"] <= box["viewport"] + 1
        summary.click()
        expect(answer).to_be_visible()
        assert item.evaluate("(e) => e.open")
        assert answer.evaluate("(e) => e.getBoundingClientRect().height > 0")
        summary.click()
        expect(answer).to_be_hidden()
        assert not item.evaluate("(e) => e.open")
    # Navigation clavier réellement fonctionnelle, et capture de la FAQ ouverte.
    first=items.first.locator("summary")
    first.focus()
    first.press("Enter")
    expect(items.first.locator(".faq-answer")).to_be_visible()
    first.press("Space")
    expect(items.first.locator(".faq-answer")).to_be_hidden()
    first.press("Enter")
    check_page_width(page)
    REVIEW_DIR.mkdir(exist_ok=True)
    items.first.scroll_into_view_if_needed()
    page.screenshot(path=str(REVIEW_DIR / f"faq-{width}.png"), animations="disabled")


def test_faq_without_javascript(browser, base_url):
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(f"{base_url}/faq.html")
        first = page.locator("details.faq-item").first
        expect(first.locator(".faq-answer")).to_be_hidden()
        first.locator("summary").click()
        expect(first.locator(".faq-answer")).to_be_visible()
        first.locator("summary").click()
        expect(first.locator(".faq-answer")).to_be_hidden()
    finally:
        context.close()


@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_last_article_comparison_is_readable(page, base_url, width, height):
    use_viewport(page,width,height)
    page.goto(f"{base_url}/blog-article-7.html")
    wrapper = page.locator(".table-responsive")
    table = wrapper.locator("table.postures-table")
    expect(table).to_be_visible()
    assert table.locator("thead th[scope=col]").count() == 3
    assert table.locator("tbody tr").count() == 5
    assert table.locator("tbody th[scope=row]").count() == 5
    metrics = table.evaluate("""t => {
      const w=t.parentElement, wr=w.getBoundingClientRect(), ts=getComputedStyle(t);
      const cells=[...t.querySelectorAll('th,td')].map(c=>{
        const s=getComputedStyle(c), r=c.getBoundingClientRect(), range=document.createRange();
        range.selectNodeContents(c);
        const text=[...range.getClientRects()];
        return {
          padding: Math.min(parseFloat(s.paddingLeft),parseFloat(s.paddingRight)),
          inside: text.every(x=>x.left >= r.left-1 && x.right <= r.right+1
             && x.top >= r.top-1 && x.bottom <= r.bottom+1),
          height:r.height, whiteSpace:s.whiteSpace
        };
      });
      return {cells, layout:ts.tableLayout, overflow:getComputedStyle(w).overflowX,
        left:wr.left,right:wr.right, viewport:document.documentElement.clientWidth,
        scrollWidth:w.scrollWidth, clientWidth:w.clientWidth,
        headerColor:getComputedStyle(t.querySelector('thead th')).backgroundColor
      };
    }""")
    assert metrics["layout"] == "fixed"
    assert metrics["headerColor"] == "rgb(26, 35, 50)", "Couleur d'en-tête absente"
    assert metrics["overflow"] == "auto"
    assert metrics["left"] >= -1 and metrics["right"] <= metrics["viewport"]+1
    assert len(metrics["cells"]) == 18
    assert all(c["padding"] >= 10 and c["inside"] and c["height"] >= 30
               and c["whiteSpace"] == "normal" for c in metrics["cells"]), "Cellules trop serrées, texte débordant ou tronqué"
    if width == 375:
        assert metrics["scrollWidth"] > metrics["clientWidth"]
        expect(page.locator(".table-scroll-hint")).to_be_visible()
        wrapper.evaluate("e => e.scrollLeft = e.scrollWidth")
        assert wrapper.evaluate("e => e.scrollLeft") > 0
        wrapper.evaluate("e => e.scrollLeft = 0")
    else:
        assert metrics["scrollWidth"] <= metrics["clientWidth"]+1
    check_page_width(page)
    REVIEW_DIR.mkdir(exist_ok=True)
    wrapper.scroll_into_view_if_needed()
    wrapper.screenshot(path=str(REVIEW_DIR / f"article-7-table-{width}.png"), animations="disabled")


@pytest.mark.parametrize("article", range(1,8))
def test_every_blog_article_mobile_layout(page, base_url, article):
    use_viewport(page,375,667)
    page.goto(f"{base_url}/blog-article-{article}.html")
    check_page_width(page)
    # Chaque tableau ancien ou nouveau dispose d'un scroll interne, jamais du viewport.
    for table in page.locator(".article-content table").all():
        assert table.evaluate("""t => {
            const w=t.closest('.table-responsive');
            if(!w) return false;
            const r=w.getBoundingClientRect();
            return getComputedStyle(w).overflowX==='auto' && r.left>=-1
              && r.right<=document.documentElement.clientWidth+1;
        }""")
    sections = page.locator(".article-content section")
    assert sections.count() >= 2
    assert sections.first.evaluate("e => parseFloat(getComputedStyle(e).paddingTop)") == 0
