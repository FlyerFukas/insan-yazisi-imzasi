"""Aşama 1d: 2000-2010 arası dil makalelerini (imla, söz dizimi, cümle, bağlam) derleme ekle.

Künyeler derlem/makaleler.csv içinde (kimlik, dil, yıl, yazar, başlık, dergi, lisans, pdf, sayfa).
  python cozumleme/01d_makaleler.py --indir     eksik PDF'leri tek tek indirir (dergi siteleri hızlı istekte kapanır)
  python cozumleme/01d_makaleler.py --cikar     PDF -> düz metin -> derlem/metin + katalog.csv
PDF okuma: varsa birleşik OCR sistemi (OCR_SISTEMI ortam değişkeni ya da Music/OCR), yoksa pypdf.
Makale başına en çok KELIME_SINIRI kelime alınır; böylece uzun makaleler imzayı tek başına belirlemez.
"""
import argparse, csv, os, re, statistics, subprocess, time
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HAM, METIN, OZGUN = KOK / "derlem" / "ham", KOK / "derlem" / "metin", KOK / "derlem" / "metin_ozgun"
LISTE, KATALOG = KOK / "derlem" / "makaleler.csv", KOK / "derlem" / "katalog.csv"
OCR = Path(os.environ.get("OCR_SISTEMI", KOK.parent / "OCR" / "ocr.py"))
OCR_PYTHON = os.environ.get("OCR_PYTHON", str(Path.home() / "AppData/Local/Python/pythoncore-3.14-64/python.exe"))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130 Safari/537.36"}
KELIME_SINIRI, EN_AZ, BEKLE = 3000, 500, 6
ESKI_YAZI = str.maketrans("õýþðÝÞÐ", "ıışğİŞĞ")  # eski Türkçe yazı tipleri PDF'te böyle çıkar

SON = re.compile(r"^\W*(?:\d+\.?\s*)?(kaynakça|kaynaklar|kaynakca|bibliyografya|references?|bibliography|works cited|acknowledge?ments?|notlar|notes|ekler?|appendix)\W*$", re.I)
BAS = re.compile(r"^\W*(?:[\dIVX]+\W*)?(giriş|gi̇ri̇ş|girış|introduction)\W*$", re.I)
BITIS = re.compile(r"[.!?…:][\"'”’)\]]*\d{0,2}$")
ATIF = re.compile(r"\s?\((?:[^()]{0,120}?\b(?:1[89]|20)\d\d[a-z]?(?:\s?[:,;][^()]{0,60})?)\)|\s?\[\d+(?:\s?[,–-]\s?\d+)*\]")
ISLEV = {"tr": {"ve", "bir", "bu", "ile", "de", "da", "için", "olarak", "gibi", "daha", "çok", "ne", "o", "ki", "ise", "en"},
         "en": {"the", "of", "and", "to", "in", "a", "is", "that", "for", "as", "with", "this", "are", "be", "it", "on"}}


def liste_oku():
    with open(LISTE, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def indir():
    import requests
    HAM.mkdir(parents=True, exist_ok=True)
    eksik = [s for s in liste_oku() if not (HAM / f"{s['kimlik']}.pdf").exists()]
    print(f"indirilecek PDF: {len(eksik)}", flush=True)
    for i, s in enumerate(eksik, 1):
        durum = "inmedi"
        for deneme in range(3):
            try:
                r = requests.get(s["pdf"], headers=UA, timeout=60)
            except requests.RequestException as e:
                durum = type(e).__name__
                continue
            if b"%PDF" in r.content[:1024]:
                (HAM / f"{s['kimlik']}.pdf").write_bytes(r.content)
                durum = "indi"
                break
            durum = str(r.status_code)
            if r.status_code != 429:
                break
            time.sleep(int(r.headers.get("Retry-After", 0) or 0) or 30 * (deneme + 1))
        print(f"  {i}/{len(eksik)} {durum} {s['kimlik']} {s['baslik'][:50]}", flush=True)
        time.sleep(BEKLE)


def pdf_oku(yollar, zorla=False):
    """{kimlik: [sayfa metni]}; zorla: bozuk metin katmanını yok say, sayfayı görüntüden oku."""
    if OCR.exists() and Path(OCR_PYTHON).exists():
        cikti = HAM / ("ocr_zorla" if zorla else "ocr")
        ek = ["--zorla-ocr", "--tur", "basili", "--motor", "tesseract"] if zorla else []
        subprocess.run([OCR_PYTHON, str(OCR), *map(str, yollar), "--cikti", str(cikti), *ek], check=True, stdout=subprocess.DEVNULL)
        sonuc = {}
        for y in yollar:
            ad = re.sub(r"\W+", "_", y.stem)
            klasor = max(cikti.glob(f"{ad}*"), key=lambda k: k.stat().st_mtime)
            sonuc[y.stem] = [p.read_text(encoding="utf-8", errors="replace") for p in sorted(klasor.glob("sayfa_*.txt"))]
        return sonuc
    if zorla:  # görüntüden okuma yalnız OCR sistemiyle yapılır
        return {}
    from pypdf import PdfReader
    return {y.stem: [p.extract_text() or "" for p in PdfReader(y).pages] for y in yollar}


def paragraflar(sayfalar, dil):
    """Satırlardan paragraf kurar; üst/alt bilgi, tablo, örnek, dipnot ve kaynakçayı atar."""
    if dil == "tr":
        sayfalar = [sf.translate(ESKI_YAZI) for sf in sayfalar]
    sade = lambda s: re.sub(r"[\d\W]+", " ", s).strip().lower()
    tekrar = Counter(k for sf in sayfalar for k in {sade(x) for x in sf.splitlines()})
    satirlar = []
    for sf in sayfalar:
        for x in sf.replace("\u00ad", "-").replace("\ufb01", "fi").replace("\ufb02", "fl").splitlines():
            x = re.sub(r"\s+", " ", x).strip()
            if not x or re.fullmatch(r"[\W\d]+", x) or (len(sayfalar) > 3 and sade(x) and tekrar[sade(x)] >= 3):
                continue
            satirlar.append(x)
    son = next((i for i, x in enumerate(satirlar) if i > len(satirlar) * .4 and SON.match(x)), len(satirlar))
    bas = next((i for i, x in enumerate(satirlar[:int(len(satirlar) * .35)]) if BAS.match(x)), int(len(satirlar) * .06))
    satirlar = satirlar[bas:son]
    if not satirlar:
        return []
    genis = statistics.quantiles([len(x) for x in satirlar], n=10)[6] if len(satirlar) > 10 else 60
    par, kume = [], ""
    for x in satirlar:
        if kume.endswith("-") and x[:1].islower():
            kume = kume[:-1] + x
        else:
            kume = f"{kume} {x}".strip()
        if len(x) < .85 * genis:  # satır dolmadan bitmişse paragraf ya da başlık sonu
            if BITIS.search(x) or len(x) < .5 * genis:
                par.append(kume)
                kume = ""
    par.append(kume)
    return [p for p in map(lambda p: duzyazi(p, dil), par) if p]


def duzyazi(p, dil):
    """Yalnız düzgün düzyazı paragrafını döndürür, değilse boş."""
    p = re.sub(r"\s+([,.;:])", r"\1", ATIF.sub("", p)).strip()
    p = re.sub(r"(?<=[a-zçğıöşü][.!?])\d{1,2}(?=\s|$)", "", p)  # dipnot numarası
    kel = p.split()
    if len(kel) < 25 or not BITIS.search(p) or not re.match(r"[\"“'‘(]?[A-ZÇĞİÖŞÜÂ]", p):
        return ""
    if sum(not c.isalpha() and not c.isspace() for c in p) / len(p) > .09:  # tablo, formül, kısaltma listesi
        return ""
    if sum(k.strip(",.;:").lower() in ISLEV[dil] for k in kel) / len(kel) < (.06 if dil == "tr" else .2):
        return ""
    if sum(len(k) == 1 for k in kel) / len(kel) > .12 or "@" in p or "\ufffd" in p:
        return ""
    if dil == "tr" and sum(c in "çğışöüÇĞİŞÖÜ" for c in p) / len(p) < .04:  # bozuk yazı tipi ya da yabancı özet
        return ""
    return p


def cikar():
    kayit = [s for s in liste_oku() if (HAM / f"{s['kimlik']}.pdf").exists()]
    islenen = {s["kimlik"] for s in kayit}
    metin = pdf_oku([HAM / f"{s['kimlik']}.pdf" for s in kayit])
    with open(KATALOG, encoding="utf-8") as f:
        okur = csv.DictReader(f)
        alan, satir = list(okur.fieldnames or []), [s for s in okur if s["kimlik"] not in islenen]
    METIN.mkdir(parents=True, exist_ok=True)
    OZGUN.mkdir(parents=True, exist_ok=True)
    giren = 0

    def sec(s, sayfalar):
        par, n = [], 0
        if len(re.findall(r'[a-zçğıöşü][!"#$%&][a-zçğıöşü]', " ".join(sayfalar))) > 20:  # harfleri kayıp yazı tipi
            return par, n
        for p in paragraflar(sayfalar, s["dil"]):
            if n + len(p.split()) > KELIME_SINIRI:
                break
            par.append(p)
            n += len(p.split())
        return par, n

    secim = {s["kimlik"]: sec(s, metin[s["kimlik"]]) for s in kayit}
    az = [s for s in kayit if secim[s["kimlik"]][1] < EN_AZ]
    yeniden = pdf_oku([HAM / f"{s['kimlik']}.pdf" for s in az], zorla=True) if az else {}
    for s in az:
        if s["kimlik"] in yeniden:
            secim[s["kimlik"]] = max(secim[s["kimlik"]], sec(s, yeniden[s["kimlik"]]), key=lambda x: x[1])
    for s in kayit:
        par, n = secim[s["kimlik"]]
        if n < EN_AZ:
            print(f"  - elendi ({n} kelime) {s['kimlik']} {s['baslik'][:50]}")
            continue
        for k in (METIN, OZGUN):
            (k / f"{s['kimlik']}.txt").write_text("\n\n".join(par) + "\n", encoding="utf-8")
        satir.append(dict(kimlik=s["kimlik"], dil=s["dil"], kaynak="dilbilim", tur="akademik", yil=s["yil"],
                          tarih=s["yil"], yazar=s["yazar"], baslik=s["baslik"], kelime=n, url=s["pdf"]))
        giren += 1
    with open(KATALOG, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alan)
        w.writeheader()
        w.writerows(satir)
    print(f"derleme giren makale: {giren}/{len(kayit)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", action="store_true")
    ap.add_argument("--cikar", action="store_true")
    a = ap.parse_args()
    if a.indir:
        indir()
    if a.cikar or not a.indir:
        cikar()
