"""Aşama 12: İnsan ve YZ metinlerini aynı ölçülerle karşılaştır.

YZ metinleri 10_yz_uret.py ile insan metinlerinin başlıklarından üretilir. Her ölçü için ayırma gücü (AUC)
hesaplanır: 0,5 = hiç ayırmıyor, 1 = tam ayırıyor. Yalnız her modelde aynı yöne sapan ölçü "ayırt ediyor" sayılır.
  python cozumleme/12_karsilastir.py --parca 0/4   (çözümle; sonra --rapor)
Çıktı: ciktilar/yz_olcu.csv (metin başına), ciktilar/yz_karsilastirma.csv (ölçü başına)
"""
import argparse, csv, importlib, sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
KOK = Path(__file__).resolve().parent.parent
YZ, CIKTI = KOK / "derlem" / "yz", KOK / "ciktilar"
den = importlib.import_module("04_denetle")
kalip = importlib.import_module("11_kalip")


def cozumle(k, n):
    """Yeni YZ metinlerini çözümler; insan ölçüleri hazır tablodan gelir."""
    import torch
    torch.set_num_threads(2)
    bag = importlib.import_module("08_baglam")
    yol = CIKTI / f"yz_olcu_{k}.csv"
    eski = CIKTI / "yz_olcu.csv"
    var = set(pd.read_csv(eski).kimlik) if eski.exists() else set()
    satir = []
    for s in list(csv.DictReader(open(YZ / "yz_katalog.csv", encoding="utf-8")))[k::n]:
        if s["kimlik"] in var:
            continue
        metin = (YZ / f"{s['kimlik']}.txt").read_text(encoding="utf-8")
        dil, ad = s["dil"], f"_yz_{k}"
        nlp = den.coz.boru(dil)
        cs, ps = den.coz.belge_cozumle(ad, metin, nlp, dil)
        oz = den.coz.belge_ozet(ad, dil, metin, cs, ps)
        agac = den.coz.AGAC / f"{ad}.conllu"
        a = agac.read_text(encoding="utf-8")
        agac.unlink()
        oz.update(bag.olc(a, dil)[0])
        oz["netlik"] = den.net.denetle_netlik(a, dil)["puan"]
        satir.append({**oz, "kimlik": s["kimlik"], "insan_kimlik": s["insan_kimlik"], "model": s["model"], "dil": dil, "tur": s["tur"]})
    pd.DataFrame(satir).to_csv(yol, index=False)


def auc(yz, insan):
    yz, insan = yz.dropna(), insan.dropna()
    if not len(yz) or not len(insan):
        return None
    r = pd.concat([yz, insan]).rank()
    return round((r[: len(yz)].sum() - len(yz) * (len(yz) + 1) / 2) / (len(yz) * len(insan)), 3)


def rapor():
    par = [p for p in CIKTI.glob("yz_olcu_*.csv") if p.stat().st_size > 5]
    if par:
        hep = [pd.read_csv(p) for p in par] + ([pd.read_csv(CIKTI / "yz_olcu.csv")] if (CIKTI / "yz_olcu.csv").exists() else [])
        pd.concat(hep).sort_values("kimlik").to_csv(CIKTI / "yz_olcu.csv", index=False)
    for p in CIKTI.glob("yz_olcu_*.csv"):
        p.unlink()
    yz = pd.read_csv(CIKTI / "yz_olcu.csv")
    ins = pd.read_csv(CIKTI / "belgeler_tam.csv")
    ins = ins[ins.kimlik.isin(yz.insan_kimlik)].copy()
    oku = lambda k, d: d.joinpath(f"{k}.txt").read_text(encoding="utf-8")
    ins["kalip"] = [kalip.kalip_bul(oku(k, KOK / "derlem" / "metin"), d)[0] for k, d in zip(ins.kimlik, ins.dil)]
    yz["kalip"] = [kalip.kalip_bul(oku(k, YZ), d)[0] for k, d in zip(yz.kimlik, yz.dil)]
    out = []
    for dil in ("tr", "en"):
        i, y = ins[ins.dil == dil], yz[yz.dil == dil]
        for k in [k for k in y.columns if k in i.columns and pd.api.types.is_numeric_dtype(y[k]) and k not in ("cumle", "kelime", "paragraf")]:
            a = {m: auc(g[k], i[k]) for m, g in y.groupby("model")}
            v = [x for x in a.values() if x is not None]
            if v:
                out.append({"dil": dil, "olcu": k, "insan_medyan": round(i[k].median(), 3), "yz_medyan": round(y[k].median(), 3),
                            **{f"auc_{m}": x for m, x in a.items()},
                            "ayirt": round(max(min(v), 1 - max(v)), 3) if min(v) > .5 or max(v) < .5 else 0.5})
    t = pd.DataFrame(out).sort_values(["dil", "ayirt"], ascending=[False, False])
    t.to_csv(CIKTI / "yz_karsilastirma.csv", index=False)
    for dil in ("tr", "en"):
        print(t[t.dil == dil].head(18).to_string(index=False))
    print(yz.groupby(["dil", "model"]).size().to_dict(), "insan", ins.groupby("dil").size().to_dict())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--parca")
    ap.add_argument("--rapor", action="store_true")
    a = ap.parse_args()
    if a.parca:
        cozumle(*map(int, a.parca.split("/")))
    if a.rapor or not a.parca:
        rapor()
