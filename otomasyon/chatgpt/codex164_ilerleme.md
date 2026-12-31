# Dalga 164 ilerleme notu

29 Aralık 2026 · `codex/dalga164` · Taban `233e9be19`

[Bulgular, hedef başına önce ve sonra ölçümleri](../../docs/drivers/codex164_bulgular.md) · [Sabit konum envanteri](../../docs/drivers/codex164_konumlar.tsv)

## Bölümler

1. C158-003 için H6 değişikliğini `1ef505b1e`, `9ec07f39d` ve 135. dalga ölçümleriyle doğruladım. 13 hedefte başlık, istem, seçim, durum, onay, ölçek ve döşeme adımlarını kontrol ettim. 13 hedefin tamamı geçti.
2. C158-004 ve C160-001 için beş alanlı pencereye geçtim. Uygulama ve ekran görüntüsü sınamaları geçti.
3. C160-002 için iki çağrıyı taradım. Boşta deneyinde seri günlük ve stdio üzerinden girdi, masaüstü ve kapanış doğrulandı.
4. C158-002 işaretleme kusuru giderildi. **C164-001 açık**. Derlenen kopyada bayt eşitliğinin ardından sabit kural tablosu uyuşmadı. Karşılaştırma korundu.
5. C158-001 için 43 olağan vektör geçti. İki olumsuz deney referans farkıyla rc 1 verdi. İki konuklu DHCP geçti.
6. C157-008 için S13 zaten kabul bekliyordu. Soru kaydını dil kuralıyla uyumlu hale getirdim. 121 örnek geçti.
7. Sabit konum taraması ve QEMU’suz kapı eklendi. 114 satırlık envanterde 166 kullanımın gerekçesi var. Boşta ve uzun koşumun ortak kurucu sözleşmesi de denetleniyor.
8. Beş hata girdisi ayrı Python süreçlerinde rc 1 verdi. Derlenen geçici çizim kopyasını pano, ESP kopyalama ve Düzenle sınamaları rc 2 ile yakaladı.
9. Belge bağlantıları, envanter ve kapı kayıtları denetlendi. `belge_baglari.dosyalar()` yalnız kökteki ve `belgeler/` altındaki Markdown sayfalarını sayıyor. Sınama raporunu envantere ekleme denemesi fazladan kayıt hatası verdi. Bu alanlarda yeni sayfa olmadığı için `codex164_belgeler.tsv` eklenmedi.

## Koşum

Aynı ağaçta `make -j1` ve uzun kural deneyinde `KURAL_IS=2` kullanıldı. QEMU işleri yerel kilitle sıraya alındı. Yalnız DHCP deneyi iki konuk kullandı. Tüm diskler geçiciydi. Fiziksel makine, yönetim ağı ve uzak depo işlemi yapılmadı.

`python3 -B tools/kapi/kapi_secici.py --taban 233e9be19` önizlemesi `test_tumu` seçti. Paralel koşum eki gereği `make test_secili`, tam takım, geniş takım ve dayanıklılık takımı çalıştırılmadı. Teslim takımını entegrasyonda Claude çalıştıracak.

Sürücü hedefleri için `make -j1 -f Makefile -f tests/drivers/Makefile.drivers HEDEF`, kök kapılar için `make -j1 HEDEF` kullanıldı. Aşağıdaki süreler saniyedir.

| Hedef | rc | Süre |
|---|---:|---:|
| `calistir_yerlesim164` | 0 | 2,21 |
| `calistir_kural_sabotaj` | 2 | 1393,86 |
| `calistir_dalga30_x86` | 0 | 82,7 |
| `calistir_dalga36_kripto` | 0 | 2,33 |
| `dilkural134_ornekleri` | 0 | 195,4 |
| `calistir_sabotaj158` | 0 | 4,94 |
| `calistir_kapi_kayit` | 0 | 1,6 |
| `calistir_kapi_kapsam` | 0 | 3,41 |
| `calistir_kapi_butcesi` | 0 | 16,84 |
| `calistir_uretilenler` | 0 | 10,41 |
| `calistir_chatgpt_kopru` | 0 | 192,37 |
| `calistir_belge_baglari` | 0 | 3,62 |
| `calistir_belge154` | 0 | 12,74 |
| `lint` | 0 | 8,53 |

## Ara ölçümler ve ek havuz

- İlk konum onarımından sonraki erişim koşumu tema dönüşünde, ESP kopyası durum satırında, Düzenle kayıtsız kapanışta, F7 ve IR ise numara ayracında durdu. Bu adımlar düzeltildikten sonra hedefler yeniden çalıştırıldı.
- Masaüstü Yardım için ilk deneme bayat harita önkoşulunda durdu. Tek başına konuk denemesi ve üretilen haritalar yenilendikten sonraki olağan make koşumu ayrı tutuldu.
- Ek olarak takvim, dosya işlemleri, PNG pano, oturum kaydı ve sürükle bırak denendi. Oturumda kayıt boyutu, CRC ve bozuk kayıttan geri dönüş de kontrol edildi. PNG panonun ilk taban tekrarı güncel modül yüklediği için ölçümden çıkarıldı. Sürükle bırakta Dosyalar, düzenleyicinin durum satırını örttüğü için belge öne alındı. **C164-002 açık**. Asıl konukta satır numarası payı kayboluyor (rc 2, 71,83 sn). Yalnız geçici konuk kopyasında görünüm durumunu koruyunca aynı sınama geçti (rc 0, 80,74 sn).
- Dalın adı ve tabanı korundu. Yalnız sürücü kapıları, yüzey haritası ve bozma envanteri üretildi. 65 üretilen dosya güncel. 158. dalga tarayıcısı 807 kayıt ve 83 çözülemeyen kalıp bildirdi, tekillik hatası kalmadı. Ürün, derleyici, kök Makefile ve iş akışlarında değişiklik yok.
