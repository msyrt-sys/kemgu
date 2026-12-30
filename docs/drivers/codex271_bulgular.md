# Dalga 271 · Günlük ağ araçları
ARM64 ve x86_64 aynı 30 komutta aynı araç çıktısını ve çıkış kodunu verdi.
Üç sessiz sunucu hatası açıklandı. Geçersiz ilk URL artık kullanım hatası sayılıyor.
Ctrl+C eski dosyayı korudu. Kısa hat kaybından sonra hem aynı indirme hem yeni istek tamamlandı.
Otuz işte kullanıcı komutu sayısı ARM64’te %14,1, x86_64’te %14,5 azaldı. ARM64 akış sınırı açık.

## Önce ve sonra

[Koşucu](../../tests/arac271/kos.py) iki konukta da `/ev/bin` altındaki
ELF’leri `baslat` ile çağırıyor. Taban d6d57126c, ilk ölçüm 0527a43d8.
İlk 30/30, o zamanki davranışın kaydıydı. Örneğin sessiz hata da o
sürümde beklenen sonuçtu. Son kapı her iş için [yeni beklentiyi](../../tests/arac271/senaryo.py)
ve iki sonuç sözlüğünün eşitliğini ayrı ayrı arıyor. Her çağrı sonrası
`echo $?` okunuyor. PC kabuğunun PID ve durum satırı önce doğrulanıp
sonra ayrılıyor. Araç metinlerinde yalnız satır sonları eşitleniyor.

| No | İş | Denetim |
|---|---|---|
| 1–3 | cozumle | IPv4, biçimi bozuk ad, eksik girdi |
| 4–5 | ssh | Kullanıcısız hedef ve 65536 portu |
| 6–9 | sunucu | 0, 65536, yanlış CGI seçeneği, olmayan dizin |
| 10–14 | indir | Geçersiz URL, kapalı uç, 404, 503, 129 bayt bildirim |
| 15–19 | Gövdeler | Türkçe metin, boş, ikili, gzip, parçalı bildirim |
| 20–24 | Sürdürme | 206, bitmiş dosyada 416, yanlış başlangıç, Range yok sayıldı, kısa gövde |
| 25–28 | Yönlendirme | 301 kökten, 302 göreli, 307 tam URL, altı istekte döngü sınırı |
| 29–30 | Yanıt | Geçersiz Content-Length ve iki parça arasında on konuk tıkı |

[İletiler](codex271_yamalar/C271-001.md) değişmeden önce kapalı uç
ARM64’te -113, PC’de -111 veriyordu. Şimdi ikisi de bağlantı hatasını
ve hangi ayarların denetleneceğini bildiriyor. Hatalı ilk URL 2,
başarısız istek 1, başarı 0. HTTP durum satırı korunuyor. Bozuk ad
yerel çözümleme hatasını sınar. Dış DNS ve canlı SSH oturumu kullanılmadı.

## Aktarım ve toparlanma

- `--ilerleme` her URL ve dosya çifti için hedefi önceden gösterir.
  İlk aktarımın 1 048 576 bayt sayacı ve bitişi ikinci yanıt verilmeden
  okundu. `--sayfa` çıktısına ilerleme satırı karışmadı.
- Gövde açıkken Ctrl+C çalışan programı 143 ile sonlandırdı. Henüz
  yazılan komutun iptali 130 verdi. Eski dosya beş bayt kaldı.
- QMP `set_link` kartı 35 tık kapattı. Kalan veri 15. tıktan sonra
  gönderildi. Sonraki 20 tıkta seri çıktı gelmedi. Hat açılınca aynı
  istek bitti, yeni GET de geçti. Uzun kopma için otomatik sürdürme
  garantisi yok. Başta ve sonda konuk sunucusu 200 ve 404 döndürdü.
- [Geçici tampon yokluğu](codex271_yamalar/C271-003.md) yüzünden ARM64’te
  yeni GET ya da dinleme bazen -105 ile duruyordu. Sunucu açılışı ve
  açık soketi bulunmayan dosya indirmesi yalnız bu hatada en fazla
  20 kez 250 ms bekler. İlk çağrıyı -105 yapan iki ayrı derleme geçti.
  Yeniden denemeler de kapatılınca iki hata yakalandı.
- İstek satırı ve başlıklar bayt bayt kontrol edildi. Kapanışta FAT
  bilgisi, dizinin tam listesi ve 19 dosyanın içeriği yeniden okundu.
  Böylece eksik bir yanıtın eski dosyayı kısaltması da yakalanır.

## Ek havuz ve ölçüm

Bir sanal işlemci, TCG, ARM virtio-net ve PC e1000 kullanıldı. Test
eşi 127.0.0.1 üzerinde rastgele portta. QEMU kullanıcı ağı `restrict=on`,
imajlar geçici `build/` dizininde. Dalga 115 eklentisiyle kullanıcı ELF
aralığındaki komutlar sayıldı. Sayaç farkı komut gönderilmeden hemen
önce başlayıp istem dönünce bitiyor. Durum sorgusu, çekirdek, kart ve
ağda geçen süre bu sayıda yok. Eklenti ve aralık Dalga 259 ile aynı.

| Sürüm | ARM64 30 iş | x86_64 30 iş | ARM64 ilk üç | x86_64 ilk üç |
|---|---:|---:|---:|---:|
| Taban | 596091 | 658497 | 200910 | 221223 |
| İlk tur 5184f7da8 | 602334 | 665166 | 201629 | 221982 |
| İkinci tur 6acda92da | 575046 | 632948 | 192619 | 211192 |
| Üçüncü tur 6d525e62e | 511773 | 562370 | 177715 | 194441 |
| Son ürün ff317d264 | 512110 | 562997 | 177730 | 194548 |

| İş | ARM64 ilk → ikinci → üçüncü | x86_64 ilk → ikinci → üçüncü |
|---|---:|---:|
| Döngü | 111009 → 105012 → 96223 | 123368 → 116209 → 106358 |
| gzip | 51241 → 50229 → 47651 | 55073 → 53879 → 50935 |
| 307 | 39379 → 37378 → 33841 | 43541 → 41104 → 37148 |

İkinci turda Connection ve Content-Length tam adı ve ayracı eşleşince
aynı adı ikinci kez tarama kalktı. Üç işin toplamı %4,5 ve %4,9 azaldı.
Bu turdaki gzip farkı tek başına %3 altında. Üçüncü turda doğrulanmış
sürüm öneki, şema uzunluğu ve ilk seçenek yeniden kullanıldı.
İlk üç toplamı ikinci tura göre %7,7 ve %7,9 daha az. ARM64 düz GET
yeni HTTP ve eski seçeneklerle 16947, ikisi de yeniyken 15638 komut.
Son tampon düzeltmesinin farkı %3 altında. Süre kazancı iddiası yok.

## Tekrar ve sınırlar

```sh
unset PYTHONPATH
export KEMGU_HIZLANDIRICI=tcg KEMGU_208_IS=1 KEMGU_ELF_ONBELLEK=1
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_arac271
/home/msyrt/sinirli.sh python3 -B tests/arac271/kos.py --uzun --olc
/home/msyrt/sinirli.sh python3 -B tests/arac271/boz.py
```

Altmış saniye iki çekirdek hazırlandıktan sonra başlar. [HTTP sınırları](../../tests/arac271/sinir.py),
sekiz derlenmiş bozma, kullanıcı ELF’leri ve sıralı iki konuk bu süreye
dahil. [Bozma koşucusu](../../tests/arac271/boz.py) ayrı çalışır.
Dosya, Range, tanı, ilerleme, çıkış, kablo, eşlik, sunucu ve yeniden
deneme bozmalarını geçici kopyalarda sınar. Süreler ve diğer kapılar
[ilerleme kaydında](../../otomasyon/chatgpt/codex271_ilerleme.md).

[Uzun koşuda](../../tests/arac271/ek.py) ilk yanıt satırını hiç vermeyen
eş ve beş bayt sonra duran eş aynı -110 tanısını ve 1 çıkışını verdi.
İstekten sonra ARM64’te 979 ve 976, PC’de 1004 ve 1006 saat kesmesi
sayıldı. En az 950 tık aranıyor. Önceki hedef değişmedi. Sonraki
128 baytlık bildirim başarıyla yazıldı. İki imajda 20 dosya doğrulandı.
Ayrıca SSH yardımındaki dört kullanım ve geçersiz yönlendirmede
çıkış 1 denetlendi. Bu koşu 63 saniye sürdü ve kısa kapıya dahil değil.

[ARM64 akış sınırı](codex271_yamalar/C271-002.md) açık. Boyu gelmeyen
18 baytlık parçalı gövde varsayılan 16 MiB tavanıyla -12 verdi.
128 baytla sınırlı bildirim kipi geçti. Bilinen 1 MiB geçti, 1 MiB
üzeri 18 bayt reddedildi. Çekirdek ve derleyici değiştirilmedi.
