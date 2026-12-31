# CODEX GÖREVİ 283 — Birikmiş küçük sistem bulguları

**1.0 ölçütü: H5**.

**Neden:** Sürücü ve uygulama dalgalarında kapsam dışı kaldığı için açık bırakılan küçük bulgular var: ARM64 PrintScreen (C278), FAT dizin sektör sınırı (C281), geçici soket tamponu (C271-003), aynı boy ve zamanla değişen dosya (C268).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex216_bulgular.md` … `docs/drivers/codex281_bulgular.md` içindeki sistem bulguları.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Kripto, sahiplik, çekirdek bellek ayırıcısı ve sayfa tablosu bulgularını uygulama; `Claude` diye işaretleyip listele. x86 masaüstü imajı 1.572.864 bayt sınırında, kalan yeri ölç ve en çok yarısını kullan.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga283` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `drivers/**` (kripto hariç), `test/kullanici/**`, `runtime/kullanici/**`, `tests/kusur283/**`, `tests/drivers/mk/283-*.mk`, `docs/drivers/codex283*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/283-*.tsv`, üretilen haritalar.

1. Açık bulguların tablosu ve bugün yaşayıp yaşamadığı.
2. Yaşayan küçükleri düzelt; her biri ayrı commit ve tanıkla.
3. İki mimaride davranış eşitliği.
4. Kalanların büyüklüğe göre sırası.
5. İmajdan kullanılmayan kod: en büyük on aday, güvenle çıkarılanlar.
6. Kapı `calistir_kusur283` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C283-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex283_yamalar/`.

Kapanış: `docs/drivers/codex283_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex283_ilerleme.md`, envanter `docs/drivers/codex283_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kusur283 calistir_dosya281 calistir_klavye278 calistir_arac271 calistir_masa248 calistir_masa254 calistir_x86_masa100 calistir_kem_os_arm calistir_yol166 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
