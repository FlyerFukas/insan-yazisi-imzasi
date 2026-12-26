"""Bağlam ölçüleri: bir cümle öncekine neyle bağlanıyor?

Dayandığı makaleler (tam künye: derlem/makaleler.csv):
- Barzilay ve Lapata 2008: tutarlı metinde varlıklar cümleden cümleye taşınır.
- Miltsakaki ve Kukich 2000: konu bağı kurulmadan geçiş arttıkça kompozisyon puanı düşer.
- Pitler ve Nenkova 2008: okur yargısını ortalama cümle uzunluğu değil, cümledeki eylem öbeği sayısı
  ve cümleler arası söylem bağları açıklar.
- Türkçede özne boş artgönderim çalışması (Dilbilim Araştırmaları, 2008): konu sürüyorsa özne düşer,
  konu değişince ad ya da adıl gelir. Bu yüzden düşen özne de bağ sayılır.
- Denendi, puana alınmadı: bağsız geçiş oranı. Karıştırılmış metni gerçek metinden ayıramadı, yalnız kopuk
  cümlelerin yerini göstermekte kullanılır. Kararı 04_denetle'deki verilen-yeni sınırı verir.
- Denendi, alınmadı: giriş ile son paragrafın ortak adları. İnsan metninde de sıfıra yakın, ayırt etmiyor.
Girdi: 02_cozumle'nin yazdığı CoNLL-U metni ("# paragraf = N" satırlarıyla).
"""
import re

ICERIK = {"NOUN", "PROPN"}
ZAMIR = {
    "tr": {"bu", "şu", "o", "bunlar", "şunlar", "onlar", "böyle", "öyle", "burası", "orası", "bura", "ora", "aynı", "kendi", "diğer", "öteki", "ikisi", "hepsi"},
    "en": {"this", "that", "these", "those", "it", "he", "she", "they", "such", "here", "there", "both", "same", "another", "other", "former", "latter", "so"},
}
BAGLAC = {
    "tr": r"(?:ama|fakat|ancak|oysa|halbuki|yine de|gene de|buna karşın|öte yandan|çünkü|zira|bu yüzden|bu nedenle|dolayısıyla|sonuçta|sonuç olarak|demek ki|yani|örneğin|mesela|ayrıca|üstelik|hatta|dahası|önce|sonra|ardından|derken|nitekim|kısacası|ne var ki|ve|ya da|üstüne üstlük|ilk|ikinci|üçüncü|son|aksine|tersine|öyleyse|gelgelelim|bununla birlikte)\b",
    "en": r"(?:but|however|yet|still|because|so|therefore|thus|hence|for example|for instance|also|moreover|furthermore|then|next|after|before|finally|instead|and|or|meanwhile|in fact|indeed|nevertheless|on the other hand|in other words|first|second|third|similarly|otherwise|additionally|besides|consequently|as a result|by contrast|although|though|while)\b",
}


def oku(metin):
    """CoNLL-U -> [paragraf: [cümle: {yazi, soz}]]"""
    par, cum, soz, yazi = [], [], [], ""

    def kapat():
        nonlocal soz
        if soz:
            cum.append({"yazi": yazi, "soz": soz})
        soz = []

    for s in metin.splitlines():
        if s.startswith("# paragraf"):
            kapat()
            if cum:
                par.append(cum)
            cum = []
        elif s.startswith("# text"):
            kapat()
            yazi = s.split("=", 1)[1].strip()
        elif s and s[0].isdigit():
            p = s.split("\t")
            if p[0].isdigit():
                soz.append({"id": int(p[0]), "form": p[1].lower(), "lemma": p[2].lower(), "upos": p[3],
                            "feats": p[5], "head": int(p[6]), "rel": p[7]})
        elif not s:
            kapat()
    kapat()
    if cum:
        par.append(cum)
    return par


def icerik(c):
    return {w["lemma"] for w in c["soz"] if w["upos"] in ICERIK and len(w["lemma"]) > 2}


def ozne(c):
    kok = next((w["id"] for w in c["soz"] if w["head"] == 0), None)
    return next((w for w in c["soz"] if w["head"] == kok and w["rel"].startswith("nsubj")), None)


def bagli(once, bu, dil):
    """Cümleyi öncekine bağlayan şeyin adı, yoksa ''."""
    if icerik(once) & icerik(bu):
        return "ortak ad"
    if re.match(r"\W*" + BAGLAC[dil], bu["yazi"], re.I):
        return "bağlaç"
    if any(w["upos"] in ("PRON", "DET", "ADV", "ADJ") and (w["lemma"] in ZAMIR[dil] or w["form"] in ZAMIR[dil]) for w in bu["soz"]):
        return "zamir"
    if any(w["upos"] in ("VERB", "AUX") and w["lemma"] in {x["lemma"] for x in once["soz"] if x["upos"] == "VERB"} for w in bu["soz"]):
        return "ortak eylem"
    if dil == "tr" and not ozne(bu) and any(w["head"] == 0 and "Person=" in w["feats"] for w in bu["soz"]):
        return "düşen özne"
    return ""


def olc(metin, dil):
    par = oku(metin)
    cumleler = [c for p in par for c in p]
    cift = kopuk = yinele = 0
    yerler, no = [], 0
    for p in par:
        for i, c in enumerate(p):
            no += 1
            if not i:
                continue
            cift += 1
            if not bagli(p[i - 1], c, dil):
                kopuk += 1
                yerler.append((no, c["yazi"]))
            a, b = ozne(p[i - 1]), ozne(c)
            if a and b and a["upos"] in ICERIK and a["lemma"] == b["lemma"]:
                yinele += 1
    out = {"b_kopuk_oran": round(kopuk / cift, 3) if cift >= 5 else None,
           "b_ozne_yineleme": round(yinele / cift, 3) if cift >= 5 else None,
           "b_eylem_cumle": round(sum(w["upos"] == "VERB" for c in cumleler for w in c["soz"]) / (len(cumleler) or 1), 3)}
    return out, yerler
