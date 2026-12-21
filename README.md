# İnsan Yazısı İmzası

2000-2010 arasında yazılmış, yapay zekâ öncesi döneme ait 115 insan yazımı metinden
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

Künye: `derlem/katalog.csv`. Düz metin: `derlem/metin/`. Temizlik öncesi metin:
`derlem/metin_ozgun/`. Ham HTML depoya girmez (`derlem/ham/`, yerel). Metinlerin telif
hakkı sahiplerine aittir; burada yalnız ölçüm amacıyla yerel olarak tutulur. Yalnız PLOS
ONE metinleri CC-BY lisanslıdır. Depoyu herkese açmadan önce `derlem/metin*`
klasörlerini `.gitignore`'a ekleyin, katalog ve ölçüler yeterlidir.

## Aşamalar

```
cozumleme/01_topla.py      derlemi indir (Bianet, Paul Graham, Joel, BBC, PLOS API)
cozumleme/01b_temizle.py   kazıma artıklarını temizle, türleri düzelt
cozumleme/02_cozumle.py    Stanza bağımlılık çözümlemesi; cümle/paragraf/belge ölçüleri
cozumleme/03_imza.py       dağılımlar, cümle iskeletleri, ritim, biçimbilim -> imza/imza_<dil>.json
cozumleme/04_denetle.py    yeni metni imzaya göre denetle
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
