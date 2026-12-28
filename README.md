# Masterhu

Masterhu programı, lisans listesi ve güncellemeleri.

| Dosya | Ne işe yarar |
|---|---|
| `index.html` | Yayındaki program |
| `Masterhu.html` | Programın lisans anahtarı konmamış hâli. Lisans Merkezi'nin 2. adımında seçilir |
| `lisanslar.json` | Lisans listesi. Şifrelidir, ad ve kod okunmaz |
| `merkez-s8nbga/` | Masterhu Lisans Merkezi |
| `guncelleme/surum.json` | Programların baktığı sürüm numarası |
| `sayac/` | Cihaz sayacı ve kurulumu |
| `araclar/` | Yeni sürüm hazırlayan betik |

## İlk kurulum

1. Depo ayarlarında **Pages** bölümünü açın: kaynak `main` dalı, kök klasör.
2. Cihaz sayacını kurun: `sayac/KURULUM.md`.
3. Yayındaki adresin sonuna `merkez-s8nbga/` ekleyip Lisans Merkezi'ni açın, şifre koyun, kurtarma anahtarını saklayın.
4. 1. bölüme programın ve sayacın adresini yazın.
5. 2. bölümde `Masterhu.html` dosyasını seçin. Çıkan `index.html` dosyasını buraya koyun.

## Lisans verme

Lisans Merkezi'nde lisansı üretin, listeyi indirin, adını `lisanslar.json` yapıp buraya koyun.

## Yeni sürüm

`python3 araclar/surum_yap.py KAYNAK.html "Ne değişti"` komutu yeni sürümü hazırlar. Lisans anahtarları şimdiki `index.html` dosyasından alınır, lisanslar geçerli kalır.
