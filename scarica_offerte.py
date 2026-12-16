import requests
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import date

URL_PAGINA = "https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://www.ilportaleofferte.it/",
    "Connection": "keep-alive",
}

Path("offerte").mkdir(exist_ok=True)

session = requests.Session()
session.headers.update(HEADERS)

pagina = session.get(URL_PAGINA, timeout=60)
print("Status pagina:", pagina.status_code)
pagina.raise_for_status()

soup = BeautifulSoup(pagina.text, "html.parser")

trovati = []
for link in soup.find_all("a", href=True):
    href = link["href"]
    if ".csv" in href.lower() or ".xml" in href.lower():
        if href.startswith("http"):
            trovati.append(href)
        else:
            trovati.append("https://www.ilportaleofferte.it" + href)

print("Link trovati:", trovati)

for url in trovati:
    nome = url.split("/")[-1].split("?")[0]
    if not nome:
        continue
    dati = session.get(url, timeout=120)
    print(url, "->", dati.status_code, len(dati.content))
    if dati.status_code == 200 and len(dati.content) > 1000:
        Path("offerte", nome).write_bytes(dati.content)
        print("Salvato:", nome)
        if "PLACET" in nome.upper():
            Path("offerte", "placet-ultimo.csv").write_bytes(dati.content)
        if "LIBERO" in nome.upper() or "MLIBERO" in nome.upper():
            Path("offerte", "mercato-libero-ultimo.csv").write_bytes(dati.content)

Path("offerte", "ultimo-aggiornamento.txt").write_text(f"Ultimo controllo: {date.today()}\n", encoding="utf-8")
print("Fatto:", date.today())
