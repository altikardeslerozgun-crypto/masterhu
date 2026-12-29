"""Programdaki çizim düzeltmeleri. surum_yap.py her sürümde çağırır; düzeltilmiş dosyada bir şey yapmaz.

Yalnız çizimi değiştirir. Cam kesim ölçüsü (compute içindeki glassWDed / glassHDed) burada değişmez.
"""
import base64, gzip, re, sys

# GoTrack kanadı, gerçek profil kesitinden (kVL, kVR, kH). Yuvanın dibi kanadın dış kenarından:
#   dikmede 13,08 mm, alt yatayda 13,16 mm, üst yatayda 15,0 mm içeride.
# Kural: cam kanala hiç değmez, her kenarda 2 mm boşluk (en 4, boy 4 mm küçük).
CAM_ESKI = "box(P-K.glassWDed,K.glassT,V-K.glassHDed,glassMat,K.glassX,17.3,0)"
CAM_YENI = "/* cam kanala değmez: her kenarda 2 mm boşluk */box(P-30.16,8,V-32.16,glassMat,15.08,18.1,15.16)"
# kulplar camın yeni yüzüne otursun
KULP_ESKI = "const yF=17.3+K.glassT, yB=17.3;"
KULP_YENI = "const yF=26.1, yB=18.1;"

# Ürün sayfasındaki küçük 3B: cam kanadın dış kenarına kadar uzanıyordu
KUCUK_ESKI = "pg.add(kutu(p.w,p.h,8,CAM(),0,p.z,z0));"
KUCUK_YENI = "{ const ci=p.cerceve?15.1:0; pg.add(kutu(p.w-2*ci,p.h-2*ci,8,CAM(),ci,p.z+ci,z0)); }"

def _tek(s, a, b, ad):
    if b in s:
        return s
    if s.count(a) != 1:
        sys.exit(f"Çizim düzeltilemedi ({ad}): beklenen yer {s.count(a)} kez bulundu.")
    return s.replace(a, b)

def duzelt(s):
    s = _tek(s, KUCUK_ESKI, KUCUK_YENI, "küçük 3B")
    bulundu = 0
    for kimlik in ("kMF26", "kGOCHEF"):
        m = re.search(r'(<script type="application/octet-stream" id="%s">)([^<]*)(</script>)' % kimlik, s)
        if not m:
            sys.exit(f"Çizim düzeltilemedi: {kimlik} yok.")
        h = gzip.decompress(base64.b64decode(m.group(2))).decode("utf8")
        if CAM_ESKI not in h and CAM_YENI not in h:
            continue
        bulundu += 1
        y = _tek(_tek(h, CAM_ESKI, CAM_YENI, kimlik), KULP_ESKI, KULP_YENI, kimlik + " kulp")
        if y != h:
            z = base64.b64encode(gzip.compress(y.encode("utf8"), 9, mtime=0)).decode()
            s = s[:m.start(2)] + z + s[m.end(2):]
    if not bulundu:
        sys.exit("Çizim düzeltilemedi: GoTrack kanadı bulunamadı.")
    return s
