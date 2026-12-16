from playwright.sync_api import sync_playwright
from pathlib import Path
from datetime import date
import re

URL_PAGINA = "https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page"

Path("offerte").mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        locale="it-IT",
    )
    page = context.new_page()
    print("Apro pagina ARERA...")
    page.goto(URL_PAGINA, wait_until="networkidle", timeout=90000)
    page.wait_for_timeout(3000)

    links = page.eval_on_selector_all(
        "a[href]",
        "els => els.map(e => e.getAttribute('href'))"
    )
    print("Link trovati nella pagina:", len(links))

    trovati = []
    for href in links:
        if href and (".csv" in href.lower() or ".xml" in href.lower()):
            if href.startswith("http"):
                trovati.append(href)
            else:
                trovati.append("https://www.ilportaleofferte.it" + href)

    print("File da scaricare:", trovati)

    # Scarica usando gli stessi cookie del browser
    for url in trovati:
        nome = url.split("/")[-1].split("?")[0]
        if not nome:
            continue
        try:
            resp = context.request.get(url, timeout=120000)
            print(url, "->", resp.status)
            if resp.status == 200 and len(resp.body()) > 1000:
                data = resp.body()
                Path("offerte", nome).write_bytes(data)
                print("Salvato:", nome)
                if "PLACET" in nome.upper():
                    Path("offerte", "placet-ultimo.csv").write_bytes(data)
                if "LIBERO" in nome.upper() or "MLIBERO" in nome.upper():
                    Path("offerte", "mercato-libero-ultimo.csv").write_bytes(data)
        except Exception as e:
            print("Errore download", url, e)

    browser.close()

Path("offerte", "ultimo-aggiornamento.txt").write_text(f"Ultimo controllo: {date.today()}\n", encoding="utf-8")
print("Fatto:", date.today())
