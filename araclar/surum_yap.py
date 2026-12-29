#!/usr/bin/env python3
"""Masterhu: yeni sürüm hazırlar.

Kullanım:  python3 araclar/surum_yap.py KAYNAK.html "Bu sürümde ne değişti"

KAYNAK.html programın yeni hâlidir (Claude'daki Masterhu sayfası ya da düzenlenmiş Masterhu.html).
Betik şunları yapar:
  1. Programdaki eski anahtar ya da lisans bölümünü çıkarır, yerine araclar/ içindeki lisans bölümünü koyar.
  2. Sürüm numarasını artırır (YYYYAAGGNN).
  3. Masterhu.html : lisans anahtarları boş, Lisans Merkezi'nin 2. adımı için.
     index.html    : yayındaki program. Lisans anahtarları şimdiki index.html'den alınıp konur.
     guncelleme/surum.json : programların baktığı sürüm bilgisi.
"""
import json, re, sys, datetime, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from onizleme_kapat import kapat
from duzeltmeler import duzelt, SABIT_ALT_YOK

KOK = pathlib.Path(__file__).resolve().parent.parent
AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"]

def blok_sil(s, desen):
    """desen ile başlayan <script ...>...</script> bloklarını siler; ilkinin yerini döndürür."""
    yer = None
    while True:
        m = re.search(desen, s)
        if not m:
            return s, yer
        son = s.find("</script>", m.end())
        if son < 0:
            sys.exit("Bozuk dosya: kapanmayan script bloğu.")
        if yer is None:
            yer = m.start()
        s = s[:m.start()] + s[son + len("</script>"):]

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    kaynak = pathlib.Path(sys.argv[1]).read_text(encoding="utf8")
    aciklama = sys.argv[2].strip()
    if SABIT_ALT_YOK and "--deneme" not in sys.argv:
        sys.exit("Sabitin alt profili eksik: bu hâli yayına konmaz. Denemek için --deneme ekleyin.")
    if not re.match(r"(?is)\s*<!doctype html>", kaynak):
        sys.exit("Kaynak bir HTML dosyası değil.")

    s, _ = blok_sil(kaynak, r'<script id="uyumJs">')
    s = duzelt(kapat(s))
    yerler = []
    for d in [r'<script type="application/json" id="lisana">', r'<script id="krpJs">', r'<script id="lisJsY">', r'<script id="anhJsY">']:
        s, y = blok_sil(s, d)
        if y is not None:
            yerler.append(y)
    if not yerler:
        sys.exit("Kaynakta anahtar bölümü (anhJsY) ya da lisans bölümü (lisJsY) bulunamadı.")
    ek_yer = min(yerler)

    eski = 0
    sj = KOK / "guncelleme" / "surum.json"
    if sj.exists():
        eski = int(json.loads(sj.read_text(encoding="utf8")).get("s", 0))
    bugun = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))  # Türkiye saati
    surum = max(int(bugun.strftime("%Y%m%d")) * 100 + 1, eski + 1)
    tarih = f"{bugun.day} {AYLAR[bugun.month - 1]} {bugun.year}"

    modul = (KOK / "araclar" / "lisans_modul.html").read_text(encoding="utf8")
    assert "/*SURUM*/0" in modul
    modul = modul.replace("/*SURUM*/0", "/*SURUM*/" + str(surum))
    krp = (KOK / "araclar" / "krp.js").read_text(encoding="utf8")
    ek = ('<script type="application/json" id="lisana"></script>\n'
          '<script id="krpJs">' + krp + '</script>\n' + modul.strip() + "\n")
    s = s[:ek_yer] + ek + s[ek_yer:]
    s = re.sub(r"<title>[^<]*</title>", lambda _: "<title>Masterhu</title>" + ('<script id="uyumJs">' + (KOK / "araclar" / "uyum.js").read_text(encoding="utf8").strip() + "\n" + (KOK / "araclar" / "temizlik.js").read_text(encoding="utf8").strip() + "</script>"), s, count=1)

    (KOK / "Masterhu.html").write_text(s, encoding="utf8")

    lisana = ""
    idx = KOK / "index.html"
    if idx.exists():
        m = re.search(r'<script type="application/json" id="lisana">(.*?)</script>', idx.read_text(encoding="utf8"), re.S)
        if m and m.group(1).strip():
            lisana = m.group(1).strip()
            json.loads(lisana)
    yayin = s.replace('<script type="application/json" id="lisana"></script>',
                      '<script type="application/json" id="lisana">' + lisana + "</script>", 1)
    idx.write_text(yayin, encoding="utf8")

    sj.parent.mkdir(exist_ok=True)
    sj.write_text(json.dumps({"s": surum, "t": tarih, "n": aciklama}, ensure_ascii=False) + "\n", encoding="utf8")

    print(f"Sürüm {surum} ({tarih}) hazır.")
    if not lisana:
        print("UYARI: index.html'de lisans anahtarları yok. Lisans Merkezi'nin 2. adımıyla lisanslı index.html hazırlanıp konmalı.")
    print(f'Gönderirken iletinin başı: "Surum {surum}: {aciklama}"')

if __name__ == "__main__":
    main()
