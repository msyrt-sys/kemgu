# Dalga 131 ilerlemesi

Taban `31278a4d`, dal `codex/dalga131`. Yerel koşum, 28.12.2026. KEMGU ikilisi ve konak dosyası hazırdı. Make çağrılarında en çok iki iş ve mevcut `selfhost/konak.kem` için `-o` kullanıldı. QEMU, imaj, tam ve geniş takımlar çalıştırılmadı.

- [x] A1 · 20.30–20.35 · ARM64, BIOS, üç UEFI, iki mimaride olağan ve tahliyeli ELF ile konak. 157 çalışma zamanı simgesi. İlk sayımda yalnız konakta yayılan yardımcılar için declare bulunduğundan yanlış eksik sayılan hücreler A2’de düzeltildi.
- [x] A2 · 20.36 · `python3 -B tools/kapi/hedef131.py --matris` 7,50 s, 137 dil adı, 88 normal imza × altı derleme kipi. Düzeltme öncesi 409 B hücresi, çekirdekte en az bir kez eksik 91 simge. `kapi_secici.py --taban 31278a4d` yalnız test_tumu seçtiğinden paralel koşum eki uyarınca çalıştırılmadı. Üretilen belge en sonda.
- [x] B3 · 20.40 · `make -j2 -o selfhost/konak.kem -f Makefile -f tests/drivers/Makefile.drivers calistir_hedef131` geçti. İlk koşum 168 birim 32,99 s, SMP ekleri ve konuk derleyiciyle 173 birim 35,09 s. Ham IR, güçlü tanım, C tarifleri, çağrı ve declare imzası ölçüldü.
- [x] B4 · 20.41 · Matris 10,76 s. 43 modül, yalnız jenerik gövdeler için somut çağrı. `calistir_chatgpt_kopru` kart + 322 test, atlama 0.
