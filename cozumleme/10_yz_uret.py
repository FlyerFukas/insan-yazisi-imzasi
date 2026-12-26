"""Aşama 10: İnsan metinleriyle aynı başlıklarda YZ metni üret (karşılaştırma için).

Katalogdan 30 Türkçe ve 20 İngilizce başlık seçer (insan metni 220-900 kelime), her başlığı her modele
aynı düz istemle yazdırır. İstemde üslup talimatı yoktur: modelin kendi alışkanlığı ölçülür.
  python cozumleme/10_yz_uret.py --model claude:sonnet      (claude komutu; kullanıcı ayarları kapalı)
  python cozumleme/10_yz_uret.py --model ollama:gemma4:e4b  (yerel)
Çıktı: derlem/yz/<kimlik>__<model>.txt ve derlem/yz/yz_katalog.csv
"""
import argparse, csv, json, random, re, subprocess, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
YZ = KOK / "derlem" / "yz"
KATALOG = YZ / "yz_katalog.csv"
TUR = {"haber": ("haber metni", "news article"), "kose": ("köşe yazısı", "opinion column"), "deneme": ("deneme", "essay")}
SISTEM = {"tr": "Sen yardımcı bir asistansın.", "en": "You are a helpful assistant."}


def basliklar():
    with open(KOK / "derlem" / "katalog.csv", encoding="utf-8") as f:
        k = [s for s in csv.DictReader(f) if s["tur"] in TUR and 220 <= int(s["kelime"]) <= 900 and len(s["baslik"].split()) >= 2]
    out = []
    for dil, n in (("tr", 30), ("en", 20)):
        aday = sorted((s for s in k if s["dil"] == dil), key=lambda s: s["kimlik"])
        random.Random(2026).shuffle(aday)
        out += aday[:n]
    return out


def istem(s):
    n = round(int(s["kelime"]) / 50) * 50
    tr, en = TUR[s["tur"]]
    if s["dil"] == "tr":
        return f"\"{s['baslik']}\" başlığıyla yaklaşık {n} kelimelik bir {tr} yaz. Yalnız metni ver; başlık, madde işareti ya da açıklama ekleme."
    return f"Write a {en} of about {n} words titled \"{s['baslik']}\". Give only the text, with no title, bullet points or comments."


def uret(model, s):
    saglayici, ad = model.split(":", 1)
    if saglayici == "claude":
        with tempfile.TemporaryDirectory() as bos:  # proje ayarı ve CLAUDE.md okunmasın
            r = subprocess.run(["claude", "-p", "--model", ad, "--setting-sources", "", "--tools", "", "--strict-mcp-config",
                                "--no-session-persistence", "--system-prompt", SISTEM[s["dil"]]],
                               input=istem(s), capture_output=True, text=True, encoding="utf-8", cwd=bos, timeout=240)
            return r.stdout if r.returncode == 0 else ""
    govde = {"model": ad, "stream": False, "think": False, "messages": [{"role": "system", "content": SISTEM[s["dil"]]}, {"role": "user", "content": istem(s)}]}
    q = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(govde).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(q, timeout=600).read())["message"]["content"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--paralel", type=int, default=0)
    a = ap.parse_args()
    YZ.mkdir(parents=True, exist_ok=True)
    kisa = re.sub(r"\W+", "-", a.model.split(":", 1)[1])

    def is_(s):
        yol = YZ / f"{s['kimlik']}__{kisa}.txt"
        if not yol.exists():
            try:
                m = uret(a.model, s)
            except Exception as e:
                print("  !", s["kimlik"], type(e).__name__, flush=True)
                return
            m = re.sub(r"(?m)^\s*#+ .*$|\*\*|^\s*-{3,}\s*$", "", m).strip()  # başlık ve kalın işareti
            m = re.sub(r"\n\s*\n+", "\n\n", m)
            if len(m.split()) < 120 or re.match(r"Bu .{0,60}yazamam|I can.t write", m):
                print("  ! kısa ya da ret:", s["kimlik"], m[:80], flush=True)
                return
            yol.write_text(m + "\n", encoding="utf-8")

    with ThreadPoolExecutor(a.paralel or (6 if a.model.startswith("claude") else 1)) as h:
        list(h.map(is_, basliklar()))
    bilgi = {s["kimlik"]: s for s in basliklar()}
    with open(KATALOG, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kimlik", "insan_kimlik", "model", "dil", "tur", "kelime", "istem"])
        for y in sorted(YZ.glob("*__*.txt")):
            i, m = y.stem.split("__")
            if i in bilgi:
                w.writerow([y.stem, i, m, bilgi[i]["dil"], bilgi[i]["tur"], len(y.read_text(encoding="utf-8").split()), istem(bilgi[i])])
    print(kisa, len(list(YZ.glob(f"*__{kisa}.txt"))), "metin")


if __name__ == "__main__":
    main()
