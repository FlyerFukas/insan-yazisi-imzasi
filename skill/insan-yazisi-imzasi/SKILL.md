---
name: insan-yazisi-imzasi
description: Metni, 2000-2010 arası (YZ öncesi) 182 insan yazımı metinden (67'si imla, söz dizimi ve bağlam üzerine dil makalesi) çıkarılmış söz dizimi, ritim, bağlam ve paragraf hiyerarşisi imzasına göre ölçer, 0-100 imza uyumu puanı verir ve bandın dışına düşen her ölçü için ne yapılacağını söyler; ayrıca ASD-STE100 (Basitleştirilmiş Teknik İngilizce) kurallarından uyarlanan netlik denetimi yapar (cümle sınırı, tek iş, ad yığını, edilgen, ağır kalıp) ve şapkalı harfi yasaklar; imla, noktalama ve anlatım bozukluğunu yakalar; öncekine bağlanmayan cümleyi gösterir; YZ kalıp sözlerini sayar; sonra metni bu bantlara oturacak biçimde yeniden yazdırır. Türkçe ve İngilizce; haber, köşe, deneme, akademik türleri. Tetikleyiciler: "ASD-STE100", "STE", "net yaz", "kısa ve anlaşılır yaz", "özet ve net", "sade yaz", "talimat yaz", "kılavuz yaz", "şapkalı a", "imla", "yazım yanlışı", "noktalama", "anlatım bozukluğu", "bağlam", "cümleler kopuk", "YZ kalıbı", "yapay zeka gibi durmasın", "insan yazmış gibi olsun", "insan yazısı imzası", "imzaya göre denetle", "insan gibi kurulmuş mu", "söz dizimi insan gibi mi", "cümle ritmi", "metni insan yazısı bantlarına oturt", "imza uyumu", "robotik ritim", "YZ gibi kurulmuş". Kaynakça doğrulaması ve .docx YZ izi raporu için yz-iz-denetimi, sesi doğallaştırmak için dogal-yazim ile birlikte kullan; bu skill yapıyı (cümle, paragraf, ritim, bağ) ölçer.
---

# İnsan Yazısı İmzası

Kaynak depo: `C:\Users\furka\Music\InsanYaziImzasi` (derlem, çözümleme, rapor). Bu skill
oradan üretilen imzayı ve denetim aracını taşır.

## Hedef: kısa, net, insani

İki puan birlikte geçmeli. Tek başına ritim muğlak metin, tek başına netlik robotik metin üretir.

| Denetim | Neyi ölçer | Hedef |
|---|---|---|
| Netlik | ASD-STE100 kurallarının uyarlaması: her cümle tek okumada anlaşılıyor mu | 85 |
| Ritim (imza uyumu) | cümle boyları, bağ, paragraf düzeni insan metnine benziyor mu | 60 |
| Şapkalı harf | tek bir tane bile varsa metin GEÇMEZ | 0 |
| Bağlam | cümlenin içerik sözcüklerinden kaçı önceki cümlede de var (ortalama). 8 cümleden kısa metinde ve `talimat` kipinde aranmaz | en az 0,04 |
| YZ kalıpları | 1000 kelimede ağırlıklı kalıp söz sayısı (alıntı içi sayılmaz) | en çok TR 6, EN 5 |
| İmla | her yerde yanlış olan yazım (`!!`). `?` ile gelenler yalnız uyarıdır | 0 kesin yanlış |

İkisi çelişmez: STE yalnız **üst** sınır koyar. 4 kelimelik cümle ile 18 kelimelik cümle yan yana
durabilir. Ritmi uzun cümleyle değil, kısa ve orta cümleyi karıştırarak kur.

## Ne ölçer

Metin beş katmanda çözümlenir (Stanza bağımlılık ağacı): belge > paragraf > cümle > yan cümle > sözcük.
İmza, her ölçünün insan metinlerindeki p10-p90 bandıdır (`imza/imza_tr.json`, `imza/imza_en.json`).

## Çalıştırma

```
"%USERPROFILE%\.claude\skills\insan-yazisi-imzasi\betikler\denetle.cmd" metin.txt --tur kose
```

- `--tur`: tr için `haber`, `kose`, `akademik`; en için `haber`, `deneme`, `akademik`. Verilmezse dilin tüm derlemi.
- `--dil`: verilmezse Türkçe karakterden anlaşılır.
- `--kip`: `aciklama` (varsayılan) ya da `talimat` (adım adım yapılacak iş, kılavuz, tarif).
  `talimat` kipinde ritim puanı bilgi içindir, metni engellemez: kısa adımlar doğaldır.
- `--duzelt`: şapkalı harfleri ve kesin yazım yanlışlarını dosyada kendisi düzeltir. Alıntı ve yabancı özel ad varsa kullanma, elle düzelt.
- `--netsiz`: netlik denetimini kapatır, yalnız ritme bakar (öykü, deneme, edebi metin).
- `--json`: makine okunur çıktı.
- İlk çalıştırma Stanza modelini yükler (10-30 sn). Python depo `.venv`'inden gelir; yoksa
  `pip install -r requirements.txt` ve `stanza.download('tr'); stanza.download('en')`.
- Metin en az 150-200 kelime olmalı; daha kısa metinde oran ölçüleri oynak çıkar, puanı söyle ama "kısa metin, güven düşük" diye belirt.

## Puanı nasıl okursun

Ölçek, her insan metninin kendisi hariç derleme göre aldığı puanla kalibre edildi:

| Ritim puanı | Anlam |
|---|---|
| 60 ve üstü | insan metinlerinin yaklaşık %80'i burada |
| 60 altı | yapı şablon gibi; `!!` ölçülerine bak. İnsan metinlerinin de yaklaşık %15'i buraya düşer |

`--netsiz` kipinde fazla sadelik de sapma sayılır, puan birkaç birim düşer.
Netlik puanında gazete ve köşe yazılarının medyanı 66-72, en net %10'u 83'tür. 85, çoğu gazeteciden
daha net yazmak demektir. Bilerek yüksek tutuldu.

Deneme: YZ tarzı yazılmış iki örnek `--netsiz` ölçekte TR 54, EN 46 aldı. Bu bir dedektör değildir; "YZ yazdı"
hükmü verme. "Yapısı insan metinlerinin bandından şu ölçülerde sapıyor" de.

## Akış

Bu akış denetleme isteğinde de, "net yaz" diye sıfırdan metin isteğinde de geçerlidir.

1. **Türü ve kipi seç.** Yapılacak iş anlatılıyorsa `talimat`, bilgi veriliyorsa `aciklama`.
2. **Önce özü yaz.** İlk cümle sonucu ya da istenen işi söyler. Okurun işine yaramayan cümleyi at.
3. Metni bir .txt dosyasına yaz (paragraflar boş satırla ayrılsın).
4. Denetle. `SONUÇ: GEÇMEDİ` ise nedenini ve `!!` satırlarını düzelt. Anlamı ve yazarın sesini koru,
   uydurma bilgi, örnek, alıntı ekleme. Sayı, koşul ve istisnayı kısaltma uğruna silme.
5. Yeniden denetle. İki turda geçmiyorsa kalan sapmayı söyle, puan için metni bozma.
6. Kullanıcıya metni ver. Puan tablosunu yalnız isterse ya da metin geçmediyse göster.

## Açıklık ve yazım (Furkan, 23.12.2026)

Bu kurallar puandan önce gelir. Puan 71 olsa da metin anlaşılmıyorsa iş bitmemiştir.

1. **Şapkalı a asla yazılmaz.** Aynı şey î ve û için de geçerli. a, i, u harflerinin üstüne düzeltme işareti konmaz: hal, hala, kağıt, rüzgar, resmi, milli, zeka. Alıntı ve özel yabancı adlar hariç.
2. **Hiç bilmeyen birine sunum yapıyormuş gibi yaz.** Okuyan "bu ne demek?" diye sormak zorunda kalıyorsa cümle yanlıştır.
3. **Benzetme yerine işlemi yaz.** Harita, uydu, tablo ya da veri "tanımaz, bakar, konuşur, buluşur, taşır" gibi fiil almaz. Kimin ne yaptığını söyle.
4. **Başlık tek başına okununca anlaşılmalı.** İşlemin sonucunu söyler.
5. **Terimi ilk geçtiği yerde açıkla.** Aynı şeye her yerde aynı adı ver.
6. **Neyin toplandığını, neye bölündüğünü, neyin çıkarıldığını yaz.** "Kareler toplanır" yetmez, karelerin nesi toplandı?

| Muğlak | Açık |
|---|---|
| Bu haliyle harita Muğla'yı tanımaz. | Veride il, ilçe ya da mahalle bilgisi yok, yalnız 500 metrelik kareler var. |
| Kareler ile toplanır | Muğla'nın sınırı içindeki yanmış karelerin alanı toplanır |
| Zamanı topladık | Günlük değerlerin ortalamasını alıp yılda tek sayıya indirdik |
| Hava ile yangın aynı satırda buluştu | Bölge kodu ve yılı aynı olan satırları birleştirdik |

Ritim ölçüsü bu kurallarla çelişirse açıklık kazanır: açık bir kısa cümleyi yalnız puan için uzatma.

## Net yazım kuralları (ASD-STE100 Issue 9'dan uyarlama)

Parantezdeki sayı standardın kural numarasıdır. (A) araç ölçer, (S) sen bakarsın.

**Cümle**
1. Türkçede talimat en çok 16, açıklama en çok 20 kelime. İngilizcede 20 ve 25. (A, 5.1 ve 6.3)
2. Kısaltmak için özneyi, nesneyi, eki atma. Eksik cümle kısa değil, muğlaktır. (S, 4.2)
3. Bir cümlede tek bilgi, talimatta tek iş. (A, 5.2)
4. Koşul önce gelir: "Işık yanarsa cihazı kapat." (S, 5.4)
5. Yapan belliyse özne yap. Edilgen yalnız yapan bilinmiyorsa kalır. (A, 3.6)
6. Yalın zaman: "-mektedir" yerine "-ir", "-miş oldu" yerine "-di". (A, 3.2 ve 3.4)
7. İşi fiille söyle: "kontrolünü gerçekleştir" yerine "kontrol et". (A, 3.7)
8. Noktalı virgül yok. (A, 8.1)

**Sözcük**
9. Bir şeyin adı metin boyunca tek. Önce "müşteri" dediysen sonra "kullanıcı" deme. (S, 1.11)
10. Bir sözcük metinde tek anlamda kullanılır. (S, 1.3)
11. En kısa ve en bilinen sözcüğü seç. Jargon ve kendi uydurduğun kısaltma yok. (A kısmen, 1.9 ve 1.10)
12. Üst üste en çok 3 ad. "Veri tabanı bağlantı hata mesajı" yerine "veri tabanına bağlanırken çıkan hata mesajı". (A, 2.1)

**Paragraf**
13. Bir paragraf tek konu, en çok 6 cümle. (A, 6.5 ve 6.6)
14. Bilgiyi adım adım ver: önce bilinen, sonra yeni. Ritimdeki "verilen-yeni bağı" bunu ölçer. (A, 6.1)
15. Üçten çok koşul ya da adım varsa düz yazıya gömme, liste yap. (S, 4.3)
16. Uyarı önce emri ya da koşulu, sonra riski söyler. (S, 7.2 ve 7.3)

**İnsani kalması için (standartta yok, bizim ek)**
17. Açıklamada dört kısa cümleyi (6 kelime ve altı) üst üste dizme. (A)
18. Bağlaç silmek netlik değildir. "Ama, çünkü, yani, oysa" düşünceyi taşır, kalsın. (4.4)
19. Yazarın sesi, kişisel gözlemi ve duygusu metnin parçasıdır. Teknik metin değilse onu budama.

| Önce | Sonra |
|---|---|
| Sistem güncellemesinin gerçekleştirilmesi akabinde cihazın yeniden başlatılması gerekmektedir. | Sistemi güncelle. Sonra cihazı yeniden başlat. |
| Başvurular, komisyon tarafından değerlendirilmekte olup sonuçlar e-posta ile iletilmektedir. | Komisyon başvuruları değerlendirir. Sonucu size e-postayla bildirir. |

**Dürüst sınır:** Bu, resmi STE uygunluğu değildir. Standart yalnız İngilizce içindir ve yaklaşık 900 kelimelik
kapalı sözlük ister. Biz sözlüğü denetlemiyoruz. Havacılık ya da savunma belgesi istenirse bunu söyle,
standardın kendisine yönlendir (asd-ste100.org, ücretsiz). Kanıt da sınırlıdır: kontrollü dil en çok zor metinde ve
dili sonradan öğrenen okurda işe yarar, kolay metinde kazanç azdır. Kaynaklar: `KAYNAKLAR-STE100.txt`.

## YZ metni gibi durmasın: ölçülmüş izler

Aynı başlıkları Sonnet, Haiku ve Gemma'ya yazdırıp insan metinleriyle karşılaştırdık (112 YZ, 47 insan metni).
Önem sırasıyla farklar ve ne yapacağın:

1. **Cümle boyları hep aynı.** En güçlü iz (Türkçede ayırma gücü 0,96). İnsan kısa ve uzun cümleyi karıştırır.
   Her paragrafta en az bir cümle 6 kelimeden kısa olsun, biri sınıra yaklaşsın.
2. **Sözcük yinelenmiyor.** YZ aynı şeye sürekli yeni ad bulur, her cümlede yeni konu açar. Aynı şeye aynı adı ver,
   önceki cümlenin adını sonrakine taşı.
3. **Paragraflar eşit bloklar.** İnsan metninde tek cümlelik paragraf da vardır, uzun paragraf da.
4. **Kalıp söz.** "yalnızca X değil, Y", "sonuç olarak", "önemli bir rol", "sürdürülebilir", "bu durum",
   adsız "uzmanlar". İngilizcede "not just X", ", ensuring ...", "Ultimately,", "experts say". Araç hepsini gösterir.
5. **Somut ayrıntı az.** İnsan metninde sayı, parantez ve doğrudan alıntı belirgin çok. Elinde gerçek sayı, ad ya da
   tarih varsa koy. **Yoksa uydurma**, kullanıcıya hangi ayrıntının eksik olduğunu söyle.

Araç dedektör değildir. Amaç dürüst ve doğal metindir; metni kimin yazdığı sorulursa doğru söyle.

## Bağlam, cümle ve imla kuralları (2000-2010 dil makalelerinden)

Kaynak listesi ve hangi makaleden ne alındığı: `KAYNAKLAR-DIL.txt`.

**Bağlam**
1. Her cümle öncekine bir şeyle bağlanır: ortak ad, zamir, bağlaç, aynı eylem ya da Türkçede düşen özne. (A)
   Metin genelinde sözcük dönüşü 0,04'ün altındaysa metin geçmez ve araç kopuk cümleleri gösterir. İnsan metninde de
   altı cümleden biri bağsızdır, hepsini bağlamaya çalışma. Sınıra takılırsan bağlaç ekleme, önceki cümlenin adını taşı.
2. Konu sürüyorsa özneyi yineleme: "Müdür kararı açıkladı. Müdür planı gösterdi." yerine "Müdür kararı açıkladı,
   sonra planı gösterdi." Konu değişince adı yeniden yaz. (A)
3. Art arda her cümlede yeni bir varlık açma. Okuru yoran şey zamir değil, hızla değişen konudur. (S)
4. Eylemi eylemle söyle. Okurun beğenisiyle en çok eylem sayısı ilişkili çıktı, ortalama cümle uzunluğu ilişkisiz. (A)

**Cümle: önce anlatım bozukluğuna bak**
5. Yanlış anlamda sözcük: en sık hata budur, araç yakalayamaz. Emin olmadığın sözcüğü değiştir. (S)
6. Öge eksikliği: iki yüklem aynı nesneyi ya da tümleci paylaşıyorsa ek ikisine de uymalı. (S)
7. Gereksiz sözcük: "yaklaşık 40 kişi civarında", "nedeni ... yüzündendir". (A kısmen)
8. Özne yüklem uyumu: "hiç kimse, hiçbiri" olumsuz yüklem ister. (A kısmen)
9. Zamirin kimi gösterdiği tek okumada belli olmalı. (S)

**İmla**
10. Ayrı: "bir şey, her şey, ya da, pek çok, art arda, fark et-, var mı". Bitişik: "birçok, birkaç, hiçbir, herhangi". (A)
11. "de, da" bağlacı ayrı, eki bitişik. "ki" bağlacı ayrı, "evdeki" bitişik. Araç "sırasındada", "olsada", "geliyormusun" gibi kesin olanları yakalar;
    "Onlarda geldi" gibi iki okunuşlu "de" yanlışlarının çoğunu göremez, onları sen oku. (A kısmen)
12. Sayıya ve özel ada gelen ek kesmeyle: 2005'te, Ankara'ya. Araç yalnız il, ülke ve yaygın adları kesin bilir. Dil adı ve çoğul almış ad kesmesiz: Türkçenin, Türklerin. (A)
13. Noktalamadan önce boşluk yok, sonra bir boşluk var. "ve, veya, ya da" önünde virgül gerekmez. (A)

Araç tırnak içindeki kısa alıntıyı (60 karaktere kadar) denetlemez ve düzeltmez. Uzun alıntıdaki yanlışı da sen düzeltme.

## Yeniden yazma kuralları (derlemden)

En çok ayırt eden ölçüler, önem sırasıyla:

1. **Cümle uzunluğu çeşitliliği** (değişim katsayısı, insan medyanı 0.55-0.58, alt sınır ~0.45).
   YZ metninde cümleler aynı boyda (0.24). Kısa bir vurgu cümlesi (3-7 kelime) ile uzun bir
   açıklama cümlesini (15-20 kelime) yan yana koy. `--netsiz` ise 25+ olabilir.
2. **Ardışık cümle farkı** (art arda iki cümlenin kelime farkı, insan medyanı ~10). İki eşit boy cümleyi peş peşe dizme.
3. **Verilen-yeni bağı**: insan cümlesi bir önceki cümlenin bir ad ya da fiiline döner (cümlelerin
   içerik sözcüklerinin %10-16'sı öncekinden gelir). Her cümlede yeni konu açma; önceki cümlenin
   nesnesini sonrakinin öznesi yap.
4. **Ekleme bağlaçları**: insan metninde "ayrıca, üstelik, bunun yanı sıra, moreover, furthermore"
   neredeyse yok (TR medyan 0, EN deneme 0). Bunları sil; bağı içerikle kur.
5. **Paragraf yapısı türe bağlı**: TR haber/köşe paragrafları 1-3 cümle, yarısından çoğu tek cümle.
   EN deneme 3-4, akademik 4-7 cümle. Her paragrafı aynı boyda (ör. hep 3-4 cümle) yapma.
6. **Söz dizimi derinliği**: TR'de ulaç (-ip, -arak, -ince, -ken) 1000 kelimede ~6-7, ortaç
   (-an, -dığı) ~55-60. Düz "özne + yüklem." dizisi yerine ortaç ve ulaçla birleştir.
7. **Karşıtlık**: EN denemede "but/however/yet" 1000 kelimede ~10. Düşünce tek yönlü akmasın.
8. **Kapanış kalıbı yok**: "Sonuç olarak", "In conclusion", "Ultimately" ile biten özet paragrafı
   derlemde neredeyse yok. Son paragraf yeni bir ayrıntı ya da somut gözlemle bitebilir.

## Tür bantları (p10 | medyan | p90)

| Ölçü | TR haber | TR köşe | TR akademik | EN haber | EN deneme | EN akademik |
|---|---|---|---|---|---|---|
| ort. cümle (kelime) | 10.2 / 16.0 / 21.5 | 12.4 / 15.4 / 19.7 | 13.5 / 16.0 / 20.5 | 17.5 / 22.1 / 26.8 | 14.5 / 17.0 / 23.5 | 20.3 / 23.9 / 29.0 |
| uzunluk değişim katsayısı | 0.48 / 0.58 / 0.80 | 0.46 / 0.56 / 0.72 | 0.47 / 0.54 / 0.73 | 0.30 / 0.42 / 0.59 | 0.50 / 0.55 / 0.78 | 0.40 / 0.49 / 0.61 |
| ardışık cümle farkı | 5.6 / 9.6 / 14.4 | 7.2 / 9.8 / 13.9 | 6.9 / 9.8 / 12.7 | 8.6 / 10.0 / 11.1 | 8.4 / 10.3 / 16.9 | 8.4 / 12.4 / 17.1 |
| cümle başına yan cümle | 1.2 / 2.1 / 2.8 | 1.9 / 2.1 / 2.4 | 1.9 / 2.3 / 2.7 | 2.3 / 3.1 / 3.6 | 2.5 / 3.0 / 3.7 | 2.1 / 2.5 / 3.1 |
| paragraf başına cümle | 1.2 / 1.8 / 2.7 | 1.3 / 1.6 / 3.3 | 3.7 / 4.8 / 6.2 | 1.0 / 1.1 / 2.1 | 2.8 / 3.7 / 4.4 | 3.5 / 4.5 / 6.4 |
| tek cümlelik paragraf | 0.28 / 0.56 / 0.81 | 0.30 / 0.62 / 0.83 | 0.00 / 0.03 / 0.16 | 0.52 / 0.92 / 1.0 | 0.02 / 0.15 / 0.35 | 0.00 / 0.05 / 0.20 |
| verilen-yeni bağı | 0.06 / 0.10 / 0.16 | 0.06 / 0.12 / 0.18 | 0.11 / 0.16 / 0.21 | 0.04 / 0.09 / 0.12 | 0.07 / 0.09 / 0.13 | 0.12 / 0.16 / 0.21 |
| virgül / 1000 | 34 / 52 / 87 | 47 / 56 / 82 | 44 / 64 / 98 | 26 / 38 / 48 | 29 / 41 / 58 | 35 / 50 / 62 |
| karşıtlık bağlacı / 1000 | 0 / 0 / 7.8 | 0 / 0 / 6.1 | 0.6 / 3.6 / 6.2 | 4.0 / 9.0 / 14.8 | 7.7 / 10.4 / 14.0 | 2.3 / 5.2 / 7.3 |
| ekleme bağlacı / 1000 | 0 / 0 / 3.6 | 0 / 0.6 / 4.5 | 0.0 / 1.7 / 3.6 | 1.0 / 3.3 / 8.8 | 0 / 0 / 1.2 | 0.6 / 2.4 / 4.9 |
| aynı öznenin yinelenmesi | 0.00 / 0.00 / 0.05 | 0.00 / 0.00 / 0.10 | 0.00 / 0.03 / 0.06 | 0.00 / 0.00 / 0.01 | 0.00 / 0.01 / 0.05 | 0.02 / 0.06 / 0.12 |
| cümle başına eylem | 0.46 / 2.68 / 3.71 | 2.12 / 2.56 / 3.45 | 2.17 / 2.84 / 3.84 | 1.95 / 2.78 / 3.42 | 1.98 / 2.41 / 3.28 | 2.08 / 2.45 / 3.06 |

## Bilinen sınırlar (kullanıcıya gerektiğinde söyle)

- Türkçe haber ve köşe bandı yalnız Bianet'ten (62 metin) gelir. Türkçe deneme için bant yok.
- Türkçe akademik bant 34 dil ve eğitim makalesinden gelir; fen ya da tıp makalesinde gevşek yorumla.
- İngilizce makalelerin bir bölümünü anadili İngilizce olmayanlar yazdı.
- `--tur` verilmezse dil makaleleri banda katılmaz, ölçü haber ve köşe (İngilizcede deneme) dengesindedir.
- "tire" sayımı kısa çizgiyi de (birleşik sözcük) sayar; uzun tire uyarısını yz-iz-denetimi verir.
- Söylem bağlacı sayımı sözcük listesine dayanır, anlam ayrımı yapmaz.
- İmzayı güncellemek için depoda `cozumleme/01_topla.py` > `03_imza.py` çalıştır, `imza/*.json`'u buraya kopyala.
