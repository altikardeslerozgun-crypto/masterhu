"""GoTrack düzeltmeleri. surum_yap.py her sürümde çağırır; düzeltilmiş dosyada bir şey yapmaz.

Cam kuralı:
  - Cam kanala değmez, her kenarda 2 mm boşluk: eni ve boyu kanaldan 4'er mm küçük.
  - Sabit camın boyu kayar camın boyuyla aynı.
Kanal dibi gerçek kesitten (kVL, kVR, kH): dikmede 13,08, alt yatayda 13,16, üst yatayda 15,0 mm.
  en  = kanat eni  - 2 x (13,08 + 2) = kanat eni  - 30,16
  boy = kanat boyu - (13,16 + 2) - (15,0 + 2) = kanat boyu - 32,16

SABIT_ALT_YOK: sabitin gerçek alt profili programda yok. Kesiti gelene kadar yeri turuncu kutuyla
işaretlenir ve surum_yap.py bu hâli yayına hazırlamaz (--deneme gerekir).
"""
import base64, gzip, re, sys

SABIT_ALT_YOK = True

# hem hesapta hem büyük 3B'de geçen yerler
ORTAK = [
 ("glassWDed: 24.2, glassHDed: 9.06, glassX: 11.1, glassT: 9.23,",
  "glassWDed: 30.16, glassHDed: 32.16, glassX: 15.08, glassT: 8, glassY: 18.1, glassZ: 15.16, // cam her kenarda kanaldan 2 mm geride"),
 ("h:Math.round((V-K.glassHDed)*10)/10});",
  "h:Math.round((V-K.glassHDed-(p.kind==='sabit'&&Hk===Hs?K.kGap:0))*10)/10}); // sabit ve kayar cam aynı boyda"),
]
BUYUK = ORTAK + [
 ("g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,0.1)); g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,V-K.hH));",
  "const esit=!k&&INP.Hk===INP.Hs?K.kGap:0; if(k) g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,0.1)); else g.add(box(hl,43,K.glassZ+esit-2,new THREE.MeshStandardMaterial({color:0xF07033}),26.1,0.5,0)); /* sabitin alt profili: kesiti bekleniyor */ g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,V-K.hH));"),
 ("box(P-K.glassWDed,K.glassT,V-K.glassHDed,glassMat,K.glassX,17.3,0)",
  "box(P-K.glassWDed,K.glassT,V-K.glassHDed-esit,glassMat,K.glassX,K.glassY,K.glassZ+esit)"),
 ("const yF=17.3+K.glassT, yB=17.3;", "const yF=K.glassY+K.glassT, yB=K.glassY;"),
]
KUCUK = ORTAK + [
 # ray: her rayın kendi yeri ve boyu; sabitsiz tiplerde duvar kapının arkasında
 ("prof:[{z:H-73,h:73}],panels:L.panels.map(p=>{",
  "prof:L.rails.map(q=>({z:q.top-K.railH,h:K.railH,x:q.x0,len:q.len,y0:RAILS[q.r].y0,d:K.railD})),panels:L.panels.map((p,pi)=>{"),
 ("y:p.rail==='front'?56:3,kind:p.kind,ac:p.kind==='kayar'?open-p.x:0,cerceve:true};",
  "y:RAILS[p.rail].panelY+18,kind:p.kind,ac:p.kind==='kayar'?open-p.x:0,elle:r.t==='2kc'&&pi===0,camAlt:p.kind==='sabit'?K.kGap:0,cerceve:true};"),
 ("})}],duvar:'nis',A:W};\n    return o; }};\nfunction bekleyen(",
  "})}],duvar:L.hasFixed?'nis':'arka',A:W,X0:Math.min(...L.rails.map(q=>q.x0)),X1:Math.max(...L.rails.map(q=>q.x0+q.len))};\n    return o; }};\nfunction bekleyen("),
 ("g.add(kutu(s.len,p.h,60,AL(),0,p.z,Math.min(zOut(-10),zOut(50))));",
  "const y0=p.y0==null?-10:p.y0, dr=p.d||60; g.add(kutu(p.len||s.len,p.h,dr,AL(),p.x||0,p.z,Math.min(zOut(y0),zOut(y0+dr))));"),
 ("pg.add(kutu(p.w,p.h,8,CAM(),0,p.z,z0));",
  "{ const cx=p.cerceve?15.08:0, ca=p.cerceve?15.16+(p.camAlt||0):0, cu=p.cerceve?17:0; pg.add(kutu(p.w-2*cx,p.h-ca-cu,8,CAM(),cx,p.z+ca,z0)); }"),
 # iki kayarı çapraz olan tipte düğme yalnız birini açar; öteki elle kaydırılır
 ("pg.userData.ayar=v=>{ pg.position.x=p.x+p.ac*v; }; kays.push(pg);",
  "pg.userData.ayar=v=>{ pg.position.x=p.x+p.ac*v; }; pg.userData.elle=!!p.elle; kays.push(pg);"),
 ("poz:v=>kays.forEach(k=>{ k.userData.v=v; k.userData.ayar(v); }),ac:'Kapıyı aç',bilgi:'Camı tutup kaydırın.'",
  "poz:v=>kays.forEach(k=>{ const y=k.userData.elle?0:v; k.userData.v=y; k.userData.ayar(y); }),ac:'Kapıyı aç',bilgi:'Camı tutup kaydırın.'"),
 ("  else if(S.duvar==='nis'){",
  "  else if(S.duvar==='arka'){ const a=S.X0-300,b=S.X1+300; root.add(kutu(-a,H+250,170,wm,a,0,-175)); root.add(kutu(b-S.A,H+250,170,wm,S.A,0,-175)); root.add(kutu(S.A,250,170,wm,0,H,-175)); }\n  else if(S.duvar==='nis'){"),
]

def _tek(s, a, b, ad):
    if b in s:
        return s
    if s.count(a) != 1:
        sys.exit(f"GoTrack düzeltilemedi ({ad}): beklenen yer {s.count(a)} kez bulundu: {a[:70]!r}")
    return s.replace(a, b)

def duzelt(s):
    for a, b in KUCUK:
        s = _tek(s, a, b, "program")
    m = re.search(r'(<script type="application/octet-stream" id="kMF26">)([^<]*)(</script>)', s)
    if not m:
        sys.exit("GoTrack düzeltilemedi: büyük 3B bulunamadı.")
    h = gzip.decompress(base64.b64decode(m.group(2))).decode("utf8")
    y = h
    for a, b in BUYUK:
        y = _tek(y, a, b, "büyük 3B")
    if y != h:
        s = s[:m.start(2)] + base64.b64encode(gzip.compress(y.encode("utf8"), 9, mtime=0)).decode() + s[m.end(2):]
    return s
