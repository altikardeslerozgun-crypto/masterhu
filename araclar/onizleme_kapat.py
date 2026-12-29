"""Önizleme hesaplarını kapatır, programın gerçek kayıt formlarını devreye alır.

surum_yap.py her sürümde çağırır. Zaten kapatılmış dosyada bir şey yapmaz.
Beklenen yer bulunamazsa durur; önizlemesi açık bir sürüm yayına çıkmaz.
"""
import re, sys

KAYIT_AC = """function hesapAcY(t){ kayitAcY(t,false,false); cizVe(); PZR.scrollTop=0; }
function kayitAcY(t,prem,akis){ /* gerçek kayıt formunu açar */
 const h=hesapY(), us=t==='usta'; if(!h){ S.hesapEp=null; S.musteriKayit=false; S.ustaKayit=false; S.kim=akis?null:'misafir'; }
 S.p.girisAkis=akis; S.p.premY=prem; S.p.mk=null; S.p.uk=null; S.hesap=us?'usta':'musteri';
 if(us){ S.ekran='uPanel'; S.p.uk={ad:h?h.ad:'',firma:h?h.firma||'':'',tel:h?h.tel||'':'',eposta:'',sifre:'',il:h&&h.il||'',kat:h&&h.kat||[],km:50,kap:h&&h.kap||6,adim:1}; }
 else S.p.mk={ad:h?h.ad:'',tel:h?h.tel||'':'',eposta:'',sifre:'',il:'',ilce:'',adim:h?2:1};
 kaydet(); document.body.classList.toggle('pzrUsta',us); segleriYenile(); }
"""

def kes(s, bas, son, yeni):
    """bas ile başlayıp son'dan önce biten parçayı yenisiyle değiştirir."""
    if s.count(bas) != 1:
        sys.exit(f"Önizleme kapatılamadı: {bas!r} {s.count(bas)} kez bulundu.")
    a = s.index(bas)
    b = s.find(son, a)
    if b < 0 or b - a > 6000:
        sys.exit(f"Önizleme kapatılamadı: {bas!r} bölümünün sonu bulunamadı.")
    return s[:a] + yeni + s[b:]

def degis(s, a, b):
    if s.count(a) != 1:
        sys.exit(f"Önizleme kapatılamadı: {a[:70]!r} {s.count(a)} kez bulundu.")
    return s.replace(a, b)

def kapat(s):
    if "function onizHesapY(" in s:
        s = kes(s, "function hesapAcY(t){", "function isBaslaY(", KAYIT_AC)
        s = kes(s, "function onizOrnekY_eski(){", "function onizHesapY(", "")
        s = kes(s, "function onizHesapY(t){", "function hesapEsle(){", "")
        s = kes(s, "function hesapEsle(){ if((S.p.mk", " const h=hesapY(); try{ const pf=", "function hesapEsle(){\n")
        s = kes(s, "window.pzrHesapAc=function(t){", "function cizVe(){",
                "window.pzrHesapAc=function(t){ kayitAcY(t==='musteri'?'musteri':'usta',t==='premium',true); window.pzrAcY(); };\n\n")
        s = degis(s, "if(!S.kim||S.p.mk){", "if(!S.kim||S.p.mk||S.p.uk){")
        s = degis(s, "(S.p.mk?EK.musteriKayit():EK.giris())", "(S.p.mk?EK.musteriKayit():S.p.uk?EK.ustaKayit():EK.giris())")
    # deneme sürümü her açılışta oturumu kapatıyordu
    s = re.sub(r"/\* deneme: her açılışta en baştan \*/\s*yaz\('oturum',null\); yaz\('misafir',false\); yaz\('profil',\{\}\);", "", s)
    # "ÖNİZLEME" etiketi
    s = re.sub(r'<div style="[^"]*">ÖNİZLEME</div>', "", s)
    # 14 günlük deneme yok: Premium'u yalnız lisans açar
    for a, b in [
        ("Premium: 14 gün ücretsiz, sonra ücretli.", "Premium lisans koduyla açılır."),
        ("14 gün ücretsiz deneyin</span>", "Lisans koduyla açılır</span>"),
        ("İlk 14 gün ücretsizdir. Deneme bitince Premium üyelik ücretli olur", "Premium lisans koduyla açılır"),
        ("Premium’a geç · 14 gün ücretsiz", "Premium’a geç"),
        ("Premium'a geç · 14 gün ücretsiz", "Premium'a geç"),
        ("üreticiler için. 14 gün ücretsiz deneyin.", "üreticiler için."),
        ("<b>14 gün ücretsiz · sonra ücretli</b>", "<b>Lisans koduyla</b>"),
        ("Premium açıldı: 14 gün ücretsiz deneme.", "Premium açıldı."),
    ]:
        s = s.replace(a, b)
    kalan = [k for k in ["ÖNİZLEME", "Önizleme: hesap", "onizHesapY", "Önizleme Usta", "14 gün", "her açılışta en baştan"] if k in s]
    if kalan:
        i = s.index(kalan[0])
        sys.exit(f"Önizlemeden parça kaldı: {kalan} … {s[max(0, i-120):i+160]!r}")
    return s
