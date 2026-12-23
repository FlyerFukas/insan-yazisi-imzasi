---
name: insan-yazisi-imzasi
description: Metni, 2000-2010 arası (YZ öncesi) 115 insan yazımı metinden çıkarılmış söz dizimi, ritim, bağlam ve paragraf hiyerarşisi imzasına göre ölçer, 0-100 imza uyumu puanı verir ve bandın dışına düşen her ölçü için ne yapılacağını söyler; sonra metni bu bantlara oturacak biçimde yeniden yazdırır. Türkçe ve İngilizce; haber, köşe, deneme, akademik türleri. Tetikleyiciler: "insan yazısı imzası", "imzaya göre denetle", "insan gibi kurulmuş mu", "söz dizimi insan gibi mi", "cümle ritmi", "metni insan yazısı bantlarına oturt", "imza uyumu", "robotik ritim", "YZ gibi kurulmuş". Sözcük düzeyindeki YZ izleri için yz-iz-denetimi, sesi doğallaştırmak için dogal-yazim ile birlikte kullan; bu skill yapıyı (cümle, paragraf, ritim, bağ) ölçer.
---

# İnsan Yazısı İmzası

Kaynak depo: `C:\Users\furka\Music\InsanYaziImzasi` (derlem, çözümleme, rapor). Bu skill
oradan üretilen imzayı ve denetim aracını taşır.

## Ne ölçer

Metin beş katmanda çözümlenir (Stanza bağımlılık ağacı): belge > paragraf > cümle > yan cümle > sözcük.
İmza, her ölçünün insan metinlerindeki p10-p90 bandıdır (`imza/imza_tr.json`, `imza/imza_en.json`).

## Çalıştırma

```
"%USERPROFILE%\.claude\skills\insan-yazisi-imzasi\betikler\denetle.cmd" metin.txt --tur kose
```

- `--tur`: tr için `haber`, `kose`; en için `haber`, `deneme`, `akademik`. Verilmezse dilin tüm derlemi.
- `--dil`: verilmezse Türkçe karakterden anlaşılır.
- `--json`: makine okunur çıktı.
- İlk çalıştırma Stanza modelini yükler (10-30 sn). Python depo `.venv`'inden gelir; yoksa
  `pip install -r requirements.txt` ve `stanza.download('tr'); stanza.download('en')`.
- Metin en az 150-200 kelime olmalı; daha kısa metinde oran ölçüleri oynak çıkar, puanı söyle ama "kısa metin, güven düşük" diye belirt.

## Puanı nasıl okursun

Ölçek, her insan metninin kendisi hariç derleme göre aldığı puanla kalibre edildi:

| Puan | Anlam |
|---|---|
| 71 ve üstü | insan metinlerinin üst %75'i içinde |
| 57-70 | insan metinlerinin alt dilimi; sapan 2-4 ölçüye bak |
| 57 altı | insan metinlerinin %90'ından kötü; yapı şablon gibi |

Deneme: YZ tarzı yazılmış iki örnek TR 49, EN 40 aldı. Bu bir dedektör değildir; "YZ yazdı"
hükmü verme. "Yapısı insan metinlerinin bandından şu ölçülerde sapıyor" de.

## Akış

1. Metni bir .txt dosyasına yaz (paragraflar boş satırla ayrık olsun; paragraf yapısı ölçülüyor).
2. Denetle. Puanı ve `!!` ile işaretli sapmaları kullanıcıya kısa liste halinde ver.
3. Kullanıcı isterse yeniden yaz: yalnız sapan ölçüleri düzelt, anlamı ve yazarın sesini koru.
   Aşağıdaki "yeniden yazma kuralları"nı kullan. Uydurma bilgi, örnek, alıntı ekleme.
4. Yeniden denetle. Hedef: 71+. İki turda olmuyorsa kalan sapmaları açıkla, zorlama.

## Açıklık ve yazım (Furkan, 23.12.2026)

Bu kurallar puandan önce gelir. Puan 71 olsa da metin anlaşılmıyorsa iş bitmemiştir.

1. **Şapkalı harf yazma.** a, i, u harflerinin üstüne düzeltme işareti konmaz: hal, hala, kağıt, rüzgar, resmi, milli, zeka. Alıntı ve özel yabancı adlar hariç.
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

## Yeniden yazma kuralları (derlemden)

En çok ayırt eden ölçüler, önem sırasıyla:

1. **Cümle uzunluğu çeşitliliği** (değişim katsayısı, insan medyanı 0.55-0.58, alt sınır ~0.45).
   YZ metninde cümleler aynı boyda (0.24). Kısa bir vurgu cümlesi (3-7 kelime) ile uzun bir
   açıklama cümlesini (25+ kelime) yan yana koy.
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

| Ölçü | TR haber | TR köşe | EN haber | EN deneme | EN akademik |
|---|---|---|---|---|---|
| ort. cümle (kelime) | 10.2 / 16.0 / 21.5 | 12.4 / 15.4 / 19.7 | 17.5 / 22.1 / 26.8 | 14.5 / 17.0 / 23.5 | 21.2 / 27.6 / 30.8 |
| uzunluk değişim katsayısı | 0.48 / 0.58 / 0.80 | 0.46 / 0.56 / 0.72 | 0.30 / 0.42 / 0.59 | 0.50 / 0.55 / 0.78 | 0.39 / 0.47 / 0.56 |
| ardışık cümle farkı | 5.6 / 9.6 / 14.4 | 7.2 / 9.8 / 13.9 | 8.6 / 10.0 / 11.1 | 8.4 / 10.3 / 16.9 | 9.9 / 13.6 / 17.3 |
| cümle başına yan cümle | 1.2 / 2.1 / 2.8 | 1.9 / 2.1 / 2.4 | 2.3 / 3.1 / 3.6 | 2.5 / 3.0 / 3.7 | 2.2 / 2.4 / 3.0 |
| paragraf başına cümle | 1.2 / 1.8 / 2.7 | 1.3 / 1.6 / 3.3 | 1.0 / 1.1 / 2.1 | 2.8 / 3.7 / 4.4 | 3.9 / 4.6 / 7.0 |
| tek cümlelik paragraf | 0.28 / 0.56 / 0.81 | 0.30 / 0.62 / 0.83 | 0.52 / 0.92 / 1.0 | 0.02 / 0.15 / 0.35 | 0 / 0.06 / 0.15 |
| verilen-yeni bağı | 0.06 / 0.10 / 0.16 | 0.06 / 0.12 / 0.18 | 0.04 / 0.09 / 0.12 | 0.07 / 0.09 / 0.13 | 0.13 / 0.16 / 0.21 |
| virgül / 1000 | 34 / 52 / 87 | 47 / 56 / 82 | 26 / 38 / 48 | 29 / 41 / 58 | 33 / 52 / 80 |
| karşıtlık bağlacı / 1000 | 0 / 0 / 7.8 | 0 / 0 / 6.1 | 4.0 / 9.0 / 14.8 | 7.7 / 10.4 / 14.0 | 1.5 / 3.7 / 4.6 |
| ekleme bağlacı / 1000 | 0 / 0 / 3.6 | 0 / 0.6 / 4.5 | 1.0 / 3.3 / 8.8 | 0 / 0 / 1.2 | 1.2 / 3.1 / 4.8 |

## Bilinen sınırlar (kullanıcıya gerektiğinde söyle)

- Türkçe derlem yalnız Bianet (haber ve konuk köşe yazısı, 62 metin). Türkçe deneme, akademik
  metin ve dergi yazısı için bantlar haber üslubuna kayıktır; özellikle paragraf ölçülerini gevşek yorumla.
- "tire" sayımı kısa çizgiyi de (birleşik sözcük) sayar; uzun tire uyarısını yz-iz-denetimi verir.
- Söylem bağlacı sayımı sözcük listesine dayanır, anlam ayrımı yapmaz.
- İmzayı güncellemek için depoda `cozumleme/01_topla.py` > `03_imza.py` çalıştır, `imza/*.json`'u buraya kopyala.
