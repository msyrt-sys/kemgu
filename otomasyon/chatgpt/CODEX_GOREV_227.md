# CODEX GÖREVİ 227 — Ağ hızı: şifreli aktarımda AES ve TCP

**1.0 ölçütü: H0 / H5**.

**Neden:** SSH aktarımının %74'ü AES'in bit bit alan çarpımında geçiyor (G641). TCP'de paket başına bağ yapısı kopyalanıyor (G672); gecikmeli onay ve alış penceresi büyütme yapılmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce LOOP.md içinde yalnız G641, G672, G720 satırları (`grep -n`), `docs/drivers/codex213*`, `tests/aktarim213/`, `drivers/blok/aes_xts.kem`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**SABİT SÜRE:** gizli değere bağlı dal, gizli indisli tablo ve gizliye bağlı döngü sayısı YASAK. Bilinen yanıt vektörleri aynı kalır. İşlemci komutu kullanılırsa varlığı açılışta bir kez denetlenir, yazılım yolu aynı sonucu verir.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/disk/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga227` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/blok/aes*`, `drivers/ag/**`, `test/ornekler/kem_os_*ag*`, `test/ornekler/kem_os_x86_ks_ag*`, `tests/ag227/**`, `tests/drivers/mk/227-*.mk`, `docs/drivers/codex227*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/227-*.tsv`, üretilen haritalar.

1. Ölçüm: SSH ve TLS alma/gönderme (komut/bayt), AES blok, CTR/GCM, ChaCha20-Poly1305; ARM64 ve x86_64 konuk; Linux OpenSSL yazılım yolu ile oran (kuruluysa).
2. AES: bit dilimli sekiz blok ya da eşdeğer sabit süreli kurulum; anahtar açılımı bağ başına bir kez.
3. GHASH/Poly1305: geniş çarpım, sabit süreli.
4. TCP: paket başına yapı kopyasını kaldır; gecikmeli onay (RFC 1122/5681 sınırlarıyla), alış penceresi ölçekleme; kayıp ve sırasız paket davranışı değişmez.
5. Uçtan uca: 16 MB SSH ve düz TCP aktarımı önce/sonra.
6. Kapı `calistir_ag227` (60 sn): komut tavanı, vektörler, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C227-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex227_yamalar/`.

Kapanış: `docs/drivers/codex227_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex227_ilerleme.md`, envanter `docs/drivers/codex227_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_ag227 calistir_aktarim213 calistir_ag104 calistir_ag105 calistir_ag199 calistir_ct_bariyer calistir_kripto_kosum calistir_kem_os_arm_ag calistir_arm_oturum104 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
