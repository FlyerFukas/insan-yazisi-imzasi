# HANDOFF

## 21 Aralık 2026
- Derlem (115 metin, 2000-2010) toplandı, Stanza ile çözümlendi, imza ve denetim aracı kuruldu.
- Sıradaki: Türkçe derlemi çeşitlendir (deneme, akademik, dergi), gerçek YZ çıktılarıyla doğrula, skill e dönüştür.
- Skill yapıldı: ~/.claude/skills/insan-yazisi-imzasi (kopyası skill/). Deneme: 37 -> 74.
- GitHub: FlyerFukas/insan-yazisi-imzasi (herkese açık, 21 Aralık 2026). Telifli tam metinler ve .conllu ağaçları depo dışı; yerelde 01_topla + 01c_hamdan_kur + 01b_temizle ile geri kurulur.

## 23 Aralık 2026
- Netlik katmanı eklendi (`cozumleme/07_netlik.py`): ASD-STE100 kurallarının uyarlaması, şapkalı harf yasağı, `--kip`, `--duzelt`, `--netsiz`. 15 makale ve 20 yazı okundu, liste skill içinde.
- Doğrulandı: aynı içerik ritim 54 ve netlik 8'den, 83 ve 100'e çıktı. Aynı anda çalışan denetimlerin karışması düzeltildi.
- Açık: gerçek okurla anlaşılırlık denemesi yok. Türkçe derlem hala yalnız Bianet.
- README net dille baştan yazıldı (ritim 86, netlik 94). `01_topla.py --katalogdan` eklendi: temiz klonda 115 metin geri kuruldu, yereldekilerle karşılaştırıldı.
