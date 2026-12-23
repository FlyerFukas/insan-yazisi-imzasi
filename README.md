# İnsan Yazısı İmzası

2000-2010 arasında yazılmış, yapay zeka öncesi döneme ait 115 insan yazımı metinden
söz dizimi, bağlam ve hiyerarşik yapı imzası çıkaran, sonra yeni bir metni bu imzaya
göre denetleyen araç seti.

Amaç: "insan yazısı nasıl kurulur" sorusunu sezgiyle değil ölçüyle cevaplamak. Metni
belge, paragraf, cümle, yan cümle ve sözcük katmanlarına ayırıp her katmanda insanların
gerçekte ne yaptığını sayıyoruz; yeni metin bu bandın dışına düştüğünde ne yapılacağını
söylüyoruz.

## Derlem

| Dil | Kaynak | Tür | Metin | Yıl |
|---|---|---|---|---|
| TR | Bianet | haber | 49 | 2001-2010 |
| TR | Bianet (konuk yazar) | köşe | 13 | 2001-2010 |
| EN | BBC News arşivi | haber | 15 | 2002-2005 |
| EN | Paul Graham | deneme | 16 | 2005-2010 |
| EN | Joel Spolsky | deneme | 10 | 2001-2008 |
| EN | PLOS ONE | akademik | 12 | 2008-2009 |

Künye (kaynak URL, yazar, tarih, tür): `derlem/katalog.csv`. Bianet, BBC, Paul Graham ve
Joel Spolsky metinlerinin telif hakkı sahiplerine aittir; bu yüzden tam metinleri ve cümleyi
aynen içeren `.conllu` ağaçları depoda **yoktur**. Depoda yalnız CC-BY lisanslı PLOS ONE
metinleri ve bütün metinlerin sayısal ölçüleri (`ciktilar/*.csv`, `imza/*.json`) bulunur.
Derlemi yerelde aynen geri kurmak için:

```
.venv\Scripts\python cozumleme\01_topla.py        # sayfaları künyedeki URL'lerden indirir
.venv\Scripts\python cozumleme\01c_hamdan_kur.py  # ham sayfadan düz metni çıkarır
.venv\Scripts\python cozumleme\01b_temizle.py     # temizler
```

## Aşamalar

```
cozumleme/01_topla.py      derlemi indir (Bianet, Paul Graham, Joel, BBC, PLOS API)
cozumleme/01b_temizle.py   kazıma artıklarını temizle, türleri düzelt
cozumleme/01c_hamdan_kur.py düz metni internete gitmeden ham sayfadan yeniden kur
cozumleme/02_cozumle.py    Stanza bağımlılık çözümlemesi; cümle/paragraf/belge ölçüleri
cozumleme/03_imza.py       dağılımlar, cümle iskeletleri, ritim, biçimbilim -> imza/imza_<dil>.json
cozumleme/04_denetle.py    yeni metni imzaya göre denetle
cozumleme/07_netlik.py     ASD-STE100'den uyarlanan netlik kuralları (04 bunu çağırır)
cozumleme/05_rapor.py      Word raporu
cozumleme/06_dogrula.py    birini dışarıda bırak doğrulaması
```

Kurulum (Python 3.11):

```
py -V:Astral\CPython3.11.15 -m venv .venv
.venv\Scripts\python -m pip install requests beautifulsoup4 trafilatura lxml pandas stanza textstat lexicalrichness
.venv\Scripts\python -c "import stanza; stanza.download('tr'); stanza.download('en')"
```

Denetim:

```
.venv\Scripts\python cozumleme\04_denetle.py metnim.txt --tur kose
```

## Kullanılan ve incelenen açık kaynak repolar (`araclar/`, depoya girmez)

| Repo | Ne için |
|---|---|
| stanfordnlp/stanza | TR ve EN bağımlılık çözümlemesi (ana çözümleyici) |
| explosion/spaCy | EN ağaç karşılaştırması |
| tanloong/neosca | L2SCA söz dizimi karmaşıklığı tanımları (UD karşılığı yazıldı) |
| fastdatascience/faststylometry | Burrows Delta (türler arası üslup uzaklığı) |
| computationalstylistics/stylo | üslupbilim yöntemleri başvurusu |
| evllabs/JGAAP | yazar tanıma özellik kümeleri başvurusu |
| jpotts18/stylometry | üslup özellikleri başvurusu |
| textstat/textstat | EN okunabilirlik |
| LSYS/LexicalRichness | MTLD, TTR |
| HLasse/TextDescriptives | tutarlılık ve bağımlılık uzaklığı tanımları |
| obulat/zeyrek, ahmetaa/zemberek-nlp | Türkçe biçimbilim |
| HendrikStrobelt/detecting-fake-text | GLTR: insan/makine sözcük olasılığı imzası |
| EducationalTestingService/rstfinder | retorik yapı (RST) hiyerarşisi başvurusu |

## İlk sonuçlar (21 Aralık 2026)

- 115 belge, 7.764 cümle. Ağaçlar `ciktilar/agaclar/*.conllu`, ölçüler `ciktilar/belgeler_tam.csv`,
  imza `imza/imza_tr.json`, `imza/imza_en.json`, rapor `ciktilar/Insan_Yazisi_Imzasi_Raporu.docx`.
- Doğrulama (birini dışarıda bırak): insan metinleri medyan 80-81 / 100, alt %10 sınırı 57.
  YZ tarzı örnekler: TR 49, EN 40.
- En ayırt edici ölçüler: cümle uzunluğu değişim katsayısı, ardışık cümle farkı, patlamalılık,
  verilen-yeni bağı, ekleme bağlacı sıklığı.
- İngilizcede tür imzası güçlü (Burrows Delta ile tür ayırma %94): akademik, deneme ve haber
  ayrı bantlarla denetlenmeli (`--tur`). Türkçede haber ve köşe ayrılmıyor (%24).

## Bilinen sınırlar

- Türkçe derlemin tamamı Bianet (haber ve konuk köşe yazısı). Türkçe deneme, akademik metin ve
  dergi yazısı yok; Türkçe bantlar haber üslubuna kayık (ör. tek cümlelik paragraf oranı).
- Doğrulamada yalnız 2 YZ tarzı örnek var ve onları da bu çalışmada biz yazdık; puan ayrımı
  umut verici ama kanıt sayılmaz. Gerçek model çıktılarından bir test kümesi gerekli.
- Söylem belirleyici sayımı sözcük listesine dayanıyor; anlam ayrımı yapmıyor.

## Skill

`skill/insan-yazisi-imzasi/` kurulu kopyanın aynısıdır (`~/.claude/skills/insan-yazisi-imzasi/`).
Denetim: `denetle.cmd metin.txt --tur kose`. Uçtan uca deneme: `ornekler/yz_tarzi_tr.txt` köşe
bandına göre 37 aldı; skill kurallarıyla yeniden yazılmış hali
(`ornekler/yz_tarzi_tr_yeniden_yazilmis.txt`) 74 aldı.
İmza güncellenirse `imza/*.json`'u hem `skill/` hem kurulu kopyaya kopyala.

## Netlik katmanı (ASD-STE100 uyarlaması, 23 Aralık 2026)

Ritim puanının yanına ikinci bir puan eklendi: metin tek okumada anlaşılıyor mu? Kurallar ASD-STE100
Issue 9'dan uyarlandı. Araç cümle sınırını, ad yığınını, edilgeni, bileşik zamanı, ağır kalıbı, noktalı
virgülü ve paragraf boyunu ölçer. Şapkalı harf varsa metin geçmez, `--duzelt` harfleri düzeltir.

| Metin | Ritim (hedef 74) | Netlik (hedef 85) |
|---|---|---|
| `ornekler/net_once_tr.txt` | 54 | 8 |
| `ornekler/net_sonra_tr.txt` (aynı içerik) | 83 | 100 |

- Türkçe sınır 16 ve 20 kelime. Aynı 1000 cümlenin iki dildeki boyundan hesaplandı (UD PUD, oran 0,779).
- Resmi STE denetimi değildir. Standardın sözlüğü denetlenmez ve metni burada paylaşılmaz.
- Örneklerin ikisini de bu çalışmada biz yazdık, bağımsız bir sınama değildir.
- Kaynaklar (15 makale, 20 yazı): `skill/insan-yazisi-imzasi/KAYNAKLAR-STE100.txt`
