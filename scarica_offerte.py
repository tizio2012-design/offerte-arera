from playwright.sync_api import sync_playwright
from pathlib import Path

URL_PAGINA = "https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page"

richieste = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        locale="it-IT",
    )
    page = context.new_page()

    # Registra tutte le richieste fatte dalla pagina
    page.on("request", lambda req: richieste.append(req.url))
    page.on("response", lambda res: print("RESPONSE:", res.status, res.url))

    print("Apro pagina ARERA...")
    page.goto(URL_PAGINA, wait_until="networkidle", timeout=90000)
    page.wait_for_timeout(5000)

    print("TITOLO:", page.title())
    print("URL FINALE:", page.url)
    print("LUNGHEZZA HTML:", len(page.content()))

    # Tutti i link
    links = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")
    print("LINK:", links)

    # Tutti i pulsanti
    bottoni = page.eval_on_selector_all("button", "els => els.map(e => e.innerText)")
    print("BOTTONI:", bottoni)

    # Tutti i form
    forms = page.eval_on_selector_all("form", "els => els.map(e => e.getAttribute('action'))")
    print("FORM ACTION:", forms)

    # Tutti gli input
    inputs = page.eval_on_selector_all("input", "els => els.map(e => e.outerHTML.slice(0,300))")
    print("INPUT:", inputs)

    print("TUTTE LE RICHIESTE:")
    for url in richieste:
        print("REQ:", url)

    browser.close()

print("Fatto spia")
