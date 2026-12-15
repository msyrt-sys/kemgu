#!/usr/bin/env bash
# [D-963] C45-004: kullanıcı ELF'inde metin eşitliği (`kdl_metin_esit`) bağlanabilmeli.
# Kullanıcı ELF'i ayrı bağlanır (linker/user-x86_64.ld); çekirdek runtime'ındaki yardımcıyı göremez.
# İki derleyiciyle `surec_elf.py` (çözümsüz sembol denetimi dahil). Yardımcı yokken `ld.lld: undefined
# symbol: kdl_metin_esit` ile düşer (ölçüldü). Semboller iç bağlantılı → `nm` tanımı göstermez.
set -u
. test/calisma_dizini.sh
TMP=$(calisma_ac build/kullanici_metin) || exit 1
calisma_izle "$TMP"
hata=0
for der in build/kemgu${EXE:-} build/codegen${EXE:-}; do
    ad=$(basename "$der")
    if ! python3 tests/qemu/surec_elf.py "$TMP/$ad.elf" --kaynak test/kullanici/metin_esit.kem --derleyici "$der" > "$TMP/$ad.log" 2>&1; then
        echo "  ❌ $ad: kullanıcı ELF'i bağlanamadı"; sed -n '1,8p' "$TMP/$ad.log"; hata=1; continue
    fi
    echo "  ✅ $ad: metin_esit.kem bağlandı (çözümsüz sembol yok)"
done
echo "=== kullanıcı ELF metin eşitliği: $([ $hata = 0 ] && echo GEÇTİ || echo BAŞARISIZ) ==="
exit $hata
