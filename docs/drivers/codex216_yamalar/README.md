# Çalışma zamanı ve sahiplik sınırları

## C216-001 · Panikte katılma

C216-001.kem için `build/kemgu --llvm` çıktısını clang ve
`build/kdl_runtime.o` ile bağlayıp sınırlı süreçte çalıştırdım.
Standart hata `C216-001` ve `PANIK: sifira bolme`, dönüş SIGABRT (-6).
Bir işçinin birleştirmesi tamamlanamadı, `katildi` çıkmadı. DT-ES-001 ile
uyumlu. Bu bir derleyici kusuru değildir. Dört koşucunun üçünün de
başlatıldığı çağrıda süreç durmadan önce üç katılmayı garanti etmek için
çalışma zamanında görev hatasının üst göreve iletilmesi ve bekleyen kanal
uçlarının uyandırılması gerekir. Bugün geri kazanılabilir hataları değer
olarak dönüp katılmadan sonra işleyin. Başlatma reddi ayrıca sınanıyor.

## C216-002 · Salt okunan girdi

`build/kemgu --check docs/drivers/codex216_yamalar/C216-002.kem`
DRF008 ile 1 verir. G614'teki L002'nin başvurulu biçimidir. Dondurma
başvuruyu göreve taşınabilir yapmıyor. Derleyicide bütün takma adlardan
yazmayı son katılmaya kadar dışlayan bir sahiplik kanıtı gerekir. Şimdiki
çözüm ayrı depoya kopyalamaktır. 1024 × 1024 tam32 sağ matriste dört
koşucunun üç ek kopyası 3 × 1024² × 4 = 12 MiB tutar. Bu, olası veri
hareketi kazancıdır. Süre kazancı ölçülmedi.
