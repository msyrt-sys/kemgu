# Dalga 43 ilerlemesi

## 1 — Kare profili

- Spark üzerinde x86_64 QEMU/TCG, 1280×800 çözünürlük, sekiz terminal ve 12 sürükleme karesi kullanıldı. TSC örnekleri girdi çözme, pencere düzeni, arka tampon çizimi ve GOP sunumunu ölçüyor. Girdi bekleme süresi örneğe dahil değil. QMP, grafiğin sahibi olan süreçteki son tamamlanmış karenin tablosunu fiziksel bellekten okuyor. [QEMU örneği](dalga43_ekranlar/01_profil.png)
- Profil, kâhinin ürettiği ölçüm ELF'inde etkin. Normal ELF'te profil sembolleri ve `rdtsc` yok. Profil öncesi ve profil kapalı ELF'lerin `.text` bölümleri her iki derleyicide de bayt düzeyinde aynı.
- `make -f tests/drivers/Makefile.drivers dalga43-profil` bağımsız piksel kâhinini ve açık profilde dört aşamanın da pozitif olmasını denetler. Sunum ölçümünü sıfıra sabitleyen mutasyon C ve öz derleyicide ilk karede yakalandı. Günlükler `build/dalga43/profil-*.log` altında.
- Üç koşumda kapalı/açık medyanları C için sırasıyla 72,6 ve 65,3 ms, öz derleyici için 189,9 ve 193,6 ms. Bunlar QMP ekran dökümü dahil konak süreleri. Son karede iki derleyicinin 1280×776 çalışma alanları eşit. Tam ekran örneklerinde görev çubuğu saatinin son rakamı farklı.
- ChatGPT köprüsünün 228 testi, sürücü lint hedefi ve kapı-yüzey haritası geçti.
- `make bootstrap` bu revizyonda tanımlı değil. `make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o` başarılı.
