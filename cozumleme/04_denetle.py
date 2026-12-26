"""Aşama 4: Yeni bir metni insan yazısı imzasıyla karşılaştır.

Metni 02_cozumle ile aynı ölçülerle çözümler, her ölçüyü derlemin p10-p90 bandına
yerleştirir; bandın dışındaki ölçüleri "imzadan sapma" olarak, ne yapılacağıyla birlikte
listeler. Bir 0-100 "imza uyumu" puanı verir (bant içindeki ölçülerin ağırlıklı oranı).
Kullanım: python cozumleme/04_denetle.py metin.txt [--dil tr|en] [--tur haber|kose|deneme|akademik] [--json]
"""
import argparse, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
coz = importlib.import_module("02_cozumle")
net = importlib.import_module("07_netlik")
baglam = importlib.import_module("08_baglam")
imla = importlib.import_module("09_imla")
kalip = importlib.import_module("11_kalip")

KOK = Path(__file__).resolve().parent.parent
# Cümlenin içerik sözcüklerinden kaçı önceki cümlede de var (metin ortalaması). Cümleleri karıştırılmış
# metinlerin %90-100'ü bu sınırın altında kalır, 182 insan metninden yalnız 6'sı kalır.
BAG_SINIRI, BAG_EN_AZ_CUMLE = 0.04, 8
KALIP_EN_AZ = 3  # kısa metinde tek kalıp yüzünden durdurma
HEDEF_IMZA, HEDEF_NET = 60, 85  # 60: insan metinlerinin yaklaşık %80'i geçer; netlikte gazeteci p90'ının üstü

# Ağırlıklar 12_karsilastir.py'den: insanla YZ'yi iyi ayıran ölçü ağır, iki dilde ters yöne giden ölçü 0.
# 0 ağırlıklı ölçü puana girmez, yalnız bilgi olarak yazılır.
# Ölçü: (ağırlık, açıklama, düşükse öneri, yüksekse öneri)
OLCULER = {
    "degisim_katsayisi": (3, "cümle uzunluğu çeşitliliği", "cümleler hep aynı boyda (YZ metninin en belirgin izi): 4-6 kelimelik cümleyle 15-20 kelimelik cümleyi yan yana koy", "uzunluklar aşırı dalgalı"),
    "patlamalilik": (2, "uzunluk patlamalılığı", "ritim tekdüze", "ritim aşırı kırık"),
    "ort_cumle": (1, "ortalama cümle uzunluğu", "cümleler çok kısa ve kesik", "cümleler çok uzun; bazılarını böl"),
    "ardisik_fark": (1, "ardışık cümle farkı", "art arda gelen cümleler aynı boyda", "geçişler sert"),
    "ort_derinlik": (1, "ağaç derinliği", "söz dizimi sığ: yan cümle, ortaç, ulaç kullan", "iç içe yapı fazla"),
    "ort_mdd": (0, "bağımlılık uzaklığı", "öğeler hep yan yana", "öğeler birbirinden çok uzak, okuma zor"),
    "yan_cumle_orani": (1, "yan cümleli cümle oranı", "hep tek yüklemli düz cümleler", "neredeyse her cümle karmaşık"),
    "ort_paragraf_cumle": (2, "paragraf başına cümle", "paragraflar çok kısa (liste gibi)", "paragraflar çok uzun"),
    "sd_paragraf_cumle": (1, "paragraf boyu çeşitliliği", "bütün paragraflar aynı boyda: şablon kokuyor", "paragraf boyları aşırı farklı"),
    "tek_cumle_paragraf": (1, "tek cümlelik paragraf oranı", "", "tek cümlelik paragraf fazla (sosyal medya üslubu)"),
    "para_ortusme": (0, "paragraflar arası sözcük bağı", "paragraflar birbirine bağlanmıyor", "paragraflar birbirini tekrarlıyor"),
    "ort_verilen_yeni": (3, "verilen-yeni bağı", "her cümle yeni konu açıyor, önceki cümleye dönmüyor", "cümleler aynı sözcükleri döndürüyor"),
    "ilk_sozcuk_tekrar": (0, "cümle açılışı tekrarı", "", "cümleler hep aynı sözcükle açılıyor"),
    "ilk_pos_cesit": (1, "cümle açılış çeşitliliği", "cümleler hep aynı türden sözcükle açılıyor", ""),
    "mtld": (3, "sözcük çeşitliliği (MTLD)", "aynı sözcükler dönüp duruyor", "hiç sözcük yinelenmiyor (YZ izi): eş anlamlı arama, aynı şeye hep aynı adı ver"),
    "hapaks_orani": (1, "tek geçen sözcük oranı", "söz dağarı dar", "sözcüklerin çoğu bir kez geçiyor (YZ izi): konunun ana sözcüklerini yinele"),
    "n_virgul_1000": (2, "virgül sıklığı", "virgül çok az", "virgül çok fazla"),
    "n_iki_nokta_1000": (1, "iki nokta sıklığı", "", "iki nokta fazla (YZ metinlerinde sık)"),
    "n_tire_1000": (1, "tire sıklığı", "", "tire fazla (uzun tire YZ izi)"),
    "s_karsitlik_1000": (0, "karşıtlık bağlaçları", "hiç 'ama/fakat' yok: düşünce tek yönlü", "karşıtlık bağlacı aşırı"),
    "s_ekleme_1000": (0, "ekleme bağlaçları", "", "'ayrıca/üstelik' fazla: liste gibi akıyor"),
    "ort_zamir_orani": (0, "zamir oranı", "zamir az: kişisel ses yok", ""),
    "ort_soru": (0, "soru cümlesi oranı", "", "soru fazla"),
    "okunabilirlik": (1, "okunabilirlik", "metin çok ağır", "metin çok basit"),
    "b_ozne_yineleme": (0, "aynı öznenin yinelenmesi", "", "aynı özne art arda yazılmış: konu sürüyorsa özneyi düşür ya da zamir kullan"),
    "b_eylem_cumle": (1, "cümle başına eylem", "eylem az: ad yığınını eyleme çevir", "bir cümleye çok eylem sığmış"),
}


def tur_bandi(imza, tur, olcu):
    t = imza.get("tur_olcu", {}).get(tur, {})
    return t.get(olcu) or imza["belge_olcu"].get(olcu)


# Net yazımda "fazla sade" kusur sayılmaz: bu ölçülerin yalnız üst sınırı geçerlidir
SADELIK_SERBEST = {"ort_cumle", "ort_derinlik", "ort_mdd", "yan_cumle_orani"}


def denetle(metin, dil, tur=None, kip=None):
    """kip: None = yalnız ritim imzası; 'aciklama' ya da 'talimat' = netlik (STE) denetimi de."""
    imza = json.loads((KOK / "imza" / f"imza_{dil}.json").read_text(encoding="utf-8"))
    coz.AGAC.mkdir(parents=True, exist_ok=True)
    nlp = coz.boru(dil)
    ad = f"_denetim_{os.getpid()}"  # aynı anda çalışan denetimler karışmasın
    cs, ps = coz.belge_cozumle(ad, metin, nlp, dil)
    oz = coz.belge_ozet(ad, dil, metin, cs, ps)
    agac = coz.AGAC / f"{ad}.conllu"
    agac_metni = agac.read_text(encoding="utf-8")
    netlik = net.denetle_netlik(agac_metni, dil, kip) if kip else None
    b_olcu, kopuk = baglam.olc(agac_metni, dil)
    oz.update(b_olcu)
    bulgu = imla.denetle_imla(metin, dil, [c for p in baglam.oku(agac_metni) for c in p])
    agac.unlink(missing_ok=True)
    sonuc, top_a, uyan_a = [], 0, 0
    for k, (a, ad, dus, yuk) in OLCULER.items():
        bant = tur_bandi(imza, tur, k) if tur else imza["belge_olcu"].get(k)
        if not bant or oz.get(k) in ("", None):
            continue
        v = float(oz[k])
        durum = "bantta" if bant["p10"] <= v <= bant["p90"] else "dusuk" if v < bant["p10"] else "yuksek"
        if kip and durum == "dusuk" and k in SADELIK_SERBEST:
            durum = "bantta"
        if kip and durum == "yuksek" and k == "okunabilirlik":  # kolay okunmak hedefin kendisi
            durum = "bantta"
        top_a += a
        uyan_a += a if durum == "bantta" else 0
        sonuc.append({"olcu": k, "ad": ad, "deger": v, "p10": bant["p10"], "medyan": bant["medyan"],
                      "p90": bant["p90"], "durum": durum,
                      "oneri": dus if durum == "dusuk" else yuk if durum == "yuksek" else ""})
    return {"puan": round(100 * uyan_a / (top_a or 1)), "ozet": oz, "olculer": sonuc, "netlik": netlik,
            "kalip": dict(zip(("yogunluk", "bulgular"), kalip.kalip_bul(metin, dil))), "kalip_sinir": kalip.SINIR[dil],
            "kopuk": [{"cumle": n, "metin": y[:110]} for n, y in kopuk], "imla": bulgu}


def yazim_uyarisi(metin, dil):
    """Şapkalı harf teslimi durdurur; cansız özneye insan fiili yalnız uyarıdır (Furkan, 23.12.2026)."""
    if dil != "tr":
        return []
    u = [f"şapkalı harf: {w}" for w in net.sapkasiz(metin)[1]]
    kalip = r"[^.!?\n]*\b(?:harita|uydu|veri|tablo|sayı|kare)\w*\b[^.!?\n]*\b(?:tanımaz|tanımıyor|bakar|konuşur|konuşuyor|buluşur|buluştu|buluşturur)\b[^.!?\n]*"
    return u + [f"muğlak olabilir, işlemi yaz: {m.strip()}" for m in re.findall(kalip, metin, flags=re.I)]


def bagsiz(r):
    talimat = r["netlik"] and r["netlik"]["kip"] == "talimat"  # adım listesinde sözcük dönüşü beklenmez
    return not talimat and r["ozet"]["cumle"] >= BAG_EN_AZ_CUMLE and r["ozet"]["ort_verilen_yeni"] < BAG_SINIRI


def kalipli(r):
    return r["kalip"]["yogunluk"] > r["kalip_sinir"] and sum(b["agirlik"] for b in r["kalip"]["bulgular"]) >= KALIP_EN_AZ


def hukum(r):
    """İki puan da eşiği geçmeli, şapkalı harf kalmamalı."""
    neden = []
    talimat = r["netlik"] and r["netlik"]["kip"] == "talimat"  # kılavuzda ritim aranmaz
    if r["puan"] < HEDEF_IMZA and not talimat:
        neden.append(f"ritim {r['puan']} < {HEDEF_IMZA}")
    if r["netlik"] and r["netlik"]["puan"] < HEDEF_NET:
        neden.append(f"netlik {r['netlik']['puan']} < {HEDEF_NET}")
    if kalipli(r):
        neden.append(f"YZ kalıpları: 1000 kelimede {r['kalip']['yogunluk']}, sınır {r['kalip_sinir']:g}")
    if bagsiz(r):
        neden.append(f"bağlam: cümleler birbirine bağlanmıyor ({r['ozet']['ort_verilen_yeni']} < {BAG_SINIRI})")
    yanlis = sum(b["duzey"] == "kesin" for b in r["imla"])
    if yanlis:
        neden.append(f"imla: {yanlis} kesin yanlış")
    if any(u.startswith("şapkalı") for u in r["yazim"]):
        neden.append("şapkalı harf var")
    return neden


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dosya")
    ap.add_argument("--dil")
    ap.add_argument("--tur")
    ap.add_argument("--kip", choices=["aciklama", "talimat"], default="aciklama", help="netlik sınırı: açıklama ya da talimat")
    ap.add_argument("--netsiz", action="store_true", help="netlik denetimini kapat, yalnız ritim")
    ap.add_argument("--duzelt", action="store_true", help="şapkalı harfleri ve kesin yazım yanlışlarını dosyada düzelt")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    metin = Path(a.dosya).read_text(encoding="utf-8")
    dil = a.dil or ("tr" if re.search(r"[çğışöüÇĞİŞÖÜ]", metin) else "en")
    if a.duzelt:
        ilk = metin
        metin, sapkali = net.sapkasiz(metin) if dil == "tr" else (metin, [])
        metin, yazim = imla.yazim_duzelt(metin, dil)
        if metin != ilk:
            Path(a.dosya).write_text(metin, encoding="utf-8")
            print("düzeltilen:", ", ".join(sapkali + [f"{e} -> {y}" for e, y in yazim]), file=sys.stderr)
    r = denetle(metin, dil, a.tur, None if a.netsiz else a.kip)
    r["yazim"] = yazim_uyarisi(metin, dil)
    r["eksik"] = hukum(r)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    n = r["netlik"]
    print("SONUÇ: " + ("GEÇTİ" if not r["eksik"] else "GEÇMEDİ (" + "; ".join(r["eksik"]) + ")"))
    print(f"İmza uyumu (ritim): {r['puan']}/100, hedef {HEDEF_IMZA}  (dil={dil}, tür={a.tur or 'tümü'})")
    if n:
        print(f"Netlik (STE uyarlaması): {n['puan']}/100, hedef {HEDEF_NET}  (kip={n['kip']}, cümle sınırı {n['sinir']} kelime)")
    print(f"YZ kalıp sözleri: 1000 kelimede {r['kalip']['yogunluk']}, sınır {r['kalip_sinir']:g}")
    if r["ozet"]["kelime"] < 150:
        print(f"Not: metin {r['ozet']['kelime']} kelime. 150 kelimenin altında ritim puanı güvenilmez.")
    print()
    for u in r["yazim"]:
        print(f"!! {u}")
    for b in n["bulgular"] if n else []:
        yer = f"{b['cumle']}. cümle" if b["cumle"] else b["metin"]
        print(f"!! [{b['kural']}] {yer}: {b['metin']}\n     -> {b['oneri']}")
    for b in sorted(r["imla"], key=lambda b: b["duzey"] != "kesin"):
        print(f"{'!!' if b['duzey'] == 'kesin' else ' ?'} [imla] {b['yer'].strip()}\n     -> {b['neden']}")
    for b in r["kalip"]["bulgular"]:
        print(f"{'!!' if kalipli(r) else ' ?'} [YZ kalıbı] {b['metin']}\n     -> {b['ad']}: {b['oneri']}")
    if bagsiz(r):
        for k in r["kopuk"][:8]:
            print(f"!! [bağlam] {k['cumle']}. cümle öncekine bağlanmıyor: {k['metin']}")
    for s in sorted(r["olculer"], key=lambda s: s["durum"] == "bantta"):
        isaret = "  " if s["durum"] == "bantta" else "!!"
        print(f"{isaret} {s['ad']:<32} {s['deger']:>8}  bant {s['p10']}-{s['p90']} (medyan {s['medyan']})")
        if s["oneri"]:
            print(f"     -> {s['oneri']}")


if __name__ == "__main__":
    main()
