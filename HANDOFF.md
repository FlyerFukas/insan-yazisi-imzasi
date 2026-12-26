# HANDOFF

## 21 Aralık 2026
- Derlem (115 metin, 2000-2010) toplandı, Stanza ile çözümlendi, imza ve denetim aracı kuruldu.
- Sıradaki: Türkçe derlemi çeşitlendir (deneme, akademik, dergi), gerçek YZ çıktılarıyla doğrula, skill e dönüştür.
- Skill yapıldı: ~/.claude/skills/insan-yazisi-imzasi (kopyası skill/). Deneme: 37 -> 74.
- GitHub: FlyerFukas/insan-yazisi-imzasi (herkese açık, 21 Aralık 2026). Telifli tam metinler ve .conllu ağaçları depo dışı; yerelde 01_topla + 01c_hamdan_kur + 01b_temizle ile geri kurulur.

## 26 Aralık 2026 (4)
- İngilizce Gemma eksiği kapandı: aynı 17 başlıkla 17 metin Colab'de (T4, `ollama gemma4:e4b`, yereldekiyle aynı model ve istem) üretildi, 9 dakika, ~0,2 birim. Metinler yerelde `derlem/yz/`, katalog ve `ciktilar/` yenilendi.
- Dış sınama: eşik seçiminde kullanılmamış bu 17 metnin 17'si takıldı (ritim 13, bağlam 11, kalıp 15). Aynı hesap eski sayıları da verdi: EN 33/33, TR 73/79.
- En güçlü İngilizce izler Gemma'da da aynı: MTLD, tek cümlelik paragraf, kopuk cümle oranı, verilen-yeni bağı, kalıp. `ort_mdd` elendi (Gemma'yı ayırmıyor), zaten ağırlığı 0. Türkçe sonuçlar değişmedi.
- Açık: başlıklar eskilerle aynı, sınama tam bağımsız değil. İnsan metninde yanlış takılma (EN %23) yeniden ölçülmedi. Dal `gemma-en-karsilastirma`, main'e alınmadı.

## 26 Aralık 2026 (3)
- YZ kalıp sözleri depoya katıldı: `11_kalip.py`. Adaylar yz-iz-denetimi'nden, seçim sayımla. Sınır 1000 kelimede TR 6, EN 5, `04_denetle.py` içinde durdurucu.
- İnsan ve YZ karşılaştırması: `10_yz_uret.py` (Sonnet 47, Haiku 37, Gemma 28 metin), `12_karsilastir.py`, sonuç `ciktilar/yz_karsilastirma.csv`. YZ metinleri paylaşılmaz (gerçek kişilerle uydurma haber), yerelde `derlem/yz/`.
- Ritim ağırlıkları karşılaştırmaya göre değişti, hedef 73'ten 60'a indi (insan metninde yanlış takılma aynı kalsın diye).
- Doğrulandı: ritim + bağlam + kalıp ile takılan YZ metni TR 67/79'dan 73/79'a, EN 31/33'ten 33/33'e çıktı. İnsan metninde takılan 26/115'ten 25/115'e indi.
- En güçlü izler: tekdüze cümle boyu, yinelenmeyen sözcük, eşit paragraf, az somut ayrıntı.
- Açık: gerçek okurla kör test yok. Eşikler aynı metinlerde seçildi. İngilizcede Gemma yok (yerelde çok yavaş, kesildi). Furkan şimdilik istemedi: kendi sesi, kör test, yeni Türkçe kaynak.

## 26 Aralık 2026 (2)
- Bağlam denetimi düzeltildi: bağsız geçiş oranı puandan çıktı (karışık metni ayıramıyordu), yerine verilen-yeni sınırı 0,04 durdurucu oldu. Karışık 62 metinden kalan 26'dan 60'a çıktı. Hedef ritim 73 (Türkçe alt çeyrek).
- İmla: bitişik "mi, ki, de", kesmesiz il/ülke/kişi adı, yeni yanlış yazımlar. İstisnalar Zemberek sözlüğünden çıkarıldı.
- Doğrulandı: BOUN test setinde yakalama 9'dan 39'a (506 hatalı), sözlükteki 106 bin biçimle yanlış alarm tarandı.
- Açık: iki okunuşlu "de" (Onlarda geldi) kuralla çözülmüyor, eğitilmiş model gerekir.

## 26 Aralık 2026
- 2000-2010 arası 67 dil makalesi (34 TR, 33 EN; imla, söz dizimi, cümle, bağlam) derleme eklendi: `01d_makaleler.py`, `derlem/makaleler.csv`. PDF'leri `Music/OCR` okur, bozuk metin katmanında kendisi zorla OCR yapar.
- Derlem 182 metin. Makaleler yalnız `akademik` bandına girer, genel bantlar değişmedi (karşılaştırıldı). Türkçe `akademik` türü ilk kez var.
- Yeni denetimler: `08_baglam.py` (bağsız geçiş, özne yinelemesi, cümle başına eylem) ve `09_imla.py` (kesin yanlış durdurur, şüpheli uyarır). İkisini `04_denetle.py` çağırır, skill'e kopyalandı.
- Doğrulandı: imla kuralları 115 insan metninde denendi, yanlış alarm veren üç kalıp daraltıldı; hatalı örnek metin takıldı, `net_sonra_tr` geçti (90 / 100).
- Açık: bağlaç "de" yazımı ve yanlış anlamda sözcük yakalanmıyor. `--katalogdan` makale adımı temiz klonda denenmedi. Makalelerin özet ve sonuç parçaları okundu, tamamı değil.

## 23 Aralık 2026
- Netlik katmanı eklendi (`cozumleme/07_netlik.py`): ASD-STE100 kurallarının uyarlaması, şapkalı harf yasağı, `--kip`, `--duzelt`, `--netsiz`. 15 makale ve 20 yazı okundu, liste skill içinde.
- Doğrulandı: aynı içerik ritim 54 ve netlik 8'den, 83 ve 100'e çıktı. Aynı anda çalışan denetimlerin karışması düzeltildi.
- Açık: gerçek okurla anlaşılırlık denemesi yok. Türkçe derlem hala yalnız Bianet.
- README net dille baştan yazıldı (ritim 86, netlik 94). `01_topla.py --katalogdan` eklendi: temiz klonda 115 metin geri kuruldu, yereldekilerle karşılaştırıldı.
