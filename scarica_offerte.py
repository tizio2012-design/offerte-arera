import requests
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import date

URL_PAGINA = "https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page"

Path("offerte").mkdir(exist_ok=True)

pagina = requests.get(URL_PAGINA, timeout=60)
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
    dati = requests.get(url, timeout=120)
    if dati.status_code == 200 and len(dati.content) > 1000:
        Path("offerte", nome).write_bytes(dati.content)
        print("Salvato:", nome)
        # Copia a nome fisso per il bottone della pagina
        if "PLACET" in nome.upper():
            Path("offerte", "placet-ultimo.csv").write_bytes(dati.content)
        if "LIBERO" in nome.upper() or "MLIBERO" in nome.upper():
            Path("offerte", "mercato-libero-ultimo.csv").write_bytes(dati.content)

Path("offerte", "ultimo-aggiornamento.txt").write_text(f"Ultimo controllo: {date.today()}\n", encoding="utf-8")
print("Fatto:", date.today())
