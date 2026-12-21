"""Aşama 1b: Derlemi temizle, türleri düzelt.

- Kazıma artığı: editör kodları (YÖ), (BB/NK); iletişim satırları; boş/beyaz satırlar.
- Tekrar: başka paragrafın içinde aynen geçen kısa spot satırları.
- PLOS: [1], [2]-[5] atıf işaretleri.
- Bianet: sonda "* Ad Soyad, unvan" dipnotu varsa konuk yazar -> tür "kose".
- Liste/link derlemesi olan metinleri katalogdan çıkar.
Özgün düz metin derlem/metin_ozgun/ altında saklanır.
"""
import re, shutil
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
METIN, OZGUN, KATALOG = KOK / "derlem" / "metin", KOK / "derlem" / "metin_ozgun", KOK / "derlem" / "katalog.csv"
CIKAR_BASLIK = ["Interesting Links"]

EDITOR = re.compile(r"\s*\((?:[A-ZÇĞİÖŞÜ]{1,4}/?){1,4}\)\s*$")
ILETISIM = re.compile(r"^(Tel|Faks|Fax|E-?posta|Web|Adres)\b|@|\[email", re.I)
ATIF = re.compile(r"\s?\[\d+(?:\s?[,–\-]\s?\d+)*\]")


def temizle(metin, kaynak):
    satirlar = [s.strip() for s in metin.splitlines()]
    satirlar = [s for s in satirlar if s and not ILETISIM.search(s)]
    satirlar = [EDITOR.sub("", s) for s in satirlar]
    if kaynak == "plos":
        satirlar = [ATIF.sub("", s) for s in satirlar]
    if kaynak == "joel":
        satirlar = [s for s in satirlar if not re.search(r"unsubscribe|notification|WhatCounts", s)]
    # tekrar eden kısa spot satırları
    tam = "\n".join(satirlar)
    sade = lambda s: re.sub(r'[\W_]+', " ", s).strip().lower()
    temiz = []
    for i, s in enumerate(satirlar):
        if len(s.split()) < 20 and sum(sade(s) in sade(t) for t in satirlar) > 1:
            continue
        temiz.append(s)
    dipnot = bool(temiz) and temiz[-1].startswith("*")
    if dipnot:
        temiz = temiz[:-1]
    return "\n\n".join(temiz) + "\n", dipnot


def main():
    OZGUN.mkdir(exist_ok=True)
    kat = pd.read_csv(KATALOG)
    sil = kat[kat.baslik.isin(CIKAR_BASLIK)]
    for k in sil.kimlik:
        (METIN / f"{k}.txt").unlink(missing_ok=True)
    kat = kat[~kat.kimlik.isin(sil.kimlik)]
    for i, s in kat.iterrows():
        f = METIN / f"{s.kimlik}.txt"
        o = OZGUN / f.name
        if not o.exists():
            shutil.copy(f, o)
        metin, dipnot = temizle(o.read_text(encoding="utf-8"), s.kaynak)
        f.write_text(metin, encoding="utf-8")
        if s.kaynak == "bianet" and dipnot:
            kat.at[i, "tur"] = "kose"
        kat.at[i, "kelime"] = len(metin.split())
    kat.to_csv(KATALOG, index=False)
    print("çıkarılan:", list(sil.kimlik))
    print(kat.groupby(["dil", "tur"]).agg(n=("kimlik", "size"), kelime=("kelime", "sum")))


if __name__ == "__main__":
    main()
