"""Aşama 2: Her metni uçtan uca çözümle.

Katmanlar (hiyerarşi): belge > paragraf > cümle > yan cümle > öbek/sözcük.
- Söz dizimi: Stanza bağımlılık ağacı (TR ve EN). Ağaç derinliği, ortalama bağımlılık
  uzaklığı (MDD), yan cümle türleri, eş/alt bağlama oranı, edilgen, POS dağılımı.
- Bağlam: bitişik cümle/paragraf sözcük örtüşmesi, verilen-yeni (önceki cümledeki
  bir içerik lemması ile açılma), söylem belirleyicileri, alıntı/soru/sayı yoğunluğu,
  paragrafın belgedeki konumuna göre rolü.
- Ritim: cümle uzunluğu patlamalılığı (std/ort), ardışık uzunluk farkı, noktalama.
Çıktı: ciktilar/agaclar/<kimlik>.conllu, ciktilar/cumleler.csv, ciktilar/paragraflar.csv,
ciktilar/belgeler.csv
Kullanım: python cozumleme/02_cozumle.py [--sinir 0]
"""
import argparse, csv, math, re, statistics as st, sys
from collections import Counter
from pathlib import Path

import stanza

KOK = Path(__file__).resolve().parent.parent
METIN, CIKTI = KOK / "derlem" / "metin", KOK / "ciktilar"
AGAC = CIKTI / "agaclar"

YAN_CUMLE = {"advcl", "ccomp", "xcomp", "acl", "acl:relcl", "csubj", "csubj:pass", "advcl:relcl"}
ICERIK_POS = {"NOUN", "PROPN", "VERB", "ADJ"}

# Söylem belirleyicileri: işlevine göre (Halliday-Hasan / PDTB üst sınıfları)
SOYLEM = {
    "tr": {
        "karsitlik": ["ama", "fakat", "ancak", "oysa", "halbuki", "yine de", "buna karşın", "buna rağmen", "ne var ki", "aksine"],
        "neden": ["çünkü", "zira", "bu yüzden", "bu nedenle", "dolayısıyla", "bu sebeple", "o yüzden", "sonuç olarak"],
        "ekleme": ["ayrıca", "üstelik", "hem de", "bunun yanı sıra", "ek olarak", "dahası", "bir de"],
        "ornek": ["örneğin", "mesela", "sözgelimi"],
        "zaman": ["ardından", "o sırada", "bu arada", "daha sonra", "o zaman"],
        "aciklama": ["yani", "başka bir deyişle", "kısacası", "aslında", "özellikle"],
    },
    "en": {
        "karsitlik": ["but", "however", "although", "though", "yet", "whereas", "nevertheless", "instead", "on the other hand", "still"],
        "neden": ["because", "so", "therefore", "thus", "hence", "as a result", "since", "consequently"],
        "ekleme": ["also", "moreover", "furthermore", "in addition", "besides"],
        "ornek": ["for example", "for instance", "such as", "e.g."],
        "zaman": ["then", "meanwhile", "later", "afterwards", "at the time"],
        "aciklama": ["in other words", "that is", "actually", "in fact", "i.e.", "particularly"],
    },
}
NOKTALAMA = {"virgul": ",", "noktali_virgul": ";", "iki_nokta": ":", "tire": "-",
             "parantez": "(", "soru": "?", "unlem": "!", "tirnak": '"', "uc_nokta": "..."}


def boru(dil):
    islem = "tokenize,mwt,pos,lemma,depparse"
    return stanza.Pipeline(dil, processors=islem, tokenize_no_ssplit=False, verbose=False,
                           download_method=None)


def paragraflar(metin):
    return [p.strip() for p in re.split(r"\n\s*\n", metin) if len(p.split()) >= 4]


def derinlik(cumle):
    ebeveyn = {w.id: w.head for w in cumle.words}
    en = 0
    for w in cumle.words:
        d, k = 0, w.id
        while k and d < 200:
            k = ebeveyn.get(k, 0)
            d += 1
        en = max(en, d)
    return en


def cumle_olc(c, dil, onceki_lemma):
    kel = [w for w in c.words if w.upos != "PUNCT"]
    n = len(kel) or 1
    rels = Counter(w.deprel for w in c.words)
    pos = Counter(w.upos for w in c.words)
    uzak = [abs(w.id - w.head) for w in kel if w.head]
    lemmalar = {(w.lemma or w.text).lower() for w in c.words if w.upos in ICERIK_POS}
    metin = c.text
    kucuk = " " + metin.lower() + " "
    ilk = kel[0] if kel else None
    kok = next((w for w in c.words if w.head == 0), None)
    yan = sum(v for k, v in rels.items() if k in YAN_CUMLE)
    olc = {
        "uzunluk": len(kel),
        "derinlik": derinlik(c),
        "mdd": round(st.mean(uzak), 3) if uzak else 0,
        "yan_cumle": yan,
        "esgudum": rels.get("conj", 0),
        "baglac_cc": rels.get("cc", 0),
        "relcl": rels.get("acl:relcl", 0) + rels.get("acl", 0),
        "advcl": rels.get("advcl", 0),
        "ccomp": rels.get("ccomp", 0) + rels.get("xcomp", 0),
        "edilgen": int(any(k.endswith(":pass") for k in rels)),
        "kok_pos": kok.upos if kok else "",
        "ilk_pos": ilk.upos if ilk else "",
        "ilk_sozcuk": (ilk.text.lower() if ilk else ""),
        "kok_konum": round((kok.id / len(c.words)), 3) if kok else 0,  # TR fiil sonda mı?
        "isim_orani": round((pos["NOUN"] + pos["PROPN"]) / n, 3),
        "fiil_orani": round(pos["VERB"] / n, 3),
        "sifat_orani": round(pos["ADJ"] / n, 3),
        "zarf_orani": round(pos["ADV"] / n, 3),
        "zamir_orani": round(pos["PRON"] / n, 3),
        "verilen_yeni": round(len(lemmalar & onceki_lemma) / (len(lemmalar) or 1), 3),
        "soru": int(metin.rstrip().endswith("?")),
        "alinti": int(bool(re.search(r'["“”«»]', metin))),
        "sayi": int(bool(re.search(r"\d", metin))),
    }
    for ad, isaret in NOKTALAMA.items():
        olc["n_" + ad] = metin.count(isaret)
    for sinif, liste in SOYLEM[dil].items():
        olc["s_" + sinif] = sum(kucuk.count(f" {b} ") + kucuk.count(f" {b},") for b in liste)
    return olc, lemmalar


def jaccard(a, b):
    return len(a & b) / (len(a | b) or 1)


def belge_cozumle(kimlik, metin, nlp, dil):
    paras = paragraflar(metin)
    cumle_satir, para_satir, conll = [], [], []
    onceki, para_lemma = set(), []
    for pi, p in enumerate(paras):
        doc = nlp(p)
        conll.append(f"# paragraf = {pi}\n" + "{:C}".format(doc) + "\n")
        p_lemma = set()
        p_uz = []
        for ci, c in enumerate(doc.sentences):
            olc, lem = cumle_olc(c, dil, onceki)
            olc.update(kimlik=kimlik, paragraf=pi, cumle=ci,
                       para_konum="ilk" if pi == 0 else "son" if pi == len(paras) - 1 else "orta",
                       cumle_konum="ilk" if ci == 0 else "son" if ci == len(doc.sentences) - 1 else "orta")
            cumle_satir.append(olc)
            onceki = lem
            p_lemma |= lem
            p_uz.append(olc["uzunluk"])
        para_satir.append({
            "kimlik": kimlik, "paragraf": pi, "cumle_sayisi": len(doc.sentences),
            "kelime": sum(p_uz), "ort_cumle": round(st.mean(p_uz), 2) if p_uz else 0,
            "onceki_para_ortusme": round(jaccard(p_lemma, para_lemma[-1]), 3) if para_lemma else "",
            "konum": "ilk" if pi == 0 else "son" if pi == len(paras) - 1 else "orta",
        })
        para_lemma.append(p_lemma)
    (AGAC / f"{kimlik}.conllu").write_text("\n".join(conll), encoding="utf-8")
    return cumle_satir, para_satir


def belge_ozet(kimlik, dil, metin, cumleler, paralar):
    uz = [c["uzunluk"] for c in cumleler if c["uzunluk"]]
    ort = st.mean(uz)
    sd = st.pstdev(uz)
    fark = [abs(a - b) for a, b in zip(uz, uz[1:])]
    toplam_kel = sum(uz) or 1
    oz = {
        "kimlik": kimlik, "dil": dil, "paragraf": len(paralar), "cumle": len(uz), "kelime": toplam_kel,
        "ort_cumle": round(ort, 2), "sd_cumle": round(sd, 2),
        "patlamalilik": round((sd - ort) / (sd + ort), 3),  # Goh-Barabasi B: -1 düzenli, 0 Poisson
        "degisim_katsayisi": round(sd / ort, 3),
        "ardisik_fark": round(st.mean(fark), 2) if fark else 0,
        "kisa_cumle_orani": round(sum(u <= 8 for u in uz) / len(uz), 3),
        "uzun_cumle_orani": round(sum(u >= 30 for u in uz) / len(uz), 3),
        "ort_paragraf_cumle": round(st.mean(p["cumle_sayisi"] for p in paralar), 2),
        "sd_paragraf_cumle": round(st.pstdev([p["cumle_sayisi"] for p in paralar]), 2),
        "tek_cumle_paragraf": round(sum(p["cumle_sayisi"] == 1 for p in paralar) / len(paralar), 3),
        "para_ortusme": round(st.mean([p["onceki_para_ortusme"] for p in paralar[1:]]), 3) if len(paralar) > 1 else 0,
    }
    for alan in ["derinlik", "mdd", "yan_cumle", "esgudum", "relcl", "advcl", "ccomp", "edilgen",
                 "isim_orani", "fiil_orani", "sifat_orani", "zarf_orani", "zamir_orani",
                 "verilen_yeni", "soru", "alinti", "sayi", "kok_konum"]:
        oz["ort_" + alan] = round(st.mean(c[alan] for c in cumleler), 3)
    for alan in [k for k in cumleler[0] if k.startswith(("n_", "s_"))]:
        oz[alan + "_1000"] = round(1000 * sum(c[alan] for c in cumleler) / toplam_kel, 2)
    oz["yan_cumle_orani"] = round(sum(c["yan_cumle"] > 0 for c in cumleler) / len(cumleler), 3)
    oz["ilk_pos_cesit"] = len({c["ilk_pos"] for c in cumleler})
    oz["ilk_sozcuk_tekrar"] = round(max(Counter(c["ilk_sozcuk"] for c in cumleler).values()) / len(cumleler), 3)
    # Sözcük çeşitliliği
    try:
        from lexicalrichness import LexicalRichness
        lr = LexicalRichness(metin)
        oz["mtld"] = round(lr.mtld(threshold=0.72), 2)
        oz["ttr"] = round(lr.ttr, 3)
    except Exception:
        oz["mtld"], oz["ttr"] = "", ""
    sozler = re.findall(r"\w+", metin.lower())
    sayac = Counter(sozler)
    oz["hapaks_orani"] = round(sum(1 for v in sayac.values() if v == 1) / (len(sayac) or 1), 3)
    # Okunabilirlik
    hece = sum(len(re.findall(r"[aeıioöuüâîûy]+" if dil == "en" else r"[aeıioöuüâîû]", s)) or 1 for s in sozler)
    if dil == "tr":  # Ateşman (1997)
        oz["okunabilirlik"] = round(198.825 - 40.175 * hece / len(sozler) - 2.610 * len(sozler) / len(uz), 1)
    else:
        import textstat
        oz["okunabilirlik"] = textstat.flesch_reading_ease(metin)
    return oz


def yaz(yol, satirlar):
    if not satirlar:
        return
    alanlar = list(dict.fromkeys(k for s in satirlar for k in s))
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(satirlar)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sinir", type=int, default=0, help="test için ilk N metin")
    ap.add_argument("--parca", default="", help="paralel çalışma: '2/6' = 6 parçanın 2.si (0'dan)")
    ap.add_argument("--birlestir", type=int, default=0, help="N parçanın çıktısını birleştir")
    ap.add_argument("--desen", default="*", help="yalnız bu metinler, ör. '*_dilbilim_*'; --birlestir ile ötekiler korunur")
    a = ap.parse_args()
    AGAC.mkdir(parents=True, exist_ok=True)
    if a.birlestir:
        for ad in ("cumleler", "paragraflar", "belgeler"):
            satir = []
            for k in range(a.birlestir):
                with open(CIKTI / f"{ad}_{k}.csv", encoding="utf-8") as f:
                    satir += list(csv.DictReader(f))
                (CIKTI / f"{ad}_{k}.csv").unlink()
            if a.desen != "*":
                eldeki = {f.stem for f in METIN.glob("*.txt")} - {f.stem for f in METIN.glob(f"{a.desen}.txt")}
                with open(CIKTI / f"{ad}.csv", encoding="utf-8") as f:
                    satir += [s for s in csv.DictReader(f) if s["kimlik"] in eldeki]
            yaz(CIKTI / f"{ad}.csv", sorted(satir, key=lambda s: s["kimlik"]))
        print("birleştirildi")
        return
    dosyalar = sorted(METIN.glob(f"{a.desen}.txt"))
    if a.sinir:
        dosyalar = dosyalar[: a.sinir]
    ek = ""
    if a.parca:  # boyuta göre dengeli dağıt
        k, n = map(int, a.parca.split("/"))
        kutular = [[0, []] for _ in range(n)]
        for f in sorted(dosyalar, key=lambda f: -f.stat().st_size):
            hedef = min(kutular, key=lambda x: x[0])
            hedef[1].append(f)
            hedef[0] += f.stat().st_size
        dosyalar = sorted(kutular[k][1])
        ek = f"_{k}"
        import torch
        torch.set_num_threads(2)
    borular = {}
    tum_c, tum_p, tum_b = [], [], []
    for i, f in enumerate(dosyalar, 1):
        kimlik = f.stem
        dil = kimlik[:2]
        if dil not in borular:
            borular[dil] = boru(dil)
        metin = f.read_text(encoding="utf-8")
        try:
            cs, ps = belge_cozumle(kimlik, metin, borular[dil], dil)
            for c in cs:
                c["dil"] = dil
            tum_c += cs
            tum_p += ps
            tum_b.append(belge_ozet(kimlik, dil, metin, cs, ps))
            print(f"[{i}/{len(dosyalar)}] {kimlik}: {len(ps)} paragraf, {len(cs)} cümle", flush=True)
        except Exception as e:
            print(f"[{i}] {kimlik} HATA: {e}", file=sys.stderr, flush=True)
    yaz(CIKTI / f"cumleler{ek}.csv", tum_c)
    yaz(CIKTI / f"paragraflar{ek}.csv", tum_p)
    yaz(CIKTI / f"belgeler{ek}.csv", tum_b)
    print("bitti:", len(tum_b), "belge,", len(tum_c), "cümle")


if __name__ == "__main__":
    main()
