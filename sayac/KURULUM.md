# Cihaz sayacının kurulumu (Cloudflare)

Sayaç, bir lisansın kaç cihazda açıldığını tutar. Bir kez kurulur.

1. dash.cloudflare.com adresinde **Workers & Pages** bölümünden yeni bir Worker oluşturun. Adı `masterhu-lisans` olsun. Roman Atölyesi'nin sayacına (`roman-lisans`) dokunmayın.
2. Worker'ın kodunu silin, `worker.js` dosyasının tamamını yapıştırıp yayınlayın (**Deploy**).
3. **KV** bölümünde `masterhu-sayac` adında bir alan oluşturun. Worker'ın ayarlarında (**Bindings**) bu alanı `SAYAC` adıyla bağlayın.
4. Worker'ın ayarlarında (**Variables and Secrets**) şunları ekleyin:
   - `LISTE` (Text): lisanslar.json dosyasının tam adresi. Örnek: `https://altikardeslerozgun-crypto.github.io/masterhu/lisanslar.json`
   - `YONETICI` (Secret): yönetici anahtarı. Lisans Merkezi'nin **Cihazlar** bölümünde “Yeni üret” ile oluşturulur. Buraya ve oraya aynısı yazılır. Bu anahtarı GitHub'a koymayın.
5. Yeniden yayınlayın. Worker'ın adresini (`https://masterhu-lisans.….workers.dev/`) Lisans Merkezi'nin 1. bölümüne yazın.
6. Adres programın içine de yazılır. Bu yüzden Lisans Merkezi'nin 2. adımını yeniden yapıp çıkan index.html dosyasını GitHub'a koyun.
