"""HTML to PDF with headless Chromium."""

def to_pdf(html, pdf):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as s:
        br=s.chromium.launch(); pg=br.new_page(viewport={'width':1600,'height':900})
        pg.goto(html.as_uri()); pg.evaluate('document.fonts.ready')
        pg.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True); br.close()
