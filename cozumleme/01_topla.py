"""Aşama 1: 2000-2010 arası insan yazımı metinleri topla.

Kaynaklar: Bianet (TR haber/köşe), Paul Graham ve Joel Spolsky (EN deneme),
BBC News arşivi (EN haber), PLOS ONE (EN akademik, CC-BY).
Ham HTML derlem/ham/, düz metin derlem/metin/, künye derlem/katalog.csv.
Kullanım:
  python cozumleme/01_topla.py --katalogdan   katalogdaki sayfaları ve dil makalelerini adreslerinden geri kurar
  python cozumleme/01_topla.py [--hedef-tr 60]  kataloğa yeni metin arar
"""
import argparse, csv, hashlib, importlib, json, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
import trafilatura
from bs4 import BeautifulSoup

KOK = Path(__file__).resolve().parent.parent
HAM, METIN = KOK / "derlem" / "ham", KOK / "derlem" / "metin"
KATALOG = KOK / "derlem" / "katalog.csv"
UA = {"User-Agent": "Mozilla/5.0 (derlem-arastirma)"}
YIL_MIN, YIL_MAX, MIN_KELIME = 2000, 2010, 300
ALANLAR = ["kimlik", "dil", "kaynak", "tur", "yil", "tarih", "yazar", "baslik", "kelime", "url"]

oturum = requests.Session()
oturum.headers.update(UA)


def getir(url, deneme=2):
    for i in range(deneme):
        try:
            r = oturum.get(url, timeout=25)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(1 + i)
    return None


def katalog_oku():
    if not KATALOG.exists():
        return {}
    with open(KATALOG, encoding="utf-8") as f:
        return {s["url"]: s for s in csv.DictReader(f)}


def kaydet(kayitlar, dil, kaynak, tur, url, html, metin, tarih, yazar, baslik):
    metin = re.sub(r"\n{3,}", "\n\n", metin).strip()
    kelime = len(metin.split())
    yil = int(tarih[:4]) if tarih else 0
    if url in kayitlar or kelime < MIN_KELIME or not (YIL_MIN <= yil <= YIL_MAX):
        return False
    kimlik = f"{dil}_{kaynak}_{yil}_{hashlib.md5(url.encode()).hexdigest()[:6]}"
    (HAM / f"{kimlik}.html").write_text(html, encoding="utf-8")
    (METIN / f"{kimlik}.txt").write_text(metin + "\n", encoding="utf-8")
    kayitlar[url] = dict(kimlik=kimlik, dil=dil, kaynak=kaynak, tur=tur, yil=yil,
                         tarih=tarih, yazar=yazar or "", baslik=(baslik or "").strip(),
                         kelime=kelime, url=url)
    with open(KATALOG, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        w.writeheader()
        w.writerows(kayitlar.values())
    print(f"  + {kimlik} ({kelime} k) {baslik[:60] if baslik else ''}", flush=True)
    return True


def cikar(html, url):
    """trafilatura ile ana metin + künye."""
    j = trafilatura.extract(html, url=url, output_format="json", with_metadata=True,
                            include_comments=False, include_tables=False, favor_precision=True)
    return json.loads(j) if j else {}


def say(kayitlar, kaynak):
    return sum(1 for s in kayitlar.values() if s["kaynak"] == kaynak)


# ---------------- Bianet ----------------
def bianet(kayitlar, hedef):
    araliklar = [(1000, 20000), (20000, 94000), (94000, 127500)]
    rnd = random.Random(2010)
    adaylar = [rnd.randint(a, b) for a, b in araliklar for _ in range(400)]
    rnd.shuffle(adaylar)
    yil_say = {}
    for i in adaylar:
        if say(kayitlar, "bianet") >= hedef:
            break
        r = getir(f"https://bianet.org/haber/x-{i}")
        if not r:
            continue
        d = cikar(r.text, r.url)
        tarih = d.get("date") or ""
        m = re.search(r"(20[01]\d-\d\d-\d\d)", r.text)
        if m and (not tarih or tarih[:4] > "2010"):
            tarih = m.group(1)
        yil = tarih[:4]
        if yil_say.get(yil, 0) >= max(3, hedef // 8):  # yıllara yay
            continue
        tur = "kose" if "/yazarlar/" in r.url or "yazar" in (d.get("categories") or "") else "haber"
        if kaydet(kayitlar, "tr", "bianet", tur, r.url, r.text, d.get("text", ""), tarih,
                  d.get("author"), d.get("title")):
            yil_say[yil] = yil_say.get(yil, 0) + 1
        time.sleep(0.4)


# ---------------- Paul Graham ----------------
def paulgraham(kayitlar, hedef):
    r = getir("http://www.paulgraham.com/articles.html")
    linkler = re.findall(r'href="([a-z0-9]+\.html)"', r.text)
    for ad in linkler:
        if say(kayitlar, "paulgraham") >= hedef:
            break
        url = f"http://www.paulgraham.com/{ad}"
        s = getir(url)
        if not s:
            continue
        # PG paragrafları <br><br> ya da <br /><br /> ile ayırır
        soup = BeautifulSoup(re.sub(r"<br\s*/?>\s*<br\s*/?>", "\n\n", s.text, flags=re.I), "lxml")
        govde = soup.find("font", attrs={"face": "verdana"}) or soup.body
        metin = govde.get_text("\n") if govde else ""
        m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d\d)", metin[:200])
        if not m:
            continue
        ay = ["January", "February", "March", "April", "May", "June", "July", "August",
              "September", "October", "November", "December"].index(m.group(1)) + 1
        metin = metin[m.end():]
        metin = re.split(r"\n\s*(Notes|Thanks to)\b", metin)[0]
        metin = re.sub(r"[ \t]+", " ", metin)
        metin = "\n\n".join(p.replace("\n", " ").strip() for p in re.split(r"\n\s*\n", metin) if p.strip())
        baslik = soup.title.get_text() if soup.title else ad
        kaydet(kayitlar, "en", "paulgraham", "deneme", url, s.text, metin,
               f"{m.group(2)}-{ay:02d}-01", "Paul Graham", baslik)
        time.sleep(0.3)


# ---------------- Joel on Software ----------------
def joel(kayitlar, hedef):
    rnd = random.Random(7)
    urller = []
    for yil in range(2000, 2011):
        r = getir(f"https://www.joelonsoftware.com/{yil}/")
        if not r:
            continue
        bul = set(re.findall(rf'https://www\.joelonsoftware\.com/{yil}/\d\d/\d\d/[a-z0-9\-]+/', r.text))
        urller += rnd.sample(sorted(bul), min(2, len(bul)))
    for url in urller:
        if say(kayitlar, "joel") >= hedef:
            break
        s = getir(url)
        if not s:
            continue
        d = cikar(s.text, url)
        tarih = "-".join(re.search(r"/(\d{4})/(\d\d)/(\d\d)/", url).groups())
        kaydet(kayitlar, "en", "joel", "deneme", url, s.text, d.get("text", ""), tarih,
               "Joel Spolsky", d.get("title"))
        time.sleep(0.3)


# ---------------- BBC News (Wayback ön sayfa -> canlı arşiv) ----------------
def bbc(kayitlar, hedef):
    urller = []
    for yil in (2001, 2003, 2005, 2007, 2009, 2010):
        r = getir(f"https://web.archive.org/web/{yil}0615000000/http://news.bbc.co.uk/2/hi/default.stm")
        if not r:
            continue
        bul = re.findall(r'news\.bbc\.co\.uk/(?:\d/)?hi/([a-z_/]+/\d{6,8}\.stm)', r.text)
        sec = [b for b in dict.fromkeys(bul) if not b.startswith(("default", "programmes"))]
        urller += [f"http://news.bbc.co.uk/2/hi/{b}" for b in sec[:6]]
    for url in urller:
        if say(kayitlar, "bbc") >= hedef:
            break
        s = getir(url)
        if not s:
            continue
        d = cikar(s.text, s.url)
        tarih = d.get("date") or ""
        m = re.search(r'name="OriginalPublicationDate" content="(\d{4})/(\d\d)/(\d\d)', s.text)
        if m:
            tarih = "-".join(m.groups())
        tur = "haber"
        kaydet(kayitlar, "en", "bbc", tur, s.url, s.text, d.get("text", ""), tarih,
               d.get("author") or "BBC News", d.get("title"))
        time.sleep(0.3)


# ---------------- PLOS ONE (API, gövde metni) ----------------
def plos(kayitlar, hedef):
    q = ('journal_key:PLoSONE AND doc_type:full AND article_type:"Research Article" '
         'AND publication_date:[2007-01-01T00:00:00Z TO 2010-12-31T23:59:59Z]')
    r = oturum.get("https://api.plos.org/search", params={
        "q": q, "fl": "id,title_display,author_display,publication_date,body,subject",
        "rows": hedef * 3, "start": 137, "wt": "json"}, timeout=60)
    for doc in r.json()["response"]["docs"]:
        if say(kayitlar, "plos") >= hedef:
            break
        # API gövdesi paragrafsız gelir; paragraf hiyerarşisi için JATS XML'i kullan
        x = getir(f"https://journals.plos.org/plosone/article/file?id={doc['id']}&type=manuscript")
        if not x:
            continue
        xml = BeautifulSoup(x.content, "lxml-xml")
        body = xml.find("body")
        if not body:
            continue
        for t in body.find_all(["fig", "table-wrap", "disp-formula", "supplementary-material"]):
            t.decompose()
        for t in body.find_all("xref"):
            t.decompose()
        paras = []
        for p in body.find_all("p"):
            m = re.sub(r"\s+", " ", p.get_text(" ")).strip()
            m = re.sub(r"\s*\[\s*[,–\-\s]*\]", "", m)           # boş kalan atıf parantezleri
            m = re.sub(r"\s+([.,;:)])", r"\1", m).replace("( ", "(")
            if len(m.split()) >= 4:
                paras.append(m)
        govde = "\n\n".join(paras)
        url = f"https://journals.plos.org/plosone/article?id={doc['id']}"
        kaydet(kayitlar, "en", "plos", "akademik", url, x.text, govde,
               doc["publication_date"][:10], "; ".join(doc.get("author_display", [])[:3]),
               re.sub("<[^>]+>", "", doc.get("title_display", "")))


def katalogdan():
    """Katalogdaki adreslerden eksik ham sayfaları indir, sonra metni çıkar (01c) ve temizle (01b)."""
    eksik = [s for s in katalog_oku().values() if s["kaynak"] != "dilbilim" and not (HAM / f"{s['kimlik']}.html").exists()]
    print(f"indirilecek sayfa: {len(eksik)}", flush=True)

    def indir(s):
        url = s["url"]
        if s["kaynak"] == "plos":  # paragraflar için makalenin XML hali
            url = url.replace("/article?id=", "/article/file?id=") + "&type=manuscript"
        r = getir(url)
        if r:
            (HAM / f"{s['kimlik']}.html").write_text(r.text, encoding="utf-8")
        return s, bool(r)

    with ThreadPoolExecutor(6) as havuz:
        inmeyen = [s for s, tamam in havuz.map(indir, eksik) if not tamam]
    for s in inmeyen:
        print("  ! inmedi:", s["kimlik"], s["url"])
    print(f"indi: {len(eksik) - len(inmeyen)}, inmedi: {len(inmeyen)}", flush=True)
    sys.argv = sys.argv[:1]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    importlib.import_module("01c_hamdan_kur").main()
    makale = importlib.import_module("01d_makaleler")
    makale.indir()
    makale.cikar()
    importlib.import_module("01b_temizle").main()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hedef-tr", type=int, default=60)
    ap.add_argument("--kaynak", nargs="*", default=["plos", "paulgraham", "joel", "bbc", "bianet"])
    ap.add_argument("--katalogdan", action="store_true", help="katalogdaki metinleri adreslerinden geri kur")
    a = ap.parse_args()
    HAM.mkdir(parents=True, exist_ok=True)
    METIN.mkdir(parents=True, exist_ok=True)
    if a.katalogdan:
        return katalogdan()
    kayitlar = katalog_oku()
    hedefler = {"bianet": a.hedef_tr, "paulgraham": 16, "joel": 12, "bbc": 15, "plos": 12}
    islev = {"bianet": bianet, "paulgraham": paulgraham, "joel": joel, "bbc": bbc, "plos": plos}
    for k in a.kaynak:
        print(f"[{k}] hedef {hedefler[k]}, mevcut {say(kayitlar, k)}", flush=True)
        try:
            islev[k](kayitlar, hedefler[k])
        except Exception as e:  # bir kaynak çökse diğerleri sürsün
            print(f"  ! {k} hata: {e}", file=sys.stderr)
    print("TOPLAM", len(kayitlar))


if __name__ == "__main__":
    main()
