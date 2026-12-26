"""İmla, noktalama ve anlatım bozukluğu denetimi.

"kesin" bulgu teslimi durdurur, "bak" bulgusu yalnız uyarıdır.
Dayanak: 2000-2010 arası okunan makaleler (derlem/makaleler.csv). Öğrenci metinlerinde en sık görülen
bozukluklar yanlış anlamda sözcük, öge eksikliği, yanlış ek, gereksiz sözcük ve özne yüklem uyumsuzluğu (Gazi Türkiyat, 2009);
yazım kuralları TDK Yazım Kılavuzu 2005 sonrası biçimiyle (kılavuz karşılaştırması, 2009).
Yanlış anlamda sözcük ve öge eksikliği kalıpla yakalanamaz: bunları metni yazan okuyarak denetler.
"""
import re

ALINTI = re.compile(r'"[^"\n]{1,60}"|“[^”\n]{1,60}”')  # kısa alıntı ve örnek söz denetlenmez, düzeltilmez
HARF = "a-zçğıöşüâîûA-ZÇĞİÖŞÜÂÎÛ"

# yanlış -> doğru; yalnız her bağlamda yanlış olanlar. {0} ek için ayrılmış yerdir.
YANLIS = {
    "tr": [
        (r"yanlız(\w*)", r"yalnız\1"), (r"yalnış(\w*)", r"yanlış\1"), (r"herkez(\w*)", r"herkes\1"),
        (r"(bir|her|hiçbir)şey(\w*)", r"\1 şey\2"), (r"yada", "ya da"), (r"veyahutta", "veyahut da"),
        (r"hiç bir(?!i\b)(\w*)", r"hiçbir\1"), (r"bir çok(?! daha)(\w*)", r"birçok\1"), (r"bir kaç(\w*)", r"birkaç\1"),
        (r"her hangi(\w*)", r"herhangi\1"), (r"herhangibir", "herhangi bir"), (r"pekçok", "pek çok"),
        (r"orjinal(\w*)", r"orijinal\1"), (r"süpriz(\w*)", r"sürpriz\1"), (r"şöför(\w*)", r"şoför\1"),
        (r"proğram(\w*)", r"program\1"), (r"klavuz(\w*)", r"kılavuz\1"), (r"insiyatif(\w*)", r"inisiyatif\1"),
        (r"ünvan(\w*)", r"unvan\1"), (r"entellektüel(\w*)", r"entelektüel\1"), (r"tabiki", "tabii ki"), (r"tabi ki", "tabii ki"),
        (r"farket(\w*)", r"fark et\1"), (r"farked(\w*)", r"fark ed\1"), (r"terket(\w*)", r"terk et\1"), (r"terked(\w*)", r"terk ed\1"),
        (r"arzet(\w*)", r"arz et\1"), (r"(var|yok|değil|öyle|doğru|olur)(mı|mi|mu|mü)(sın\w*|sin\w*|sun\w*|yım|yim|yız|yiz|dır|dir)?", r"\1 \2\3"),
        (r"birsürü", "bir sürü"), (r"ard arda", "art arda"), (r"ardarda", "art arda"), (r"birden bire", "birdenbire"),
        (r"mahçup(\w*)", r"mahcup\1"), (r"muhattap(\w*)", r"muhatap\1"), (r"müsade(\w*)", r"müsaade\1"),
        (r"nüans farkı(\w*)", "nüans"), (r"geri iade(\w*)", r"iade\1"),
        (r"egzos(\w*)", r"egzoz\1"), (r"eşki", "ekşi"), (r"malesef", "maalesef"), (r"döküman(\w*)", r"doküman\1"),
        (r"laboratuar(\w*)", r"laboratuvar\1"), (r"pantalon(\w*)", r"pantolon\1"), (r"espiri(\w*)", r"espri\1"), (r"sezeryan(\w*)", r"sezaryen\1"),
        (r"meyva(\w*)", r"meyve\1"), (r"sarmısa([kğ]\w*)", r"sarımsa\1"), (r"ayriyetten", "ayrıyeten"),
        (r"(?-i:([Bb])irgün)", r"\1ir gün"), (r"her(gün|yer|zaman|hafta)(\w*)", r"her \1\2"), (r"hiçkimse(\w*)", r"hiç kimse\1"),
        (r"birdaha", "bir daha"), (r"şuan(da)?", r"şu an\1"), (r"yanısıra", "yanı sıra"), (r"arasıra", "ara sıra"), (r"gözardı", "göz ardı"),
        # bitişik yazılmış "mi"
        (r"(\w*[ıiuü]yor|\w+(?:[ae]c[ae]k|m[ıiuü]ş|m[ae]z|[dt][ıiuü]n(?:[ıiuü]z)?))(m[ıiuü])(s[ıiuü]n(?:[ıiuü]z)?|y[ıiuü][mz]|yd[ıiuü]\w*)?", r"\1 \2\3"),
        (r"(?!epidermis|dermis)(\w+r)(m[ıiuü]s[ıiuü]n(?:[ıiuü]z)?)", r"\1 \2"),
        (r"(var|yok|değil|böyle|öyle|şöyle|güzel|iyi|kötü|hazır|gerçekten|sizce|olur|gelir|gider|eder)(m[ıiuü])(yd[ıiuü]\w*)?", r"\1 \2\3"),
        # bitişik yazılmış "ki"
        (r"(\w+[dt][ıiuü][mk]|\w+yor(?:um|lar)?|\w+m[ıiuü]şt?[ıiuü]?|değil|demek|yeter|öyle|eminim|sanırım|umarım|dedi|söyledi)ki", r"\1 ki"),
        # bitişik yazılmış "de, da": yalnız bulunma eki olamayacak yerler
        (r"(\w+(?:l[ae]r|yor|m[ıiuü]ş|c[ae]k|[ae]r|[ıiuü]r|[dt][ıiuü])s[ae])d([ae])", r"\1 d\2"),
        (r"((?:ol|et|yap|gel|git|gör|bil|kal|ver|al|iste|başla|bulun|çık|düş)(?:m[ae]|un|ul|ıl|il)?s[ae])d([ae])", r"\1 d\2"),
        (r"(?!ileride|galeride)(\w{2,}l[ae]r[ıi])d([ae])", r"\1 d\2"),
        (r"(?!takside|galakside|ofside|outside|inside)(\w{2,}s[ıiuü])d([ae])", r"\1 d\2"),
        (r"(yine|gene|hem|belki|bunu|onu|şunu|beni|seni|bizi|sizi|hepsi|ikisi|kendisi|kimisi)d([ae])", r"\1 d\2"),
        (r"(\w{2,}[dt][ıiuü]kt[ae]n sonra|\w+yor)d([ae])", r"\1 d\2"),
        (r"(\w{2,}[ae]r[ae]k)t([ae])", r"\1 d\2"),
        (r"(?!\w*(?:ganda|janda|manda|panda|banda|landa|randa|vanda|sevda|hurda|fayda)d)(\w{2,}[bcçfgğklmnprsştvyz]d[ae]|\w{2,}nd[ae]n|\w+l[ae]rd[ae]n|\w{2,}l[ae]r[ae])d([ae])", r"\1 d\2"),
        (r"(\w{2,}[dt][ıiuü]ğ[ıiuü](?:n[ıiuü])?|\w{3,}(?<!bik)[ıiuü]n[ıiuü])d([ae])", r"\1 d\2"),
        (r"(?!fırtına|lagün)(\w{3,}[ıu]na|\w{2,}[ıiuüae]yl[ae])d([ae])", r"\1 d\2"),
        (r"(bunun|şunun|benim|senin|bizim|sizin|onların|bunların|sonra|önce|böylece|ayrıca|sadece|daha|öyle|böyle|şöyle)d([ae])", r"\1 d\2"),
    ],
    "en": [
        (r"alot", "a lot"), (r"(could|should|would|must|might) of", r"\1 have"), (r"recieve(\w*)", r"receive\1"),
        (r"seperate(\w*)", r"separate\1"), (r"definately", "definitely"), (r"occured", "occurred"), (r"occurence(s?)", r"occurrence\1"),
        (r"untill", "until"), (r"wich", "which"), (r"teh", "the"), (r"beleive(\w*)", r"believe\1"), (r"accomodat(\w*)", r"accommodat\1"),
        (r"neccessar(\w*)", r"necessar\1"), (r"goverment(\w*)", r"government\1"), (r"enviroment(\w*)", r"environment\1"),
        (r"arguement(\w*)", r"argument\1"), (r"it's own", "its own"), (r"irregardless", "regardless"), (r"publically", "publicly"),
    ],
}

NOKTALAMA = [  # iki dilde ortak
    (rf"(?<=[{HARF}]) +[,;:!?](?=\s|$|[{HARF}])", "işaretten önce boşluk olmaz"),
    (rf"(?<=[a-zçğıöşü]),(?=[{HARF}])", "virgülden sonra boşluk koy"),
    (rf"(?<=[a-zçğıöşü]{{2}})\.(?=[A-ZÇĞİÖŞÜ][a-zçğıöşü]{{2}})", "noktadan sonra boşluk koy"),
    (r",,|(?<!\.)\.\.(?!\.)|!!+|\?\?+", "işareti bir kez kullan (üç nokta hariç)"),
]

# (kalıp, neden, düzey)
KALIP = {
    "tr": [
        (r"\b(?:19|20)\d\d(?:de|da|te|ta|den|dan|ten|tan|nin|nın|nun|nün|yi|yı|e|a|ye|ya)\b", "sayıya gelen eki kesmeyle ayır: 2005'te", "kesin"),
        (r"\b[a-zçğıöşü]{3,}[fstkçşhp]d[ae]\b", "ekse -ta, -te yaz; 'dahi' anlamındaysa ayır: olarak da", "kesin"),
        (r"(?<!['’])\b(ve|için|ile|olarak|ama|ki|gibi|kadar|bu|da|de) \1\b", "sözcük iki kez yazılmış", "bak"),
        (rf"\b(?:Türkçe|İngilizce|Almanca|Fransızca|Arapça|Farsça|Kürtçe|Rusça|İtalyanca|İspanyolca|Osmanlıca|Japonca|Çince|Yunanca|Latince)['’](?=[{HARF}])", "dil adına gelen ek kesmeyle ayrılmaz: Türkçenin", "bak"),
        (r"\b(?:Türk|Kürt|Alman|Fransız|İngiliz|Rus|Arap|Amerikalı|Avrupalı|Osmanlı|[A-ZÇĞİÖŞÜ]\w+l[ıiuü])l[ae]r['’](?:ın|in|ı|i|a|e|da|de|dan|den)\b", "çoğul ya da -lı eki almış ad kesme almaz: Türklerin", "bak"),
        (r"\b(?:dün|bugün|yarın|demin|şimdi|önce|sonra) ki\b|\b(?!ya da|hem de|bir de|o da)\w{2,}[dt][ae] ki\b", "-ki eki bitişik yazılır: evdeki", "bak"),
        (r", (?:ve|veya|ya da)\b(?! de\b)", "ve, veya, ya da bağlacından önce virgül gerekmez", "bak"),
        (r"\byaklaşık(?: olarak)?\b[^.,;]{0,30}\b(?:civarında|dolayında|kadar)\b", "gereksiz sözcük: 'yaklaşık' ile 'civarında, kadar' aynı işi yapar", "bak"),
        (r"\b(?:sebebi|nedeni)\b[^.;:]{0,90}\b(?:dolayıdır|yüzündendir|çünkü|kaynaklan\w+)", "gereksiz tekrar: 'nedeni' ile 'dolayı, çünkü, kaynaklan-' bir arada", "bak"),
        (r"\b(?:eğer|şayet)\b[^.;]{0,20}\b(?:eğer|şayet)\b", "koşul iki kez kurulmuş", "bak"),
        (r"\ben (?:mükemmel|ideal|optimum|asgari|azami)\b", "sözcük zaten en üst dereceyi anlatır, 'en' gereksiz", "bak"),
        (r"\b(?:aynı|benzer) (?:benzer|aynı)\b|\bilk (?:kez|defa) başla\w*|\bönceden (?:ön|tahmin)\w*|\bhalihazırda şu an\w*|\btekrar(?:dan)? yeniden\b|\byeniden tekrar\b", "gereksiz sözcük: biri yeter", "bak"),
        (r"\bfazla\b[^.;,]{0,12}\başkın\b|\başkın\b[^.;,]{0,12}\bfazla\b", "'aşkın' ile 'fazla' aynı anlamda", "bak"),
        (r"\b(?:sanki|adeta)\b[^.;]{0,60}\b(?:sanki|adeta)\b", "aynı benzetme sözü iki kez", "bak"),
    ],
    "en": [
        (r"\b(the|a|an|of|to|and|in|is|for|with|on) \1\b", "word written twice", "kesin"),
        (r"\ba (?=[aeio](?!ne\b|nce\b|u|w)[a-z]{2,})", "use 'an' before a vowel sound", "bak"),
        (r"\ban (?=[bcdfgjklpqrtvwz][a-z]{3,})", "use 'a' before a consonant sound", "bak"),
        (r"\bthe reason\b[^.;]{0,60}\bis because\b", "redundant: 'the reason is that'", "bak"),
        (r"\b(?:return|revert) back\b|\brepeat again\b|\bend result\b|\bfuture plans\b|\bcompletely (?:finished|eliminated)\b", "redundant word", "bak"),
    ],
}


# Bitişik -de eki doğru olduğu halde kalıba uyan sözcükler (Zemberek sözlüğünden otomatik çıkarıldı, Apache 2.0)
ISTISNA = set("""aborda agnosi akarsu akrobasi akromatopsi aksi aksu aksuna aleksi algarina altuni alçarak alümina anafilaksi anakonda antisepsi apraksi aristokrasi
asepsi aslanpençesi aterina balina balıknefesi barda bastarda bası başkumandan baştarda belde beserek besi beyazımsı beşibiryerde beşikörtüsü billursu
biyopsi borda borina boğası bâtıni bürokrasi cadısüpürgesi cumartesi cunda curcuna dalyarak deklare demokrasi denden denizayısı denizhıyarları
denizlaleleri denizyıldızları denizısırganları denizşakayıkları deruni devrisi değini diplomasi dolusu doğaötesi dulda dımışki dığdığı dışarısı
eflatuni ekopraksi eksi ekşimsi elibelinde eliböğründe enfüsi engerek epilepsi ertesi esasi etokrasi evvelsi eğsi façuna ferda ferde fersude
fizikötesi fondan fototaksi funda galibarda galâksi gayda gecesefası gibisi giysi gövde gözde gündüzsefası günısı güvercingöğsü hakçası hamsi handan
hande hanende hazretleri horozbina horozkarası hovarda hâdise hâlükârda hüveyda ilerde imtina incerek inhina isfendan iskorçina istafilina ivesi jarse
jiujitsu kadındüğmesi kahrolası kandamlası karabina karantina karasu karina karıntası kaside katalepsi kayısı kaşeksi kerde kesi kirde kolera kombina
kongövde konçina koyunyünü kronaksi kumandan kunda köpekmemesi külkedisi künde kürsü küsü kınakına kısarak kızılötesi lakerda lapina lekende
leylekgagası makina maksi mandalina mandepsi marda marina martini maçuna mebde meydanda milletlerarası minaregölgesi minimini misina monden morina
morötesi mukassi müsademe müsadere müşterek olası otarsi otokrasi otopsi papalina pardösü parsa payanda payda pazartesi pejmürde perakende perde
perende peribacası peyda pirina pisi pisipisi platerina plütokrasi polijini pusu rende retina ruhötesi saksı sarmısak sası savunu sazende secde seksi
sergerde sinsi sinyor sipsi sonda superisi süveyda sızı tahammülfersa tahmini tantuni tatlısu tekgövde teknokrasi telyazısı teokrasi tepsi terliksi
tevessü tevsi tirsi tolere turfanda tutarak türkkupası türkkıyması tütsü tıpkısı ufarak uluslararası ulusötesi vagina vajina vasi veledizina vâsi
yansı yaprakkurusu yarda yassı yatsı yavsı yüzde yılaniğnesi zatıâlileri zemberek zerde zindan zinde zübde çiğde çopurina ıskuna şahsi şambabası şasi
şebiyelda şehremini şekerciboyası şimiotaksi""".split())

# Kesme isteyen adlar. Cümle başında başka anlama gelebilenler yok: Ordu, Van, Kars, Muş, Ağrı, Mısır, Çin, Hatay...
ADLAR = """İstanbul Ankara İzmir Bursa Adana Antalya Konya Gaziantep Diyarbakır Mersin Kayseri Eskişehir Samsun Denizli Şanlıurfa
Malatya Trabzon Erzurum Sivas Balıkesir Manisa Kocaeli Sakarya Tekirdağ Muğla Edirne Elazığ Erzincan Kastamonu Kütahya Zonguldak
Çanakkale Aydın Isparta Burdur Afyon Hakkari Mardin Şırnak Bitlis Tunceli Artvin Rize Giresun Sinop Amasya Tokat Çorum Yozgat Kırşehir Nevşehir
Aksaray Niğde Kırıkkale Karabük Bartın Yalova Türkiye Almanya Fransa İngiltere İtalya İspanya Rusya Yunanistan Bulgaristan Irak İran Suriye
Hindistan Pakistan Afganistan Azerbaycan Gürcistan Ermenistan İsrail Filistin Japonya Kanada Avustralya Hollanda Belçika Avusturya İsviçre
Avrupa Asya Afrika Amerika Anadolu Atatürk Ahmet Mehmet Mustafa Hüseyin Hasan İbrahim İsmail Osman Ömer Fatma Ayşe Emine Hatice Zeynep Elif
Furkan Emre Burak Murat Kemal""".split()
EK = r"(?:[yn]?[ıiuüae]|n[ıiuü]n|[ıiuü]n|[dt][ae]n?|yl[ae]|l[ae])"
OZEL = re.compile(rf"\b(?!Avrupai\b)({'|'.join(ADLAR)})({EK})\b")
OZEL_YAPIM = re.compile(rf"\b({'|'.join(ADLAR)})['’](l[ıiuü](?:l[ae]r)?\w*)\b")


def _bicim(m, yeni):
    y = m.expand(yeni)
    return y[0].replace("i", "İ").upper() + y[1:] if m[0][0].isupper() else y


def yazim_duzelt(metin, dil):
    """Sözlükteki kesin yanlışları düzeltir: (yeni metin, [(eski, yeni)])."""
    degisen = []

    def yap(m, yeni):
        if any(a.start() < m.start() < a.end() for a in ALINTI.finditer(m.string)):
            return m[0]
        soz = m[0].lower()
        if re.sub(r"[dt][ae](?:n|ki\w*)?$", "", soz) in ISTISNA or soz in ISTISNA:
            return m[0]
        y = _bicim(m, yeni)
        degisen.append((m[0], y))
        return y

    for eski, yeni in YANLIS[dil]:
        metin = re.sub(rf"\b{eski}\b", lambda m: yap(m, yeni), metin, flags=re.I)
    if dil == "tr":
        metin = OZEL.sub(lambda m: yap(m, r"\1'\2"), metin)
        metin = OZEL_YAPIM.sub(lambda m: yap(m, r"\1\2"), metin)
    return metin, list(dict.fromkeys(degisen))


def ozel_ad(cumleler):
    """Cümle ortasında büyük harfle başlayan, ek almış ama kesmesiz özel ad. Kurum adları (Bakanlığı, Üniversitesine) hariç."""
    out = []
    for c in cumleler:
        soz = {w["form"]: w for w in c["soz"] if w["upos"] == "PROPN" and "psor" not in w["feats"] and "Number=Plur" not in w["feats"]}
        for m in re.finditer(r"(?<=[a-zçğıöşü,] )([A-ZÇĞİÖŞÜ][a-zçğıöşü]{3,})(?!['’\w])", c["yazi"]):
            w = soz.get(m[1].lower())
            if not w or not w["form"].startswith(w["lemma"]) or len(w["lemma"]) < 3:
                continue
            ek = w["form"][len(w["lemma"]):]
            if re.fullmatch(EK, ek) and not re.search(r"[cç][ae]$", w["lemma"]):  # dil adı kesme almaz: Arapçanın
                out.append((m[1], f"özel ad ise eki kesmeyle ayır: {m[1][:-len(ek)]}'{ek}"))
    return out


def ayri_de(cumleler):
    """'Bende geliyorum': zamir ile yüklemin kişisi aynıysa 'ben de' olmalı."""
    KISI = {"bende": ("1", "Sing"), "sende": ("2", "Sing"), "bizde": ("1", "Plur"), "sizde": ("2", "Plur")}
    out = []
    for c in cumleler:
        kok = next((w for w in c["soz"] if w["head"] == 0), None)
        for w in c["soz"]:
            k = KISI.get(w["form"])
            if k and kok and f"Person={k[0]}" in kok["feats"] and f"Number={k[1]}" in kok["feats"] and kok["upos"] in ("VERB", "ADJ", "NOUN"):
                out.append((c["yazi"], f"'{w['form'][:-2]} {w['form'][-2:]}' ayrı yazılmalı olabilir"))
        if re.match(r"\W*(?:oda|buda) (?:bizim|benim|sizin|onun|bana|beni|bize|bizi|sana|seni|çok|var|yok|aynı|bir|bu)", c["yazi"], re.I):
            out.append((c["yazi"], "'o da, bu da' ayrı yazılmalı olabilir"))
    return out


def olumsuz_uyum(cumleler):
    """'Hiç kimse, hiçbir' özneyse yüklem olumsuz olur; 'ne ... ne' varsa yüklem olumlu kalır."""
    out = []
    for c in cumleler:
        kok = next((w for w in c["soz"] if w["head"] == 0), None)
        if not kok or kok["upos"] != "VERB":
            continue
        cevre = [w for w in c["soz"] if w["head"] == kok["id"]] + [kok]
        olumsuz = any("Polarity=Neg" in w["feats"] or w["lemma"] in ("değil", "yok") for w in cevre)
        ozne = next((w for w in cevre if w["rel"].startswith("nsubj")), None)
        if ozne and not olumsuz and "?" not in c["yazi"] and (ozne["form"] == "kimse" or any(w["head"] == ozne["id"] and w["form"] == "hiçbir" for w in c["soz"])):
            out.append((c["yazi"], "özne yüklem uyumsuzluğu: 'kimse, hiçbir' olumsuz yüklem ister"))
        if olumsuz and re.search(r"\bne \w+(?: \w+)?,? ne (?:de )?\w+", c["yazi"], re.I) and "Polarity=Neg" in kok["feats"]:
            out.append((c["yazi"], "'ne ... ne' zaten olumsuzdur, yüklem olumlu olur"))
    return out


def denetle_imla(metin, dil, cumleler=()):
    """[{duzey, yer, neden}]"""
    b = [{"duzey": "kesin", "yer": e, "neden": f"doğrusu: {y}"} for e, y in yazim_duzelt(metin, dil)[1]]
    metin = ALINTI.sub('"T"', metin)
    for duz, neden in NOKTALAMA:
        for m in re.finditer(duz, metin):
            b.append({"duzey": "kesin", "yer": metin[max(0, m.start() - 18):m.end() + 12].replace("\n", " "), "neden": neden})
    for kalip, neden, duzey in KALIP[dil]:
        for m in re.finditer(kalip, metin, flags=0 if "A-ZÇ" in kalip else re.I):
            b.append({"duzey": duzey, "yer": metin[max(0, m.start() - 12):m.end() + 15].replace("\n", " "), "neden": neden})
    if dil == "tr":
        b += [{"duzey": "bak", "yer": y[:110], "neden": n} for y, n in olumsuz_uyum(cumleler) + ayri_de(cumleler) + ozel_ad(cumleler)]
    return b
