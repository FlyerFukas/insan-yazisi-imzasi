"""YZ kalıp sözleri: yapay zekanın insandan belirgin sık kullandığı sözler ve cümle kalıpları.

Aday liste Furkan'ın yz-iz-denetimi deposundan (github.com/FlyerFukas/yz-iz-denetimi) ve YZ metinlerindeki
sık sözlerden geldi. Her aday sayıldı; insan metninde de aynı sıklıkta geçenler alınmadı (ör. "nitekim",
"dolayısıyla", "altını çiz", "novel", "robust"). Karşılaştırma: 12_karsilastir.py.
Tek kalıp bir şey kanıtlamaz, yoğunluğu sayılır: 1000 kelimede ağırlıklı kalıp sayısı.
"""
import re

# (kalıp, ağırlık, ad, yerine ne yapılır)
KALIP = {
    "tr": [
        (r"\b(?:sadece|yalnızca|yalnız) [^.;!?]{1,90}? değil\b", 2, "'yalnızca X değil, Y'", "Y'yi doğrudan söyle"),
        (r"\w+(?:mekle|makla|mesiyle|masıyla) (?:de )?kalm[aıi]\w*", 2, "'-mekle kalmayıp'", "iki ayrı cümle kur"),
        (r"\bönemli bir (?:rol|yer|işlev)\b[^.]{0,25}\b(?:oyna|üstlen|tut|sahip)\w*", 2, "'önemli bir rol oynuyor'", "ne yaptığını yaz"),
        (r"\b(?:büyük|kritik|hayati|ayrı bir|son derece)(?: bir)? önem\w* (?:taşı|arz|sahip)\w*", 2, "'büyük önem taşıyor'", "neden önemli olduğunu yaz"),
        (r"\b(?:kilit|kritik|belirleyici) (?:bir )?rol\w*", 2, "'kritik rol'", "ne yaptığını yaz"),
        (r"(?:^|(?<=[.!?]\s))(?:sonuç olarak|özetle|kısacası|sonuç itibarıyla)\b", 2, "'Sonuç olarak' ile kapanış", "sil, son bilgiyi yaz"),
        (r"\bgünümüz(?:de|ün)\b|\bson yıllarda\b|\bçağımızda\b|\bgiderek (?:artan|daha)\b", 1, "'günümüzde, son yıllarda'", "tarihi ya da olayı yaz"),
        (r"\bsürdürülebilir\w*", 1, "'sürdürülebilir'", "neyin nasıl süreceğini yaz"),
        (r"\byenilikçi\w*|\binovatif\w*|\bdönüştürücü\w*|\bdevrim niteliğinde\w*|\bçığır aç\w*", 2, "tanıtım sıfatı", "ne değiştiğini yaz"),
        (r"\boptimize\w*|\bentegre\w*|\bstratejik\w*|\bdinami(?:k|ğ)\w*", 1, "iş dili", "sade karşılığını yaz"),
        (r"\betkili bir (?:şekilde|biçimde)\b|\bverimli bir (?:şekilde|biçimde)\b|\bsorunsuz bir (?:şekilde|biçimde)\b", 2, "'etkili bir şekilde'", "sil ya da ölçü ver"),
        (r"\bgeniş (?:bir )?(?:yelpaze|kitle|kesim)\w*", 2, "'geniş bir yelpaze'", "örnekleri say"),
        (r"\bderinlemesine\b|\bçok (?:boyutlu|yönlü|katmanlı)\b|\bbütüncül\w*|\bkapsamlı bir\b", 1, "şişirme sıfat", "sil ya da kapsamı yaz"),
        (r"\bkatkı (?:sağla|sun)\w*", 1, "'katkı sağlıyor'", "asıl eylemi yaz"),
        (r"\b(?:zemin hazırla|kapı arala|önünü aç|yol aç)\w*", 1, "hazır deyim", "sonucu düz söyle"),
        (r"\b(?:bir kez daha|yeniden) (?:gözler önüne|gündeme|ortaya|hatırlat|göster)\w*", 1, "'bir kez daha gösterdi'", "ne gösterdiğini yaz"),
        (r"\b(?:uzmanlar|araştırmalar|çalışmalar|yetkililer|gözlemciler)\b[^.]{0,60}\b(?:vurgul|belirt|göster|dikkat çek|işaret et|uyar)\w*", 1, "kaynaksız 'uzmanlar'", "kimin söylediğini yaz ya da sil"),
        (r"\b(?:somut|kararlı|kalıcı|acil) (?:adım|çözüm|önlem)\w*", 1, "'somut adım'", "hangi adım olduğunu yaz"),
        (r"\bbu (?:durum|süreç|gelişme|tablo)\b,?", 1, "'bu durum' ile açılış", "neyi kastettiğini adıyla yaz"),
    ],
    "en": [
        (r"\bnot (?:just|only|merely|simply)\b", 2, "'not just X but Y'", "say Y directly"),
        (r"\b(?:is|are|was|were)(?:n't| not) (?:about )?[^.;,]{1,50}[.;,—] ?(?:it|they|this)(?:'s|'re| is| are| was| were)\b", 2, "'it isn't X, it's Y'", "say Y directly"),
        (r", (?:highlighting|underscoring|emphasizing|reflecting|signaling|ensuring|enabling|fostering|prompting|leaving|raising|marking|offering|making|creating|allowing|contributing)\b", 1, "trailing '-ing' clause", "new sentence, or cut"),
        (r"\b(?:play|serve|act)s?(?:ed|ing)? (?:as )?an? (?:key|vital|crucial|pivotal|central|important|significant) (?:role|part)\b", 2, "'plays a key role'", "say what it does"),
        (r"\b(?:testament|reminder) (?:to|of|that)\b", 2, "'a testament to'", "state the fact"),
        (r"(?:^|(?<=[.!?]\s))(?:ultimately|in conclusion|in summary|overall|in essence|in the end|at its core)\b", 2, "stock closer", "cut; end on a fact"),
        (r"(?:^|(?<=[.!?]\s))(?:additionally|moreover|furthermore)\b", 1, "'Additionally,'", "link by content"),
        (r"\b(?:crucial|pivotal|transformative|multifaceted|holistic|vibrant|invaluable|seamless(?:ly)?|groundbreaking|nuanced)\b", 1, "inflated adjective", "cut, or give the measure"),
        (r"\b(?:foster|harness|leverag|unlock|empower|streamlin|cultivat|navigat|underscor|showcas|delv|bolster|spearhead)(?:e|es|ed|ing|s)?\b", 1, "stock verb", "use a plain verb"),
        (r"\b(?:enhanc|ensur|prioritiz)(?:e|es|ed|ing)\b", 1, "'enhance, ensure'", "say what changes"),
        (r"\b(?:landscape|realm|tapestry|interplay|ecosystem)\b", 1, "abstract noun", "name the thing"),
        (r"\b(?:ever-changing|ever-evolving|fast-paced|evolving|rapidly changing)\b", 2, "'ever-changing'", "say what changed"),
        (r"\b(?:in today's|in an era|in the age of|in recent years|increasingly)\b", 1, "stock opener", "give the date"),
        (r"\b(?:experts|critics|observers|analysts|advocates|officials|supporters) (?:say|said|warn|warned|argue|argued|note|noted|suggest|have|point)\w*", 1, "unnamed source", "name the source or cut"),
        (r"\b(?:rais(?:e|es|ed|ing)) (?:serious |significant |fresh |new )?(?:concerns|questions)\b|\bremains? (?:to be seen|unclear|uncertain|a (?:key|major|critical|significant))", 1, "'raised concerns'", "who, about what"),
        (r"\b(?:quietly|quiet|genuinely|genuine|profoundly|deeply|truly)\b", 1, "intensifier", "cut"),
        (r"\bsustainable\b|\bresilien(?:ce|t)\b|\binnovative\b", 1, "report language", "say it plainly"),
    ],
}
_DERLI = {d: [(re.compile(k, re.I | re.M), a, ad, y) for k, a, ad, y in L] for d, L in KALIP.items()}
SINIR = {"tr": 6.0, "en": 5.0}  # 1000 kelimede ağırlıklı kalıp; insan metinlerinin yaklaşık %5-10u aşar
ALINTI = re.compile(r'"[^"\n]{1,300}"|“[^”\n]{1,300}”')


def kalip_bul(metin, dil):
    """(1000 kelimede ağırlıklı kalıp, [{metin, ad, oneri, agirlik}]); alıntı içi sayılmaz."""
    kelime = len(metin.split()) or 1
    temiz = ALINTI.sub(lambda m: " " * len(m[0]), metin)
    b = [{"metin": metin[max(0, m.start() - 15):m.end() + 15].replace("\n", " ").strip(), "ad": ad, "oneri": y, "agirlik": a}
         for r, a, ad, y in _DERLI[dil] for m in r.finditer(temiz)]
    return round(1000 * sum(x["agirlik"] for x in b) / kelime, 2), b
