/* Lisans denetlenene kadar programın hiçbir yeri görünmez ve kullanılamaz; kilidi lisans bölümü açar. */
(function(){ var s=document.createElement('style'); s.textContent='html.mhK body>*:not(#anhY){display:none!important}html.mhK{background:#F3F1EC!important}'; document.head.appendChild(s); document.documentElement.classList.add('mhK'); })();
/* Eski önizleme sürümünün açtığı örnek hesapları siler; kişinin kendi hesabına, projelerine ve tekliflerine dokunmaz. */
(function(){ try{
  var on=/^onizleme(-[a-z]+)?@masterhu$/, L=localStorage, oku=function(k){ try{ return JSON.parse(L.getItem(k)); }catch(_){ return null; } };
  var H=oku('mfk_hesaplar'); if(Array.isArray(H)&&H.some(function(h){ return h&&on.test(h.eposta); })) L.setItem('mfk_hesaplar',JSON.stringify(H.filter(function(h){ return !(h&&on.test(h.eposta)); })));
  if(on.test(String(oku('mfk_oturum')||''))) L.removeItem('mfk_oturum');
  var p=oku('mfk_profil'); if(p&&on.test(p.eposta)) { delete p.ad; delete p.eposta; delete p.tel; delete p.firma; L.setItem('mfk_profil',JSON.stringify(p)); }
}catch(_){} })();
