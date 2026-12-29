"""GoTrack düzeltmeleri. surum_yap.py her sürümde çağırır; düzeltilmiş dosyada bir şey yapmaz.

Kaynak: GoTrack_Olcu_Kurallari.md (29 Aralık 2026). P = kanat eni, H = yerden ray üstüne.
  cam (sabit = kayar)  P - 30,2 x H - 105,6      sabit dikey H - 59,5     kayar dikey H - 75,5
  yatay, sabit alt, alt kapak  P - 52,2          duvar U ve sabit dikey kapağı H - 59,5
  kayar dikey kapağı H - 75,5                    orta kapama = iki sabitin arası - 1
Orta kapamada aralık ray boyundan (en - 0,9) alınır; denetim örneği (1564,6) yalnız böyle tutuyor.
Üst yatay profil alttakinin aynasıdır; cam altta ve üstte ancak böyle 2'şer mm boşlukla oturur.

SABIT_ALT_YOK: sabitin alt profilinin (43 x 42) kesit noktaları gelmedi. Gelene kadar yeri turuncu
kutuyla işaretlenir ve surum_yap.py bu hâli yayına hazırlamaz (--deneme gerekir).
"""
import base64, gzip, re, sys

SABIT_ALT_YOK = True

# hem hesapta hem büyük 3B'de geçen yerler
ORTAK = [
 ("glassWDed: 24.2, glassHDed: 9.06, glassX: 11.1, glassT: 9.23,",
  "glassWDed: 30.2, glassHDed: 30.1, glassX: 15.1, glassT: 8, glassY: 18.1, glassZ: 15.05, sAltH: 42, // cam her kenarda kanaldan 2 mm geride"),
 ("topOff: 70, ", "topOff: 59.5, "),
 ("kGap: 15, ", "kGap: 16, "),
 ("(inner===2?K.stripAdd:0.6*inner);", "(inner===2?-K.railDed-1:0.6*inner); // iki sabitin arası - 1 mm"),
 ("strips.push({x:a-(a>0.5?0.6:0), len:L});", "strips.push({x:inner===2?a+(K.railDed+1)/2:a-(a>0.5?0.6:0), len:L});"),
 ("add(6,'Kanat yatay profili','43,0 × 26,1','kH',L.P-K.hLenDed,2);",
  "add(6,'Kanat yatay profili','43,0 × 26,1','kH',L.P-K.hLenDed,p.kind==='sabit'?1:2);\n    if(p.kind==='sabit'){ add(20,'Sabit alt profil','43 × 42',null,L.P-K.hLenDed,1); add(21,'Sabit alt profil kapağı','geçme',null,L.P-K.hLenDed,1); add(22,'Duvar U profili','',null,V,1); }\n    add(23,'Dikey profil kapağı','',null,V,p.kind==='sabit'?1:2);"),
 ("h:Math.round((V-K.glassHDed)*10)/10});",
  "h:Math.round((V-K.glassHDed-(p.kind==='sabit'&&Hk===Hs?K.kGap:0))*10)/10}); // sabit ve kayar cam aynı boyda"),
]
BUYUK = ORTAK + [
 ("len:Math.round((V-K.citaVDed)*10)/10}));", "len:Math.round((V-K.citaVDed-(p.kind==='sabit'?K.sAltH-K.hH:0))*10)/10}));"),
 ("if(h<z0+K.hH || h+20>z0+V-K.hH) return;", "if(h<z0+(p.kind==='sabit'?K.sAltH:K.hH) || h+20>z0+V-K.hH) return;"),
 ("g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,0.1)); g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,V-K.hH));",
  "const esit=!k&&INP.Hk===INP.Hs?K.kGap:0; if(k) g.add(mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,0)); else g.add(box(hl,43,K.sAltH,new THREE.MeshStandardMaterial({color:0xF07033}),26.1,0.5,0)); /* sabitin alt profili: kesiti bekleniyor */ const ust=mesh(profGeo('kH',hl,'x'),frameMat,26.1,0.5,V); ust.scale.z=-1; g.add(ust); /* üst profil alttakinin aynası */"),
 ("cl.v.forEach(v=>wrap.add(box(20,10,v.len,frameMat,v.lx,cy,K.hH)));", "cl.v.forEach(v=>wrap.add(box(20,10,v.len,frameMat,v.lx,cy,p.kind==='sabit'?K.sAltH:K.hH)));"),
 ("6:secArea('kH'),8:200,9:200};", "6:secArea('kH'),8:200,9:200,20:320.8}; // 21, 22, 23: kesiti gelince alanı da girilecek"),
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
  "{ const cx=p.cerceve?15.1:0, ca=p.cerceve?15.05+(p.camAlt||0):0, cu=p.cerceve?15.05:0; pg.add(kutu(p.w-2*cx,p.h-ca-cu,8,CAM(),cx,p.z+ca,z0)); }"),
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
