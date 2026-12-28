# Dalga 118 · H3

Taban 97dbe635 (görev 5ecfb5ff), aarch64. Başlangıç 14.27 TSİ.
Başlıkta 15, listede 16 farklı kayıt var. İzlenen derleyiciye dokunulmadı.
Her yama ayrı kopyada sınandı. Taban aynı deneyi yamasız çalıştıran karşı kontroldür.
“Eşit” iki IR kuşağının bayt eşitliği ve altı dizindeki 1.622 --check çıktısında
(rc, stdout, stderr) sıfır fark demektir. G006 33, L002 49, T008 7 dosyada görüldü.
ASan sonuçları hem IR tanımlarına sanitize_address eklenerek hem çalışma zamanı
araçlanarak ölçüldü. Geçerli ikizler için 42 iki çalıştırmada da beklenen çıkıştır.

- 14.31 · [G274](codex118/G274.md) · İki clang hatası → T020, ikiz 42, eşit.
- 14.31 · [G284](codex118/G284.md) · D-1239 tabanda etkin, T003 ve ikiz 42. Yama yok.
- 14.34 · [G298](codex118/G298.md) · G42 → ASan 42, ikiz 42, eşit.
- 14.34 · [G299](codex118/G299.md) · Tanımsız @deref* → ASan 42, ikiz 42, eşit.
- 14.35 · [G272](codex118/G272.md) · Üretimdeki G42 denetime taşındı, ikiz 42, eşit.
- 14.35 · [G257](codex118/G257.md) · Geçersiz extractvalue → ASan 42, ikiz 42, eşit.
- 14.37 · [G264](codex118/G264.md) · T001 ve çift simge → 42, ikiz 42, 10 ret, eşit.
- 14.37 · [G265](codex118/G265.md) · T001 → 42, ikiz 42, 10 ret, eşit.
- 14.37 · [G296](codex118/G296.md) · L002 → 42, ikiz 42, 10 ret, eşit.
- 14.37 · [G297](codex118/G297.md) · İki T001 → 42, ikiz 42, 10 ret, eşit.
- 14.37 · [G285](codex118/G285.md) · D-1238 etkin. İki kabul 42, yama yok.
