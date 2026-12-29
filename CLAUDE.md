# Masterhu deposu

- Kullanıcıya Türkçe yaz. Programdaki her yazı Türkçe olur.
- Yeni sürüm: `python3 araclar/surum_yap.py KAYNAK.html "Ne değişti"`. Kaynak, Claude'daki "Masterhu · Kontrol" sayfasının ya da `Masterhu.html` dosyasının yeni hâlidir. Sonra `main` dalına "Surum N: ..." iletisiyle gönderilir.
- Betikten önce `git pull` yap: `index.html` içindeki açık lisans anahtarları (`id="lisana"`) ve `lisanslar.json` kullanıcının yüklediği son hâl olmalı. Bunları silme, elle değiştirme; yoksa verilmiş lisanslar çalışmaz.
- Program herkese açılır; lisans kodunu yalnız Premium ister (kullanıcının kararı). Premium, kod elle yazılmadan açılmaz; bağlantı kodu taşımaz.
- Lisans bölümünü `araclar/lisans_modul.html` içinde düzenle, `index.html` içinde değil.
- Lisans üreten gizli anahtar yalnız kullanıcının tarayıcısındaki Lisans Merkezi'nde durur. İsteme, depoya koyma. Sayacın `YONETICI` anahtarı da depoya girmez.
- Lisans kimliği (`masterhu-lisans`, `MASTERHU-LISANS-1`) programda, Lisans Merkezi'nde ve sayaçta aynıdır; birini değiştiren üçünü de değiştirir.
- Claude'daki Masterhu sayfaları önizlemedir: tek dokunuşla örnek hesap açar. Yayına yalnız `surum_yap.py` çıktısı konur; betik önizlemeyi `araclar/onizleme_kapat.py` ile kapatır, kapatamazsa durur. O zaman betiği düzelt, denetimi atlama.
