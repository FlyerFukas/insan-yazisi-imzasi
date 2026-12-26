# HANDOFF

## 21 Aralık 2026
- Derlem (115 metin, 2000-2010) toplandı, Stanza ile çözümlendi, imza ve denetim aracı kuruldu.
- Sıradaki: Türkçe derlemi çeşitlendir (deneme, akademik, dergi), gerçek YZ çıktılarıyla doğrula, skill e dönüştür.
- Skill yapıldı: ~/.claude/skills/insan-yazisi-imzasi (kopyası skill/). Deneme: 37 -> 74.
- GitHub: FlyerFukas/insan-yazisi-imzasi (herkese açık, 21 Aralık 2026). Telifli tam metinler ve .conllu ağaçları depo dışı; yerelde 01_topla + 01c_hamdan_kur + 01b_temizle ile geri kurulur.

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
