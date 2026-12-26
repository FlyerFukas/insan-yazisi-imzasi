"""Aşama 6: İmzayı doğrula.

1) Birini dışarıda bırak: her insan metni, kendisi çıkarılmış derlemin p10-p90 bandına göre
   puanlanır -> insan puan dağılımı (yeni bir insan metni ortalama kaç alır?).
2) ornekler/*.txt (YZ tarzı metinler) aynı ölçekle puanlanır.
Çıktı: ciktilar/dogrulama.json
"""
import importlib, json, sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
den = importlib.import_module("04_denetle")
KOK = Path(__file__).resolve().parent.parent


def puanla(satir, havuz, net=False):
    top = uy = 0
    sapma = []
    for k, (a, ad, *_r) in den.OLCULER.items():
        if k not in havuz or pd.isna(satir.get(k)):
            continue
        s = pd.to_numeric(havuz[k], errors="coerce").dropna()
        p10, p90 = s.quantile(.1), s.quantile(.9)
        top += a
        v = float(satir[k])
        serbest = net and (v < p10 and k in den.SADELIK_SERBEST or v > p90 and k == "okunabilirlik")
        if p10 <= v <= p90 or serbest:
            uy += a
        else:
            sapma.append(k)
    return round(100 * uy / (top or 1)), sapma


def main():
    bel = pd.read_csv(KOK / "ciktilar" / "belgeler_tam.csv")
    sonuc = {}
    genel = bel[bel.kaynak != "dilbilim"]
    kumeler = {(d, "", net): b for net in (False, True) for d, b in genel.groupby("dil")}
    kumeler |= {(d, "akademik", True): b for d, b in bel[bel.tur == "akademik"].groupby("dil")}
    for (dil, tur, net), b in kumeler.items():
        puanlar = [puanla(r, b.drop(i), net)[0] for i, r in b.iterrows()]
        s = pd.Series(puanlar)
        sonuc[f"insan_{dil}_{tur or 'genel'}_{'net' if net else 'netsiz'}"] = {
            "puan": int(s.median()), "sapmalar": [f"p10={int(s.quantile(.1))}", f"p25={int(s.quantile(.25))}",
                                                  f"ort={s.mean():.1f}", f"n={len(s)}"]}
    for f in sorted((KOK / "ornekler").glob("*.txt")):
        dil = "en" if "_en" in f.stem else "tr"
        r = den.denetle(f.read_text(encoding="utf-8"), dil)
        sonuc[f.stem] = {"puan": r["puan"], "sapmalar": [s["olcu"] for s in r["olculer"] if s["durum"] != "bantta"]}
    (KOK / "ciktilar" / "dogrulama.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in sonuc.items():
        print(f"{k:<40} {v['puan']:>4}  {', '.join(v['sapmalar'])}")


if __name__ == "__main__":
    main()
