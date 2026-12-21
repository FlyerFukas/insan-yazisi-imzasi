"""Aşama 5: İmza dosyalarından okunur rapor (.docx) üret.
Kullanım: python cozumleme/05_rapor.py  -> ciktilar/Insan_Yazisi_Imzasi_Raporu.docx
"""
import json, sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Pt

KOK = Path(__file__).resolve().parent.parent
CIKTI, IMZA = KOK / "ciktilar", KOK / "imza"
sys.path.insert(0, str(Path(__file__).resolve().parent))

HIYERARSI = [("kelime", "belge uzunluğu (kelime)"), ("paragraf", "paragraf sayısı"),
             ("ort_paragraf_cumle", "paragraf başına cümle"), ("sd_paragraf_cumle", "paragraf boyu sapması"),
             ("tek_cumle_paragraf", "tek cümlelik paragraf oranı"), ("ort_cumle", "cümle başına kelime"),
             ("degisim_katsayisi", "cümle uzunluğu değişim katsayısı"), ("c_s", "cümle başına yan cümle"),
             ("mlc", "yan cümle başına kelime"), ("dc_c", "bağımlı yan cümle oranı"),
             ("cn_c", "yan cümle başına karmaşık ad öbeği"), ("ort_derinlik", "ağaç derinliği"),
             ("ort_mdd", "ortalama bağımlılık uzaklığı"), ("ort_verilen_yeni", "verilen-yeni bağı"),
             ("para_ortusme", "paragraflar arası sözcük bağı"), ("mtld", "MTLD sözcük çeşitliliği"),
             ("n_virgul_1000", "virgül / 1000 kelime"), ("s_karsitlik_1000", "karşıtlık bağlacı / 1000"),
             ("ulac_1000", "ulaç / 1000 kelime"), ("ortac_1000", "ortaç / 1000 kelime")]


def tablo(doc, basliklar, satirlar):
    t = doc.add_table(rows=1, cols=len(basliklar))
    t.style = "Light Grid Accent 1"
    for i, b in enumerate(basliklar):
        t.rows[0].cells[i].text = str(b)
    for s in satirlar:
        h = t.add_row().cells
        for i, v in enumerate(s):
            h[i].text = str(v)
    doc.add_paragraph()


def main():
    bel = pd.read_csv(CIKTI / "belgeler_tam.csv")
    imzalar = {d: json.loads((IMZA / f"imza_{d}.json").read_text(encoding="utf-8")) for d in ("tr", "en")}
    doc = Document()
    doc.styles["Normal"].font.size = Pt(10.5)
    doc.add_heading("İnsan Yazısı İmzası: 2000-2010 derleminin söz dizimi, bağlam ve hiyerarşi çözümlemesi", 0)

    doc.add_heading("1. Derlem", 1)
    rows = [(r.dil, r.kaynak, r.tur, r.n, int(r.kelime)) for r in
            bel.groupby(["dil", "kaynak", "tur"]).agg(n=("kimlik", "size"), kelime=("kelime", "sum")).reset_index().itertuples()]
    tablo(doc, ["dil", "kaynak", "tür", "metin", "kelime"], rows)

    doc.add_heading("2. Bağlam ve yapı çözümlemesi nasıl yapıldı", 1)
    for p in [
        "Her metin boş satırlardan paragraflara, Stanza ile cümlelere ve sözcüklere ayrıldı. Her cümle için Universal Dependencies bağımlılık ağacı çıkarıldı (ciktilar/agaclar/*.conllu). Böylece metin beş katmanlı bir hiyerarşi olarak okunur: belge, paragraf, cümle, yan cümle, sözcük.",
        "Söz dizimi katmanı: ağaç derinliği (kökten en uzak sözcüğe adım), ortalama bağımlılık uzaklığı (bir sözcükle bağlı olduğu sözcük arasındaki mesafe), yan cümle türleri (advcl, ccomp, xcomp, acl, relcl), eşgüdüm, edilgen yapı ve kökün cümledeki konumu ölçüldü. L2SCA ölçüleri (Lu 2010) UD ağaçlarına çevrilerek iki dilde aynı tanımla hesaplandı.",
        "Bağlam katmanı: her cümlenin içerik sözcüklerinin (ad, fiil, sıfat lemmaları) bir önceki cümleyle ne kadar örtüştüğü (verilen-yeni bağı), her paragrafın bir öncekiyle örtüşmesi, söylem belirleyicilerinin işlev sınıfına göre (karşıtlık, neden, ekleme, örnek, zaman, açıklama) ve cümle konumuna göre dağılımı ölçüldü. Paragrafın belgedeki yeri (ilk, orta, son) ve cümlenin paragraftaki yeri (ilk, orta, son) her ölçüye etiket olarak eklendi; böylece 'konu cümlesi', 'giriş paragrafı' gibi bağlamsal rollerin sayısal izi çıkar.",
        "Ritim katmanı: cümle uzunluğunun ortalaması, sapması, değişim katsayısı, patlamalılık (Goh ve Barabási 2008) ve ardışık cümleler arasındaki uzunluk geçişleri (kısa/orta/uzun Markov matrisi).",
        "İmza: her ölçünün dil ve tür başına 10., 25., 50., 75., 90. yüzdelikleri. Yeni metin bu banda yerleştirilir; bandın dışındaki ölçüler sapma sayılır.",
    ]:
        doc.add_paragraph(p)

    doc.add_heading("3. Hiyerarşik yapı: dil ve türe göre medyanlar", 1)
    gr = bel.groupby(["dil", "tur"])
    basl = ["ölçü"] + [f"{d}/{t}" for d, t in gr.groups]
    satir = [[ad] + [round(gr.get_group(g)[k].median(), 2) for g in gr.groups] for k, ad in HIYERARSI if k in bel]
    tablo(doc, basl, satir)

    for dil, im in imzalar.items():
        ad = "Türkçe" if dil == "tr" else "İngilizce"
        doc.add_heading(f"4. {ad}: cümle nasıl kuruluyor", 1)
        doc.add_paragraph(f"{im['belge_sayisi']} belge, {im['cumle_sayisi']} cümle, {im['kelime_sayisi']} kelime. "
                          f"Cümle iskeleti çeşitliliği (farklı iskelet / cümle): {im['iskelet_cesitliligi']}.")
        doc.add_heading("En sık cümle iskeletleri (kökün doğrudan öğeleri, sırasıyla)", 2)
        tablo(doc, ["iskelet", "oran"], [(s["iskelet"], s["oran"]) for s in im["cumle_iskeletleri"][:15]])
        doc.add_heading("Cümle uzunluğu dağılımı", 2)
        tablo(doc, ["aralık (kelime)", "cümle"], list(im["cumle_uzunluk_histogram"].items()))
        doc.add_heading("Cümle açılışı (ilk sözcüğün türü)", 2)
        tablo(doc, ["tür", "oran"], list(im["ilk_pos"].items()))
        doc.add_heading("Ritim: ardışık cümle uzunluk geçişleri (K≤10, O≤22, U>22)", 2)
        tablo(doc, ["geçiş", "olasılık"], list(im["ritim_markov"].items()))
        doc.add_heading("Bağlam: konuma göre", 2)
        tablo(doc, ["konum", "medyan cümle uzunluğu (paragraf içi)", "verilen-yeni bağı"],
              [(k, im["cumle_konum_uzunluk"].get(k), im["cumle_konum_verilen_yeni"].get(k)) for k in ("ilk", "orta", "son")])
        tablo(doc, ["paragraf konumu", "medyan paragraf kelime", "medyan cümle uzunluğu"],
              [(k, im["paragraf_konum_kelime"].get(k), im["paragraf_konum_cumle_uzunluk"].get(k)) for k in ("ilk", "orta", "son")])
        doc.add_heading("Söylem belirleyicileri: cümle konumuna göre cümle başı ortalama", 2)
        tablo(doc, ["sınıf", "ilk", "orta", "son"],
              [(k[2:], v.get("ilk"), v.get("orta"), v.get("son")) for k, v in im["soylem_konum"].items()])
        doc.add_heading("Fiil çerçeveleri (fiilin aldığı öğe kümeleri)", 2)
        tablo(doc, ["çerçeve", "oran"], list(im["fiil_cerceveleri"].items())[:12])
        doc.add_heading("Biçimbilim (1000 kelimede)", 2)
        tablo(doc, ["özellik", "sıklık"], list(im["bicimbilim_1000"].items())[:20])
        doc.add_heading("Türler arası üslup uzaklığı (Burrows Delta)", 2)
        doc.add_paragraph(json.dumps(im.get("burrows_delta"), ensure_ascii=False))

    doc.add_heading("5. İmza kuralları (p10-p90 bandı)", 1)
    for dil, im in imzalar.items():
        satir = []
        for k, ad in HIYERARSI:
            b = im["belge_olcu"].get(k)
            if b:
                satir.append((ad, b["p10"], b["medyan"], b["p90"]))
        doc.add_heading("Türkçe" if dil == "tr" else "İngilizce", 2)
        tablo(doc, ["ölçü", "p10", "medyan", "p90"], satir)

    dog = CIKTI / "dogrulama.json"
    if dog.exists():
        doc.add_heading("6. Doğrulama", 1)
        d = json.loads(dog.read_text(encoding="utf-8"))
        tablo(doc, ["metin", "imza uyumu", "bant dışı ölçüler"],
              [(k, v["puan"], ", ".join(v["sapmalar"])) for k, v in d.items()])

    yol = CIKTI / "Insan_Yazisi_Imzasi_Raporu.docx"
    doc.save(yol)
    print(yol)


if __name__ == "__main__":
    main()
