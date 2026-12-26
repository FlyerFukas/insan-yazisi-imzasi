"""Aşama 1c: Düz metinleri internete gitmeden derlem/ham/*.html'den yeniden kur.

Telifli tam metinler depoya girmez; depoyu klonlayan kişi önce 01_topla.py ile ham
sayfaları indirir, ya da ham sayfalar elindeyse bu betikle metni aynen geri kurar.
Ayıklama kuralları 01_topla.py ile aynıdır. Çıktı derlem/metin_ozgun/, ardından
01b_temizle.py çalıştırılır.
Kullanım: python cozumleme/01c_hamdan_kur.py [--hepsi]  (varsayılan: yalnız eksik olanlar)
"""
import argparse, importlib, re, sys
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
top = importlib.import_module("01_topla")
KOK = top.KOK
OZGUN = KOK / "derlem" / "metin_ozgun"
AYLAR = ["January", "February", "March", "April", "May", "June", "July", "August",
         "September", "October", "November", "December"]


def pg_metin(html):
    soup = BeautifulSoup(re.sub(r"<br\s*/?>\s*<br\s*/?>", "\n\n", html, flags=re.I), "lxml")
    govde = soup.find("font", attrs={"face": "verdana"}) or soup.body
    metin = govde.get_text("\n") if govde else ""
    m = re.search(r"(%s)\s+(20\d\d)" % "|".join(AYLAR), metin[:200])
    metin = metin[m.end():]
    metin = re.split(r"\n\s*(Notes|Thanks to)\b", metin)[0]
    metin = re.sub(r"[ \t]+", " ", metin)
    return "\n\n".join(p.replace("\n", " ").strip() for p in re.split(r"\n\s*\n", metin) if p.strip())


def plos_metin(xml_metni):
    xml = BeautifulSoup(xml_metni, "lxml-xml")
    body = xml.find("body")
    for t in body.find_all(["fig", "table-wrap", "disp-formula", "supplementary-material"]):
        t.decompose()
    for t in body.find_all("xref"):
        t.decompose()
    paras = []
    for p in body.find_all("p"):
        m = re.sub(r"\s+", " ", p.get_text(" ")).strip()
        m = re.sub(r"\s*\[\s*[,–\-\s]*\]", "", m)
        m = re.sub(r"\s+([.,;:)])", r"\1", m).replace("( ", "(")
        if len(m.split()) >= 4:
            paras.append(m)
    return "\n\n".join(paras)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hepsi", action="store_true")
    a = ap.parse_args()
    OZGUN.mkdir(parents=True, exist_ok=True)
    kat = pd.read_csv(KOK / "derlem" / "katalog.csv")
    n = eksik = 0
    for s in kat.itertuples():
        hedef = OZGUN / f"{s.kimlik}.txt"
        if s.kaynak == "dilbilim" or (hedef.exists() and not a.hepsi):  # makaleler PDF'ten gelir: 01d
            continue
        ham = KOK / "derlem" / "ham" / f"{s.kimlik}.html"
        if not ham.exists():
            print("ham yok, 01_topla.py ile indir:", s.kimlik)
            eksik += 1
            continue
        html = ham.read_text(encoding="utf-8")
        if s.kaynak == "paulgraham":
            metin = pg_metin(html)
        elif s.kaynak == "plos":
            metin = plos_metin(html)
        else:
            metin = top.cikar(html, s.url).get("text", "")
        metin = re.sub(r"\n{3,}", "\n\n", metin).strip()
        hedef.write_text(metin + "\n", encoding="utf-8")
        n += 1
    print(f"kurulan: {n}, ham sayfası eksik: {eksik}")


if __name__ == "__main__":
    main()
