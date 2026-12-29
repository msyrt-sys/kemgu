# G6 tek açılış kabulü

Temiz ağaçta, yetkili sunucunun IPv4 adresiyle yalnız yerel imaj üret.

```sh
surum=$(git rev-parse HEAD)
make -j2 -f Makefile -f tests/drivers/mk/157-g6.mk g6_imaj157 \
  D157_IMAJ=build/g6-kisa D157_SUNUCU="$sunucu" D157_DAKIKA=5
```

Yeni dizindeki EFI, KGU ve RD birlikte kullanılır. Bu deneme imajı yazmayı engeller.
Claude fiziksel başlatmadan önce 115200 8N1 kaydını başlatır. Son sayaç gelene
kadar fiziksel giriş yapma. Açık konukta aşağıdaki komutu çalıştır.

```sh
python3 tools/g6/tek_kosu.py --seri gunluk.txt --beklenen "$surum" \
  --adres "$konuk" --fiziksel --insan 60 --dakika 5
```

Canlı kayıt için dosya yerine `unix:/yol/seri.sock` kullan. Sekiz saat için iki
komutta da 480 ver. Aynı açılışı sürdürmek için `--surdur` ekle. Yeni oturum
öncesi önceki dizini arşivle. `build/g6_kosu/$surum/` içinde özet ve öneri
oluşur. `--yeniden "build/g6_kosu/$surum/ham.jsonl"` tek başına çevrimdışı çalışır.

Çıkış kodları 0 tam, 1 başarısız, 2 eksik, 3 kesinti anlamına gelir.
[Ölçütler ve sınırlar](codex157_olcut.md) fiziksel gözlemleri açıklar.
