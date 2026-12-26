"""Aşama 3: Çözümleme çıktılarından insan yazısı imzasını çıkar.

- Belge düzeyi ölçülerin dağılımı (p10/p25/medyan/p75/p90) dil ve tür başına.
- Cümle iskeletleri: kökün doğrudan bağımlılarının sırası (ör. "nsubj obl obj ROOT").
- Biçimbilim (CoNLL-U FEATS): ulaç (Conv), ortaç (Part), kip, kanıtsallık, zaman.
- Konuma göre yapı: paragraf ilk/orta/son cümle uzunluğu, söylem belirleyicinin yeri.
- Uzunluk ritmi: ardışık cümle uzunluk geçişleri (kısa/orta/uzun Markov matrisi).
- İşlev sözcüğü sıklıkları (Burrows Delta için ilk 150).
Çıktı: imza/imza_<dil>.json
"""
import importlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
baglam = importlib.import_module("08_baglam")

KOK = Path(__file__).resolve().parent.parent
CIKTI, IMZA, METIN = KOK / "ciktilar", KOK / "imza", KOK / "derlem" / "metin"
KATALOG = KOK / "derlem" / "katalog.csv"


def dilim(s):
    s = pd.to_numeric(s, errors="coerce").dropna()
    if s.empty:
        return None
    q = s.quantile([.1, .25, .5, .75, .9])
    return {"p10": round(q[.1], 3), "p25": round(q[.25], 3), "medyan": round(q[.5], 3),
            "p75": round(q[.75], 3), "p90": round(q[.9], 3),
            "ort": round(s.mean(), 3), "sd": round(s.std(ddof=0), 3)}


def conllu_oku(yol):
    cumle = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if not satir.strip():
            if cumle:
                yield cumle
            cumle = []
        elif satir.startswith("# text") or satir.startswith("# paragraf"):
            if cumle:  # paragraf sınırında boş satır olmayabilir
                yield cumle
            cumle = []
        elif not satir.startswith("#"):
            p = satir.split("\t")
            if "-" in p[0] or "." in p[0]:
                continue
            cumle.append({"id": int(p[0]), "form": p[1], "lemma": p[2], "upos": p[3],
                          "feats": p[5], "head": int(p[6]), "deprel": p[7]})
    if cumle:
        yield cumle


def iskelet(c):
    kok = next((w for w in c if w["head"] == 0), None)
    if not kok:
        return ""
    cocuk = [w for w in c if w["head"] == kok["id"] and w["upos"] != "PUNCT"]
    sira = sorted(cocuk + [kok], key=lambda w: w["id"])
    return " ".join("ROOT" if w is kok else w["deprel"].split(":")[0] for w in sira)


def uzunluk_sinif(n):
    return "K" if n <= 10 else "O" if n <= 22 else "U"


BAGIMLI = {"advcl", "ccomp", "acl", "acl:relcl", "csubj", "csubj:pass"}
YUKLEM = {"VERB", "AUX"}


def karmasiklik(yol):
    """L2SCA (Lu 2010) ölçülerinin UD karşılığı; dilden bağımsız.
    Yan cümle = kök + bağımlı yan cümleler + xcomp + yüklem eşgüdümü (conj, VERB)."""
    S = W = C = DC = CP = CN = CONV = PART = 0
    for cu in conllu_oku(yol):
        S += 1
        idx = {w["id"]: w for w in cu}
        W += sum(w["upos"] != "PUNCT" for w in cu)
        for w in cu:
            r = w["deprel"]
            if w["head"] == 0 or r in BAGIMLI or r == "xcomp" or (r == "conj" and w["upos"] in YUKLEM):
                C += 1
            if r in BAGIMLI:
                DC += 1
            if r == "conj" and w["upos"] not in YUKLEM:
                CP += 1
            if w["upos"] in ("NOUN", "PROPN") and any(x["head"] == w["id"] and x["deprel"] in ("amod", "nmod", "nmod:poss", "acl", "acl:relcl", "compound") for x in cu):
                CN += 1
            if "VerbForm=Conv" in w["feats"]:
                CONV += 1
            if "VerbForm=Part" in w["feats"]:
                PART += 1
    C = C or 1
    return {"mlc": round(W / C, 3), "c_s": round(C / S, 3), "dc_c": round(DC / C, 3),
            "cp_c": round(CP / C, 3), "cn_c": round(CN / C, 3),
            "ulac_1000": round(1000 * CONV / W, 2), "ortac_1000": round(1000 * PART / W, 2)}


def burrows(bel, dil):
    """Türler arası Burrows Delta (faststylometry kaynak kodu, araclar/ altından)."""
    sys.path.insert(0, str(KOK / "araclar" / "fastdatascience_faststylometry" / "src"))
    try:
        from faststylometry import Corpus, calculate_burrows_delta
    except Exception as e:
        return {"hata": str(e)}
    tren, test = Corpus(), Corpus()
    for i, s in enumerate(bel.itertuples()):
        metin = (METIN / f"{s.kimlik}.txt").read_text(encoding="utf-8")
        (tren if i % 3 else test).add_book(s.tur, s.kimlik, metin)
    tok = lambda t: re.findall(r"\w+", t.lower())
    tren.tokenise(tok)
    test.tokenise(tok)
    d = calculate_burrows_delta(tren, test, vocab_size=100)
    # satır: aday tür, sütun: "gerçek tür - kimlik"; her test metni en yakın türe atanır
    tahmin = d.idxmin(axis=0)
    dogru = sum(k.split(" - ")[0] == v for k, v in tahmin.items())
    matris = {}
    for k in d.columns:
        g = k.split(" - ")[0]
        for aday in d.index:
            matris.setdefault(g, {}).setdefault(aday, []).append(float(d.at[aday, k]))
    return {"tur_ayirma_dogrulugu": round(dogru / len(tahmin), 3), "test_n": int(len(tahmin)),
            "delta_gercek_tur_x_aday": {g: {a: round(sum(v) / len(v), 3) for a, v in r.items()} for g, r in matris.items()},
            "aciklama": "küçük delta = üslupça yakın; köşegen küçükse türler işlev sözcüklerinden ayrılabiliyor"}


def main():
    IMZA.mkdir(exist_ok=True)
    kat = pd.read_csv(KATALOG)
    bel = pd.read_csv(CIKTI / "belgeler.csv").merge(kat[["kimlik", "kaynak", "tur", "yil"]], on="kimlik")
    km = pd.DataFrame([{"kimlik": k, **karmasiklik(CIKTI / "agaclar" / f"{k}.conllu"),
                        **baglam.olc((CIKTI / "agaclar" / f"{k}.conllu").read_text(encoding="utf-8"), k[:2])[0]} for k in bel.kimlik])
    bel = bel.merge(km, on="kimlik")
    bel.to_csv(CIKTI / "belgeler_tam.csv", index=False)
    cum = pd.read_csv(CIKTI / "cumleler.csv")
    cum = cum.merge(kat[["kimlik", "tur"]], on="kimlik")
    sayisal = [c for c in bel.columns if c not in ("kimlik", "dil", "kaynak", "tur", "yil")]

    for dil, hepsi in bel.groupby("dil"):
        # Dil makaleleri yalnız "akademik" bandına girer; genel bant haber, köşe, deneme dengesini korur
        b = hepsi[hepsi.kaynak != "dilbilim"]
        c = cum[(cum.dil == dil) & cum.kimlik.isin(b.kimlik)]
        imza = {"dil": dil, "belge_sayisi": int(len(b)), "cumle_sayisi": int(len(c)),
                "kelime_sayisi": int(b.kelime.sum()),
                "dil_makalesi": int(len(hepsi) - len(b)),
                "kaynaklar": b.kaynak.value_counts().to_dict(),
                "yillar": {int(k): int(v) for k, v in b.yil.value_counts().sort_index().items()},
                "belge_olcu": {k: dilim(b[k]) for k in sayisal},
                "tur_olcu": {}}
        for tur, bt in hepsi.groupby("tur"):
            imza["tur_olcu"][tur] = {"n": int(len(bt)), **{k: dilim(bt[k]) for k in
                                     ["ort_cumle", "sd_cumle", "degisim_katsayisi", "patlamalilik",
                                      "ort_derinlik", "ort_mdd", "yan_cumle_orani", "ort_edilgen",
                                      "ort_paragraf_cumle", "tek_cumle_paragraf", "mtld",
                                      "okunabilirlik", "n_virgul_1000", "s_karsitlik_1000", "mlc", "c_s", "dc_c", "cn_c", "ulac_1000", "ortac_1000",
                                      "b_kopuk_oran", "b_ozne_yineleme", "b_eylem_cumle"]}}
        # Cümle düzeyi dağılımlar
        imza["cumle_uzunluk"] = dilim(c.uzunluk)
        imza["cumle_uzunluk_histogram"] = {str(k): int(v) for k, v in
                                            pd.cut(c.uzunluk, [0, 5, 10, 15, 20, 25, 30, 40, 60, 500]).value_counts().sort_index().items()}
        imza["ilk_pos"] = (c.ilk_pos.value_counts(normalize=True).round(3).head(10)).to_dict()
        imza["kok_pos"] = (c.kok_pos.value_counts(normalize=True).round(3).head(8)).to_dict()
        imza["ilk_sozcuk"] = (c.ilk_sozcuk.value_counts(normalize=True).round(4).head(40)).to_dict()
        imza["kok_konum"] = dilim(c.kok_konum)
        # Konuma göre (bağlam/hiyerarşi)
        imza["paragraf_konum_cumle_uzunluk"] = c.groupby("para_konum").uzunluk.median().to_dict()
        imza["cumle_konum_uzunluk"] = c.groupby("cumle_konum").uzunluk.median().to_dict()
        imza["cumle_konum_verilen_yeni"] = c.groupby("cumle_konum").verilen_yeni.mean().round(3).to_dict()
        s_kol = [k for k in c.columns if k.startswith("s_")]
        imza["soylem_konum"] = {k: c.groupby("cumle_konum")[k].mean().round(3).to_dict() for k in s_kol}
        par = pd.read_csv(CIKTI / "paragraflar.csv")
        par = par[par.kimlik.isin(b.kimlik)]
        imza["paragraf_cumle_sayisi"] = {str(k): int(v) for k, v in par.cumle_sayisi.value_counts().sort_index().head(15).items()}
        imza["paragraf_konum_kelime"] = par.groupby("konum").kelime.median().to_dict()

        # Ritim: ardışık uzunluk sınıfı geçişleri (Markov)
        gecis = Counter()
        for _, g in c.groupby(["kimlik", "paragraf"]):
            s = [uzunluk_sinif(n) for n in g.uzunluk]
            gecis.update(a + b for a, b in zip(s, s[1:]))
        topl = defaultdict(int)
        for k, v in gecis.items():
            topl[k[0]] += v
        imza["ritim_markov"] = {k: round(v / topl[k[0]], 3) for k, v in sorted(gecis.items())}

        # CoNLL-U: iskelet, bağımlılık ilişkileri, biçimbilim
        isk, rel, feat, cerceve = Counter(), Counter(), Counter(), Counter()
        n_kel = 0
        for f in (CIKTI / "agaclar" / f"{k}.conllu" for k in sorted(b.kimlik)):
            for cu in conllu_oku(f):
                isk[iskelet(cu)] += 1
                for w in cu:
                    if w["upos"] == "PUNCT":
                        continue
                    n_kel += 1
                    rel[w["deprel"]] += 1
                    for fe in w["feats"].split("|"):
                        if fe.split("=")[0] in ("VerbForm", "Mood", "Evident", "Tense", "Voice", "Aspect", "Person", "Polarity", "Case"):
                            feat[fe] += 1
                    if w["upos"] == "VERB":
                        ad = [x["deprel"].split(":")[0] for x in cu if x["head"] == w["id"] and x["deprel"] in
                              ("nsubj", "obj", "iobj", "obl", "advmod", "advcl", "ccomp", "xcomp", "nsubj:pass", "aux", "aux:pass")]
                        cerceve[" ".join(sorted(set(ad))) or "-"] += 1
        toplam_c = sum(isk.values()) or 1
        imza["cumle_iskeletleri"] = [{"iskelet": k, "oran": round(v / toplam_c, 4)} for k, v in isk.most_common(40)]
        imza["iskelet_cesitliligi"] = round(len(isk) / toplam_c, 3)
        imza["bagimlilik_1000"] = {k: round(1000 * v / n_kel, 2) for k, v in rel.most_common(35)}
        imza["bicimbilim_1000"] = {k: round(1000 * v / n_kel, 2) for k, v in feat.most_common(45)}
        imza["fiil_cerceveleri"] = {k: round(v / (sum(cerceve.values()) or 1), 4) for k, v in cerceve.most_common(25)}

        # İşlev sözcükleri (Burrows Delta)
        sayac, topk = Counter(), 0
        for f in (METIN / f"{k}.txt" for k in sorted(b.kimlik)):
            s = re.findall(r"\w+", f.read_text(encoding="utf-8").lower())
            sayac.update(s)
            topk += len(s)
        imza["islev_sozcukleri"] = {w: round(1000 * v / topk, 3) for w, v in sayac.most_common(150)}

        imza["burrows_delta"] = burrows(b, dil)
        imza["karmasiklik_aciklama"] = "mlc: yan cümle başına kelime, c_s: cümle başına yan cümle, dc_c: bağımlı yan cümle oranı, cp_c: eş öbek, cn_c: karmaşık ad öbeği (L2SCA, Lu 2010, UD karşılığı)"
        (IMZA / f"imza_{dil}.json").write_text(json.dumps(imza, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"imza_{dil}.json: {len(b)} belge, {len(c)} cümle, {len(isk)} iskelet türü")


if __name__ == "__main__":
    main()
