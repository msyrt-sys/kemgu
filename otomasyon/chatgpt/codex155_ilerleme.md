# Dalga 155 · yerel ilerleme

Taban 766ed454, codex/dalga155. 29.12.2026, başlangıç yaklaşık 06.47 TSİ.
Her bölümde seçici önce çalıştırma olmadan incelenir. Seçim tam takım
veya QEMU içerirse paralel koşum kuralına göre yalnız izinli kapılar koşar.

- [x] A · 58 alt madde, 39 otomatik, 16 fiziksel, 3 kullanıcı kararı.
  Tarif ve sayı karşılaştırması [bulgularda](../../docs/drivers/codex155_bulgular.md).
  `make -j2` ile cli_kahin 51 senaryo, rt_kahin 118 satır, dil_tanimi 40/117,
  anahtar_kelime_kapisi 46. Dört rc 0, atlama yok. Sonuçlar takım dosyasında.
  `python3 -B tools/kapi/kapi_secici.py --taban 766ed454` üç eşlenmemiş
  dosyadan test_tumu seçti, bu yüzden test_secili yürütülmedi.
- [x] B · Tek komut, JSON ve Markdown üretimi denendi. Depo ölçümünde
  yalnız H1.3, H1.5 ve H2.1 karşılandı. H2.2 yeşil kapıya karşın açık.
  Seçici taban 766ed454 ile yeniden test_tumu seçti, çalıştırılmadı.
  İzlenen tablo kapının kaydı tamamlanınca son ayrı üretim commit'inde.
