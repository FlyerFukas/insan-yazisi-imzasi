"""Aşama 4: Yeni bir metni insan yazısı imzasıyla karşılaştır.

Metni 02_cozumle ile aynı ölçülerle çözümler, her ölçüyü derlemin p10-p90 bandına
yerleştirir; bandın dışındaki ölçüleri "imzadan sapma" olarak, ne yapılacağıyla birlikte
listeler. Bir 0-100 "imza uyumu" puanı verir (bant içindeki ölçülerin ağırlıklı oranı).
Kullanım: python cozumleme/04_denetle.py metin.txt [--dil tr|en] [--tur haber|kose|deneme|akademik] [--json]
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
coz = importlib.import_module("02_cozumle")

KOK = Path(__file__).resolve().parent.parent

# Ölçü: (ağırlık, açıklama, düşükse öneri, yüksekse öneri)
OLCULER = {
    "degisim_katsayisi": (3, "cümle uzunluğu çeşitliliği", "cümleler birbirine çok benziyor: kısa bir vurgu cümlesi ve uzun bir açıklama cümlesi karıştır", "uzunluklar aşırı dalgalı"),
    "patlamalilik": (2, "uzunluk patlamalılığı", "ritim tekdüze", "ritim aşırı kırık"),
    "ort_cumle": (2, "ortalama cümle uzunluğu", "cümleler çok kısa ve kesik", "cümleler çok uzun; bazılarını böl"),
    "ardisik_fark": (2, "ardışık cümle farkı", "art arda gelen cümleler aynı boyda", "geçişler sert"),
    "ort_derinlik": (2, "ağaç derinliği", "söz dizimi sığ: yan cümle, ortaç, ulaç kullan", "iç içe yapı fazla"),
    "ort_mdd": (1, "bağımlılık uzaklığı", "öğeler hep yan yana", "öğeler birbirinden çok uzak, okuma zor"),
    "yan_cumle_orani": (2, "yan cümleli cümle oranı", "hep tek yüklemli düz cümleler", "neredeyse her cümle karmaşık"),
    "ort_paragraf_cumle": (2, "paragraf başına cümle", "paragraflar çok kısa (liste gibi)", "paragraflar çok uzun"),
    "sd_paragraf_cumle": (2, "paragraf boyu çeşitliliği", "bütün paragraflar aynı boyda: şablon kokuyor", "paragraf boyları aşırı farklı"),
    "tek_cumle_paragraf": (1, "tek cümlelik paragraf oranı", "", "tek cümlelik paragraf fazla (sosyal medya üslubu)"),
    "para_ortusme": (1, "paragraflar arası sözcük bağı", "paragraflar birbirine bağlanmıyor", "paragraflar birbirini tekrarlıyor"),
    "ort_verilen_yeni": (2, "verilen-yeni bağı", "her cümle yeni konu açıyor, önceki cümleye dönmüyor", "cümleler aynı sözcükleri döndürüyor"),
    "ilk_sozcuk_tekrar": (1, "cümle açılışı tekrarı", "", "cümleler hep aynı sözcükle açılıyor"),
    "ilk_pos_cesit": (1, "cümle açılış çeşitliliği", "cümleler hep aynı türden sözcükle açılıyor", ""),
    "mtld": (2, "sözcük çeşitliliği (MTLD)", "aynı sözcükler dönüp duruyor", "sözcük seçimi aşırı süslü ya da terim yığını"),
    "hapaks_orani": (1, "tek geçen sözcük oranı", "söz dağarı dar", ""),
    "n_virgul_1000": (1, "virgül sıklığı", "virgül çok az", "virgül çok fazla"),
    "n_iki_nokta_1000": (1, "iki nokta sıklığı", "", "iki nokta fazla (YZ metinlerinde sık)"),
    "n_tire_1000": (1, "tire sıklığı", "", "tire fazla (uzun tire YZ izi)"),
    "s_karsitlik_1000": (1, "karşıtlık bağlaçları", "hiç 'ama/fakat' yok: düşünce tek yönlü", "karşıtlık bağlacı aşırı"),
    "s_ekleme_1000": (1, "ekleme bağlaçları", "", "'ayrıca/üstelik' fazla: liste gibi akıyor"),
    "ort_zamir_orani": (1, "zamir oranı", "zamir az: kişisel ses yok", ""),
    "ort_soru": (1, "soru cümlesi oranı", "", "soru fazla"),
    "okunabilirlik": (1, "okunabilirlik", "metin çok ağır", "metin çok basit"),
}


def tur_bandi(imza, tur, olcu):
    t = imza.get("tur_olcu", {}).get(tur, {})
    return t.get(olcu) or imza["belge_olcu"].get(olcu)


def denetle(metin, dil, tur=None):
    imza = json.loads((KOK / "imza" / f"imza_{dil}.json").read_text(encoding="utf-8"))
    coz.AGAC.mkdir(parents=True, exist_ok=True)
    nlp = coz.boru(dil)
    cs, ps = coz.belge_cozumle("_denetim", metin, nlp, dil)
    oz = coz.belge_ozet("_denetim", dil, metin, cs, ps)
    (coz.AGAC / "_denetim.conllu").unlink(missing_ok=True)
    sonuc, top_a, uyan_a = [], 0, 0
    for k, (a, ad, dus, yuk) in OLCULER.items():
        bant = tur_bandi(imza, tur, k) if tur else imza["belge_olcu"].get(k)
        if not bant or oz.get(k) in ("", None):
            continue
        v = float(oz[k])
        durum = "bantta" if bant["p10"] <= v <= bant["p90"] else "dusuk" if v < bant["p10"] else "yuksek"
        top_a += a
        uyan_a += a if durum == "bantta" else 0
        sonuc.append({"olcu": k, "ad": ad, "deger": v, "p10": bant["p10"], "medyan": bant["medyan"],
                      "p90": bant["p90"], "durum": durum,
                      "oneri": dus if durum == "dusuk" else yuk if durum == "yuksek" else ""})
    return {"puan": round(100 * uyan_a / (top_a or 1)), "ozet": oz, "olculer": sonuc}


def yazim_uyarisi(metin, dil):
    """Puana girmez: şapkalı harf ve cansız özneye insan fiili (Furkan, 23.12.2026)."""
    if dil != "tr":
        return []
    u = [f"şapkalı harf: {w}" for w in dict.fromkeys(re.findall(r"\w*[\u00e2\u00ee\u00fb\u00c2\u00ce\u00db]\w*", metin))]
    kalip = r"[^.!?\n]*\b(?:harita|uydu|veri|tablo|sayı|kare)\w*\b[^.!?\n]*\b(?:tanımaz|tanımıyor|bakar|konuşur|konuşuyor|buluşur|buluştu|buluşturur)\b[^.!?\n]*"
    return u + [f"muğlak olabilir, işlemi yaz: {m.strip()}" for m in re.findall(kalip, metin, flags=re.I)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dosya")
    ap.add_argument("--dil")
    ap.add_argument("--tur")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    metin = Path(a.dosya).read_text(encoding="utf-8")
    dil = a.dil or ("tr" if re.search(r"[çğışöüÇĞİŞÖÜ]", metin) else "en")
    r = denetle(metin, dil, a.tur)
    r["yazim"] = yazim_uyarisi(metin, dil)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    print(f"İmza uyumu: {r['puan']}/100  (dil={dil}, tür={a.tur or 'tümü'})\n")
    for s in sorted(r["olculer"], key=lambda s: s["durum"] == "bantta"):
        isaret = "  " if s["durum"] == "bantta" else "!!"
        print(f"{isaret} {s['ad']:<32} {s['deger']:>8}  bant {s['p10']}-{s['p90']} (medyan {s['medyan']})")
        if s["oneri"]:
            print(f"     -> {s['oneri']}")
    for u in r["yazim"]:
        print(f"!! {u}")


if __name__ == "__main__":
    main()
