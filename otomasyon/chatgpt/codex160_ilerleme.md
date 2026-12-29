# Dalga 160 · codex/dalga160

Taban `2f147f5bb`, başlangıç 29 Aralık 2026 09.14 TSİ. Paralel koşum ekine göre
tek QEMU ve en çok iki yapım işi. Bölüm seçimlerini önce
`python3 -B tools/kapi/kapi_secici.py --taban 2f147f5bb` ile denetledim.
Tam takıma düşen seçimlerde yalnız bölüm kapılarını koştum.

1. 09.17 · Taban istemcisi 7/7 geçti. Yeni sınamalar eski istemcide
   “beklemeyen belgeye yayın kayboldu” ve “ana.kem tanıları” ile kırmızı.
   Açık belge kimliği, kapatma, silme, bilinmeyen URI ve sürüm denetimi
   sonrası `node --test tests/lsp153/istemci.test.js` 8/8. Seçim tam takım.
2. 09.18 · Kaydetme öncesi ikinci kırmızıda trafikte didClose/didOpen
   görüldü. İstemci didSave desteğini bildiriyor ve save/includeText
   yanıtını izliyor. Sayısal 2 ile ek bildirim yok. Node 9 birim + 1
   gerçek oturum geçti. Seçim tam takım.
3. 09.20 · Gerçek sunucuda 30 belge ve iki hızlı değişiklikte yalnız son
   durumu okumak geçici yanlış temizlemeyi kaçırdı. Yayın geçmişi önce
   “eski tüketici yayını yeni düzenlemeye karıştı” ile düştü. Oturum
   sırası korunduğunda 11/11 geçti. Doğrudan ve dolaylı tüketici,
   disktekinden farklı metin, tek kayıt, 0 kapatma ve 0 yeniden açma,
   zorla durdurma sonrası yeni süreçte 30 açma doğrulandı. Seçim tam takım.
4. 09.21 · `python3 -B tools/surum/vsix.py editor/kemgu.vsix` ile iki
   üretim aynı (22.314 bayt). `make -j1 -f Makefile -f tests/drivers/mk/153-editor.mk calistir_editor153`
   geçti. Depodaki VSIX geçici kurulumda açıldı. Gerçek sunucu ile 10
   değişiklikte kayıt öncesi ve sonrası iki URI ayrı ayrı doğrulandı.
   Kılavuzdaki iki komut ve üç LSP oturumu geçti. Seçim tam takım.
5. 09.25 · Tabanda üretilmiş yüzey haritası bayat. Kök hedef bu
   önkoşulda durdu. Aynı tarifin `SUREC_KAHIN=belge15_kahin bash test/bm_x86_surec_harness.sh`
   adımı tabanda 507,936 sn, pencere, 8 kaynak ve 178 komut geçti.
   Ortak kâhin zaten güncel (3af4ca46a). Ölçülerden türetilen çizim ve
   ilk piksel farkı tanısı eklendi. İki örnek karenin önceki ve yeni
   özeti aynı. Bağımsız piksel sınaması 2/2, sabotaj146 geçti. İlgili QEMU
   kapılarının sıralı koşumu başladı. Seçim tam takım.
6. 09.25 · `python3 -B tests/lsp160/boz.py` dört ayrı değişikliği
   beklenen iletiyle yakaladı (her biri rc=1). Çok satırlı unittest
   farkına bağlanmamak için piksel hatası konumla ve iki renkle yazılıyor.
   `python3 -B tests/lsp153/sabotaj.py` 13/13. Seçim tam takım.
7. 09.26 · `calistir_duzenleyici160` 9,672 sn, 11 Node, 3 paket
   (içinde 1 kurulu uzantı), 2 piksel, 4 bozma. QEMU yok. Dalga 82'de
   silinen `calistir_lsp_test` adına güncel kâhini bağladım, 58/58.
   `calistir_kapi_kayit` 969 farklı kapı, `calistir_kapi_kapsam`
   631/631, `calistir_kapi_butcesi` 337 kısa kapı, 250 QEMU bellek kaydı.
   Koşucu birimlerinde 58 testten yalnız shellcheck gerektiren sınama
   atlandı (araç yok). Yeni harita ile seçici artık 10 kapı seçiyor.
   Tek QEMU ve son harita yenilemesi nedeniyle seçili koşum kapanışta.
- Ek deney 09.28 · Görevde ayrı bir ek havuz bulunmuyor. Gerçek sunucuda
  araya sorgu koymadan iki belgeye 100 değişiklik daha gönderdim. İlk
  aşamada 105 didChange, 1 didSave, 0 didOpen ve 0 didClose. Çökme
  sonrasında diskte silinen komşu için 29 belge kaldı ve tüketici T040
  aldı. Aynı tamponu kaydedince 30 belgenin tamamı temiz. Geçti.
- 09.57 · İlk dalga41-durum koşumu görev çubuğu karşılaştırmasında
  kırmızı. İki sekmenin kapladığı alan ve tek sekmede yüzde yazısı rengi
  düzeltildi. İki dolulukta 32'şer örnek ve ikinci pencereyi kapatan ek
  QEMU deneyinde disk %2/%40, bellek %33 geçti. Üç piksel testi ve
  dört bozma yeşil. Köprü 164,827 sn, kart ve 322 test geçti.
