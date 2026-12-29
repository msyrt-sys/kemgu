# Dalga 179 ilerleme notu

Taban c33f5e2a8, yerel codex/dalga179 dalı. Paralel koşum eki gereği yalnız dar kapılar, tek işli make ve yerel QEMU. Tam takım entegrasyonda.

## 1. Masaüstü

- Taban calistir_hizos173 geçti (35 ölçüm, 8 olumsuz kontrol). calistir_hiz179 geçti (47 sn). Fare, sürükleme, tuş ve kaydırmada sırasıyla 28, 32736, 512 ve 17472 piksel. Dört RGB özeti aynı.
- 2048 olayda her piksel tam çizime eşit. Geçici kopyada karışık karenin karşılaştırmasını kaldırınca çıkış 12. Eski sunum piksel sınırını, taşımasız deneme gövde sınırını aştı.
- test_secili TABAN=c33f5e2a8 içinde calistir_arm_masa103, calistir_chatgpt_kopru ve calistir_kapi_kayit geçti. calistir_uretilenler eski KAPI_YUZEY_HARITASI.md yüzünden durdu. Üretilenler kapanışta tek seferde yenilenecek.
