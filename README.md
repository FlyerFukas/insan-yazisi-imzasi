# İnsan Yazısı İmzası

Bu araç bir metne iki soru sorar. Metin insan elinden çıkmış gibi mi akıyor? Okuyan onu tek seferde anlıyor mu?

Her soruya 100 üzerinden bir puan verir. Puan düşükse sorunlu cümleyi gösterir ve ne yapacağını söyler. Yapay zekanın sık kullandığı kalıp sözleri, imla yanlışlarını ve öncekine bağlanmayan cümleleri de bulur. Türkçe ve İngilizce metinlerle çalışır.

## Neden yaptık?

Yapay zekayla metin üretiyoruz ama çıkan metin çoğu zaman kendini belli ediyor. Cümleler hep aynı boyda, paragraflar aynı kalıpta, dil gereksiz yere ağır. Biz metnin insan yazısı gibi doğal akmasını ve kolay anlaşılmasını istedik.

Bunun için yapay zekadan önce yazılmış metinleri ölçtük. Araç taslağını bu ölçülerle karşılaştırır ve neyi düzeltmen gerektiğini söyler.

Araç bir yapay zeka dedektörü değildir. Metni kimin yazdığını söylemez, yalnız yapısını ölçer.

## Örnek

Aşağıdaki iki metin aynı şeyi anlatıyor. İlki resmi ve ağır bir dille, ikincisi bu aracın kurallarıyla yazıldı.

| Metin | Ritim | Netlik |
|---|---|---|
| [Önce](ornekler/net_once_tr.txt) | 52 | 8 |
| [Sonra](ornekler/net_sonra_tr.txt) | 89 | 100 |
| Hedef | 60 | 85 |

## Kurulum

Python 3.11 gerekir. Komutlar Windows içindir.

```
git clone https://github.com/FlyerFukas/insan-yazisi-imzasi
cd insan-yazisi-imzasi
python -m venv .venv
.venv\Scripts\python -m pip install -r skill\insan-yazisi-imzasi\requirements.txt
.venv\Scripts\python -c "import stanza; stanza.download('tr'); stanza.download('en')"
```

Yeni PyTorch sürümleri bazı Stanza modellerini açmayabilir. `weights_only` geçen bir hata görürsen şu komutu bir kez çalıştır. Komut, Stanza'nın kendi model dosyalarını yeni biçimde kaydeder:

```
.venv\Scripts\python -c "import glob,zipfile,torch; from stanza.resources.common import DEFAULT_MODEL_DIR as d; [torch.save(torch.load(f,map_location='cpu',weights_only=False),f) for f in glob.glob(d+'/**/*.pt',recursive=True) if not zipfile.is_zipfile(f)]"
```

## Kullanım

Metni bir `.txt` dosyasına koy ve paragrafların arasında boş satır bırak. Sonra şu komutu çalıştır:

```
.venv\Scripts\python cozumleme\04_denetle.py metnim.txt --tur kose
```

| Seçenek | Ne yapar |
|---|---|
| `--tur` | Metni kendi türüyle karşılaştırır. Türkçede `haber`, `kose` ve `akademik`, İngilizcede `haber`, `deneme` ve `akademik` var. |
| `--kip talimat` | Kılavuz ve tarif gibi adım adım metinler içindir. Bu kipte yalnız netlik aranır. |
| `--netsiz` | Yalnız ritme bakar. Öykü ve deneme için uygundur. |
| `--duzelt` | Şapkalı harfleri ve kesin yazım yanlışlarını dosyanın içinde düzeltir. |
| `--json` | Sonucu başka bir programın okuyacağı biçimde yazar. |

Metin 150 kelimeden kısaysa ritim puanına güvenme.

## Puanlar nereden geliyor?

**Ritim.** 2000 ile 2010 arasında yazılmış 182 metin topladık. O yıllarda metin yazan yapay zeka araçları yoktu, yani bunları insanların yazdığını biliyoruz. Her metinde cümle boylarını, paragraf düzenini ve cümlelerin birbirine nasıl bağlandığını ölçtük. Araç senin metnini bu ölçülerle karşılaştırır. İnsan metinlerinin yaklaşık beşte dördü 60 puanı geçiyor.

**Netlik.** Uçak bakım kılavuzları için hazırlanan ASD-STE100 standardının yazım kurallarını Türkçeye uyarladık. Kural basit: kısa cümle kur, her cümlede tek iş anlat, işi kimin yaptığını yaz. Türkçe açıklamada sınır 20, talimatta 16 kelimedir.

**Bağlam.** Araç, bir cümledeki sözcüklerin ne kadarının önceki cümlede de geçtiğine bakar. Bu oran çok düşükse metin geçmez ve araç kopuk cümleleri gösterir. Sınamak için 62 gerçek metnin cümlelerini karıştırdık. Bağlam denetimi karışık metinlerin 59'unu yakaladı, gerçek metinlerin yalnız 1'ine takıldı.

**Yapay zeka kalıpları.** "Yalnızca X değil, Y", "sonuç olarak" ve "önemli bir rol oynuyor" gibi sözleri sayar. Listeyi elle seçmedik, saydık. İnsan metninde de sık geçen adayları çıkardık.

**İmla.** "Herkez", "birşey" ve "2005te" gibi her yerde yanlış olan yazımlar metni durdurur. "Yaklaşık 40 kişi civarında" gibi şüpheli yerler yalnız uyarı alır.

Bağlam ve imla kurallarını 2000 ile 2010 arasında yazılmış dil makalelerinden çıkardık. Hangi kuralın hangi makaleden geldiği [kaynak listesinde](skill/insan-yazisi-imzasi/KAYNAKLAR-DIL.txt) yazıyor.

Şapkalı harf içeren Türkçe metin, puanı ne olursa olsun geçmez.

## İnsan ve yapay zeka karşılaştırması

Aynı başlıkları üç yapay zeka modeline yazdırdık: Claude Sonnet, Claude Haiku ve Gemma. Sonra bu metinleri insan metinleriyle aynı ölçülerden geçirdik.

| Metin | Sayı | Önceki sürümde takılan | Şimdi takılan |
|---|---|---|---|
| İnsan, Türkçe | 62 | 13 (%21) | 13 (%21) |
| İnsan, İngilizce | 53 | 13 (%25) | 12 (%23) |
| Yapay zeka, Türkçe | 79 | 67 (%85) | 73 (%92) |
| Yapay zeka, İngilizce | 33 | 31 (%94) | 33 (%100) |
| Yapay zeka, İngilizce, sonradan eklenen Gemma | 17 | ölçülmedi | 17 (%100) |

Tabloda ritim, bağlam ve kalıp denetimleri var. Netlik ve imla yok.

En belirgin fark cümle boylarında çıktı. Yapay zeka cümleleri hep benzer uzunlukta kuruyor, insan kısa ve uzun cümleyi karıştırıyor. Yapay zeka aynı sözcüğe dönmekten de kaçınıyor ve daha az sayı, parantez ve alıntı kullanıyor. Bütün ölçüler [karşılaştırma tablosunda](ciktilar/yz_karsilastirma.csv).

Gerçek insan metinlerinin beşte biri de takılıyor. Bu yüzden sonucu birini suçlamak için kullanma. Modellere yazdırdığımız metinleri paylaşmıyoruz, çünkü gerçek kişi ve kurumlar hakkında uydurma haberler içeriyorlar. Kullandığımız [istemler](derlem/yz/yz_katalog.csv) açık.

## Topladığımız metinler

| Dil | Kaynak | Tür | Metin | Yıl |
|---|---|---|---|---|
| Türkçe | Bianet | haber | 49 | 2001-2010 |
| Türkçe | Bianet, konuk yazarlar | köşe | 13 | 2002-2010 |
| İngilizce | BBC News | haber | 15 | 2002-2007 |
| İngilizce | Paul Graham | deneme | 16 | 2005-2010 |
| İngilizce | Joel Spolsky | deneme | 10 | 2001-2008 |
| İngilizce | PLOS ONE | akademik | 12 | 2008-2009 |
| Türkçe | dil ve eğitim dergileri | akademik | 34 | 2001-2010 |
| İngilizce | dil dergileri ve bildirileri | akademik | 33 | 2000-2010 |

Son iki satır yalnız `akademik` türüyle karşılaştırmada kullanılır. Tür seçmezsen metin haber, köşe ve deneme ağırlıklı ilk 115 metinle karşılaştırılır.

Bu depoda yalnız ilk 12 PLOS ONE makalesinin tam metni var, çünkü lisansları paylaşmaya izin veriyor. Öbür metinlerin hakları yazarlarına ait. Onların yerine [adres listesini](derlem/katalog.csv) ve ölçüm sonuçlarını koyduk. Aracı kullanmak için metinlere ihtiyacın yok.

Ölçümleri kendin tekrarlamak istersen metinleri bilgisayarına indirebilirsin. Aşağıdaki son komut metinleri kendi sitelerinden indirir ve temizler. Makaleler tek tek indiği için iş 10 dakikayı bulabilir. Bozuk PDF'leri okumak için ayrıca bir OCR programı gerekir, o yoksa birkaç makale eksik kalır. Bir site sayfasını kaldırırsa komut o metnin adını yazar.

```
.venv\Scripts\python -m pip install requests beautifulsoup4 trafilatura lxml pypdf
.venv\Scripts\python cozumleme\01_topla.py --katalogdan
```

## Claude ile kullanım

[skill/insan-yazisi-imzasi](skill/insan-yazisi-imzasi) klasörünü `~/.claude/skills/` altına kopyala. Sonra Claude'a "bunu net yaz" ya da "imzaya göre denetle" de.

## Neyi yapamaz?

- **Türkçe tarafı dar.** Türkçe haber ve köşe yazıları tek siteden, akademik metinler dil ve eğitim dergilerinden geldi. Türkçe deneme yok.
- **Her imla yanlışını bulmaz.** "Onlarda geldi" gibi iki okunuşlu "de" yanlışlarının çoğunu göremez. Bağımsız bir "de" yanlışı setinde ([GECTurk](https://github.com/GGLAB-KU/gecturk) deposundaki BOUN verisi) 506 hatalı cümlenin yalnız 39'unu buldu. Yanlış anlamda kullanılan sözcüğü de yakalayamaz.
- **Okurla sınanmadı.** Üç modelin haber, köşe yazısı ve denemeleriyle denedik. Düzeltilmiş metnin okura daha insani gelip gelmediğini bilmiyoruz. Eşikleri aynı metinlere bakarak seçtik, başka modellerde sonuç değişebilir.
- **Resmi STE denetimi yapmaz.** Standart yalnız İngilizce içindir ve kapalı bir sözlük ister. Biz o sözlüğe bakmıyoruz.
- **Anlamı ölçmez.** Yanlış bir bilgi de yüksek puan alabilir.

## Klasörler

| Klasör | İçinde ne var |
|---|---|
| `cozumleme/` | Metin toplayan, ölçen ve denetleyen betikler. Numaraları çalışma sırasını gösterir, `07`, `08`, `09` ve `11` hariç: onları `04_denetle.py` çağırır. |
| `imza/` | İnsan metinlerinden çıkan ölçüler. Araç bunlarla karşılaştırır. |
| `ciktilar/` | Bütün metinlerin ölçüm tabloları ve Word raporu |
| `skill/` | Claude için hazır paket |
| `ornekler/` | Önce ve sonra metinleri |

## Yararlandığımız açık kaynak projeler

- [Stanza](https://github.com/stanfordnlp/stanza) cümleleri öğelerine ayırır.
- [LexicalRichness](https://github.com/LSYS/LexicalRichness) sözcük çeşitliliğini ölçer.
- [textstat](https://github.com/textstat/textstat) İngilizce okunabilirliği hesaplar.
- [faststylometry](https://github.com/fastdatascience/faststylometry) türlerin üslubunu karşılaştırır.

Netlik kurallarının dayandığı makale ve yazılar [kaynak listesinde](skill/insan-yazisi-imzasi/KAYNAKLAR-STE100.txt).

## Lisans

Kod, ölçüler ve Claude paketi [MIT lisansıyla](LICENSE) açık. Kullanabilir, değiştirebilir ve satabilirsin. Tek koşul, lisans yazısını kopyada tutmaktır.

PLOS ONE makaleleri bu lisansın dışındadır. Onların hakları yazarlarında, lisansları CC BY. Paylaşırsan yazarın adını ver. Adlar ve adresler [katalogda](derlem/katalog.csv) yazıyor.
