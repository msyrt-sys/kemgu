# CODEX GÖREVİ 157 — G6'da tek açılış, on iki kanıt

**1.0 ölçütü: H5 ve H6** (`tools/kabul/olcut.tsv`, `tools/kabul/fiziksel.tsv`).

**Neden:** H5.1–H5.4, H5.6–H5.9, H6.1, H6.2 ve H6.5 "fiziksel kayıt bekleniyor" ya da "imaj bilinmiyor" diyor. Araçların parçaları var (`tools/g6/kabul.py`, `tools/g6/dayanim.py`, `docs/drivers/codex120_g6_kosu.md`) ama hiçbiri sonucu ölçüt tablosunun beklediği kayda çevirmiyor ve hepsi ayrı açılış istiyor. Fiziksel koşuyu Claude yapacak; sen betiği hazırlayıp sanal makinede kanıtlarsın.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `tools/kabul/durum.py`, `tools/kabul/kanit.py`, `tools/kabul/olcut.tsv` (dalga 156'nın). `fiziksel.tsv`e satır EKLEME: gerçek ölçüm yapılmadan kayıt yazılmaz; satırı betik önerir, ayrı dosyaya yazar. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga157` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme.
**G6'ya, AMT'ye, PXE sunucusuna, 10.57.0.0/24'e BAĞLANMA.** Betik gerçek adresleri yalnız komut satırından alır; testler yalnız QEMU'nun kullanıcı ağında ve 127.0.0.1'de koşar. Kimlik, parola ya da seri numarası yazan satır yok; AMT işlemi betiğin dışındadır (insan ya da Claude açar).
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU tek tek, tam takım yok.
**KAPSAM:** `tools/g6/**`, `tests/g6_157/**`, `tests/drivers/mk/157-g6.mk`, `docs/drivers/codex157*`, `docs/drivers/codex120_g6_kosu.md`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/157-*.tsv`, üretilen haritalar.

1. Tablo: her madde için G6'da ne ölçülecek, hangi işaret ya da sayı geçti sayılır, hangisi tek açılışta sessizce (ses ve disk yazması olmadan) yapılabilir, hangisi insan eli ister (USB tak, fare oynat).
2. `tools/g6/tek_kosu.py`: seri çıktı (dosya ya da soket) ve ağ adresi alır; açılmış KEMGU-OS üstünde sırayla koşar, her maddeye geçti/kaldı/ölçülemedi yazar. İmajın commit'ini konuktan okur; okuyamazsa madde "imaj bilinmiyor" kalır. Yarıda kesilirse o ana kadarkini korur, kaldığı maddeden sürer.
3. İnsan eli isteyen maddeler ayrı kısa liste: tek satır yönerge, bekleme, sonuç. Kullanıcı yapmazsa "ölçülemedi".
4. Yazma yasağı (H5.6): açılıştan önce ve sonra konuktan okunan yazma sayaçları; sayaç yoksa bunu C157-xxx yap, varmış gibi davranma.
5. H6.1/H6.2/H6.5: ekran karması konuktan (seri ya da ağ üzerinden) alınır, var olan kâhinle karşılaştırılır; 8 saatlik oturum için süre parametresi, kısa prova 5 dakika.
6. Çıktı: `build/g6_kosu/<commit>/ozet.md`, `kayit_onerisi.tsv` (fiziksel.tsv biçiminde), ham günlük. Aynı günlükten aynı özet çıkar.
7. QEMU provası: UEFI imajı, NVMe'siz ve NVMe'li iki makine, kullanıcı ağı. Bilerek bozulan 12 durum: eksik işaret, eski commit, kopan ağ, yazılan disk, donuk ekran, yarım günlük, sahte geçti satırı…
8. Kapı `calistir_g6_157` (3 dakikadan az, yalnız kayıtlı günlük ve sahte sunucu), uzun prova ayrı hedef. `codex120_g6_kosu.md` bu betiği anlatacak biçimde kısalır.
9. `codex157_ilerleme.md`, `docs/drivers/codex157_bulgular.md`. `calistir_g6_157 calistir_kabul155 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
