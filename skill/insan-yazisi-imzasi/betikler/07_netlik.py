"""Netlik denetimi: ASD-STE100 (Issue 9) yazım kurallarından uyarlanan ölçülebilir kurallar.

Resmi bir STE denetleyicisi değildir. Standart İngilizce içindir ve yaklaşık 900 kelimelik
kapalı bir sözlük ister. Burada yalnız dilden bağımsız ya da Türkçeye taşınabilen kurallar
ölçülür, sözlük denetlenmez. Kural numaraları standardınkilerdir.

Türkçe kelime sınırı: aynı 1000 cümlenin İngilizce ve Türkçe hali (UD PUD) 18430 ve 14356
kelime, oran 0,779. Bu yüzden 20 -> 16 (talimat), 25 -> 20 (açıklama).
"""
import re

SINIR = {"tr": {"talimat": 16, "aciklama": 20}, "en": {"talimat": 20, "aciklama": 25}}
PARAGRAF_SINIRI = 6
AD_SINIRI = 3
SAPKA = str.maketrans("âîûÂÎÛ", "aiuAİU")

# Kalıp -> yerine ne yazılır. Bu liste bizimdir, standardın sözlüğü değildir.
AGIR = {
    "tr": [
        (r"\bgerçekleştir\w*", "yap- (ya da asıl fiil)"),
        (r"\b\w+[ıiuü]nın yapılması\w*|\bişlemini? (?:yap|uygula|tamamla)\w*", "asıl fiili kullan"),
        (r"\bsağlanma\w*|\w+m[ae]s[ıi]nı? sağla\w*", "asıl fiili kullan: '-mesini sağlar' yerine '-ir'"),
        (r"\bsöz konusu\b", "bu / o"),
        (r"\bakabinde\b|\bmüteakiben\b|\bmüteakip\b", "sonra"),
        (r"\bsuretiyle\b", "-arak"),
        (r"\bhususunda\b|\bnoktasında\b|\bbağlamında\b", "için / konusunda / -de"),
        (r"\btesis et\w*", "kur-"),
        (r"\bicra et\w*|\bifa et\w*", "yap-"),
        (r"\bihtiva e[td]\w*", "içer-"),
        (r"\bhaiz\b", "olan"),
        (r"\boptimize e[td]\w*", "iyileştir-"),
        (r"\bminimize e[td]\w*", "azalt-"),
        (r"\bimplement\w*", "uygula-"),
        (r"\b(?:büyük|kritik|hayati) (?:bir )?önem\w* (?:taşı|sahip|arz)\w*|\bönem arz e[td]\w*", "neden önemli olduğunu yaz"),
        (r"\byer almakta\w*|\bbulunmaktadır\b", "var / asıl fiil"),
    ],
    "en": [
        (r"\butiliz\w*|\bleverag\w*", "use"),
        (r"\bcommenc\w*|\binitiat\w*", "start"),
        (r"\bterminat\w*", "stop / end"),
        (r"\bfacilitat\w*", "help"),
        (r"\bin order to\b", "to"),
        (r"\bprior to\b", "before"),
        (r"\bsubsequent(?:ly)?\b", "then / after"),
        (r"\bdue to the fact that\b", "because"),
        (r"\bin the event that\b", "if"),
        (r"\bcarr(?:y|ies|ied) out\b|\bperform(?:s|ed)? (?:a|an|the)\b", "use the action verb"),
        (r"\bmake (?:a|an) (?:decision|adjustment|change)\b", "decide / adjust / change"),
        (r"\b(?:crucial|pivotal|fundamental) (?:aspect|role|part)\b", "say why it matters"),
    ],
}
# Bileşik fiil: 3.2 ve 3.4
BILESIK = {
    "tr": r"\b\w+(?:mekte|makta)(?:dır|dir|ydı|ydi|lar|ler|yız|yiz)?\b|\b\w+m[ıiuü]ş ol(?:du|acak|mak|an)\w*",
    "en": r"\b(?:has|have|had) (?:\w+ly )?(?:been|\w+ed)\b|\b(?:is|are|was|were|am) (?:\w+ly )?\w{2,}ing\b",
}
# Çözümleyicinin edilgen sandığı, edilgen olmayan fiiller
EDILGEN_DEGIL = r"^(?:uzan|bulun|görün|çekin|sevin|düşün|edin|dayan|kazan|inan|kullan|davran|öğren|taşın|yarar)(?!\w*[ıiuü]l)"
AGIRLIK = {"uzun": 1, "ad": 1, "agir": 1, "bilesik": 1, "talimat": 1, "edilgen": 0.5, "nokta": 0.5}


def agac_oku(metin):
    """CoNLL-U metnini [(cümle metni, sözcükler)] listesine çevirir."""
    out, yazi, soz = [], "", []
    for s in metin.splitlines() + [""]:
        if s.startswith("# text"):
            if soz:
                out.append((yazi, soz))
                soz = []
            yazi = s.split("=", 1)[1].strip()
        elif s and not s.startswith("#"):
            p = s.split("\t")
            if p[0].isdigit():
                soz.append({"id": int(p[0]), "form": p[1], "upos": p[3], "feats": p[5],
                            "head": int(p[6]), "rel": p[7]})
        elif not s and soz:
            out.append((yazi, soz))
            soz = []
    return out


def kelime_say(cumle):
    """8.5 ve 8.6: parantez içi, tırnak içi ve 'sayı + birim' tek kelime sayılır."""
    c = re.sub(r"\([^)]*\)", " P ", cumle)
    c = re.sub(r'"[^"]*"|“[^”]*”', " T ", c)
    c = re.sub(r"\b\d[\d.,]*\s*(?:%|km|m|cm|mm|kg|g|TL|°C|MB|GB|sn|dk|ms)\b", " S ", c)
    return len([w for w in c.split() if re.search(r"\w", w)])


def ad_yigini(soz):
    """2.1: art arda gelen cins adlar. Özel ad zinciri (kurum adı) sayılmaz.
    Türkçede -de, -e, -i, -den eki öbeği kapatır: 'okul çıkışında arkadaşlarımın çantaları' yığın değildir."""
    en, z = [], []
    for w in soz + [{"upos": "X", "form": "", "feats": ""}]:
        if w["upos"] == "NOUN":
            z.append(w["form"])
            if not re.search(r"Case=(?!Nom|Gen)", w["feats"]):
                continue
        if len(z) > len(en):
            en = z
        z = []
    return en if len(en) > AD_SINIRI else []


def denetle_netlik(agac, dil, kip="aciklama"):
    sinir = SINIR[dil][kip]
    cumleler = agac_oku(agac)
    bulgu, ceza = [], 0.0
    uz = []

    def ekle(tur, kural, no, metin, oneri):
        bulgu.append({"tur": tur, "kural": kural, "cumle": no, "metin": metin[:110], "oneri": oneri})

    for no, (c, soz) in enumerate(cumleler, 1):
        once = len(bulgu)
        n = kelime_say(c)
        uz.append(n)
        if n > sinir:
            ekle("uzun", "5.1" if kip == "talimat" else "6.3", no, c, f"{n} kelime, sınır {sinir}. İkiye böl.")
        y = ad_yigini(soz)
        if y:
            ekle("ad", "2.1", no, " ".join(y), "3'ten çok ad üst üste. Araya fiil ya da ek koy.")
        for kalip, yerine in AGIR[dil]:
            for m in re.finditer(kalip, c, flags=re.I):
                ekle("agir", "1.9 / 3.7", no, m[0], f"yerine: {yerine}")
        for m in re.finditer(BILESIK[dil], c, flags=re.I):
            ekle("bilesik", "3.2 / 3.4", no, m[0], "yalın zaman kullan: -ir, -di, -ecek" if dil == "tr" else "use simple present, past or future")
        if ";" in c:
            ekle("nokta", "8.1", no, c, "noktalı virgül yerine nokta koy")
        # 3.6: yalnız çekimli edilgen; ortaç ve ad-fiildeki edilgen sayılmaz
        for w in soz:
            if "Voice=Pass" in w["feats"] and w["upos"] == "VERB" and w["rel"] in ("root", "conj") and \
                    not re.match(EDILGEN_DEGIL, w["form"], re.I) and \
                    not re.search(r"VerbForm=(?:Vnoun|Conv|Inf)", w["feats"]) and (dil == "en" or "VerbForm=Part" not in w["feats"]):
                ekle("edilgen", "3.6", no, w["form"], "işi kim yapıyorsa özne yap; bilinmiyorsa kalabilir")
                break
        if kip == "talimat":
            emir = [w["form"] for w in soz if "Mood=Imp" in w["feats"]]
            if len(emir) > 1:
                ekle("talimat", "5.2", no, ", ".join(emir), "her cümlede tek talimat")
            if dil == "en" and re.search(r"\w+ .*\b(?:if|when)\b", c) and not re.match(r"(?:if|when)\b", c, re.I):
                ekle("talimat", "5.4", no, c, "koşulu başa al")
        turler = {b["tur"] for b in bulgu[once:]}
        ceza += min(1, sum(AGIRLIK[t] for t in turler))

    # 6.6: paragraf
    paragraf = re.split(r"# paragraf = \d+\n", agac)[1:]
    for i, p in enumerate(paragraf, 1):
        k = len(agac_oku(p))
        if k > PARAGRAF_SINIRI:
            ekle("paragraf", "6.6", 0, f"{i}. paragraf", f"{k} cümle, sınır {PARAGRAF_SINIRI}. Konuya göre böl.")
            ceza += 1
    # Standartta yok, bizim ek: kısalık robotlaşmasın
    dizi = 0
    for no, n in enumerate(uz, 1):
        dizi = dizi + 1 if n <= 6 else 0
        if dizi == 4 and kip == "aciklama":  # talimatta kısa adım doğaldır
            ekle("kesik", "insani", no, cumleler[no - 1][0], "4 kısa cümle üst üste: ikisini bağla")
            ceza += 1
    puan = max(0, round(100 * (1 - ceza / (len(cumleler) or 1))))
    return {"puan": puan, "kip": kip, "sinir": sinir, "cumle": len(cumleler), "bulgular": bulgu}


def sapkasiz(metin):
    """Şapkalı harfleri düzeltir: (yeni metin, değişen kelimeler)."""
    kel = list(dict.fromkeys(re.findall(r"\w*[âîûÂÎÛ]\w*", metin)))
    return metin.translate(SAPKA), kel
