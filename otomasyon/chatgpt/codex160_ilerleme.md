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
