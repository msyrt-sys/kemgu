# Dalga 227 kapanışında yeniden üretilen iki sorun

## C227-001 · ARM64 LLVM kullanıcı aracının son bölümü havuzla çakışıyor

En küçük tekrar yalnız kullanıcı ELF'ini bağlar. Kurulu `build/codegen` ve
LLVM araçları yeterli. QEMU, ağ ve disk imajı gerekmez.

```sh
PYTHONPATH=tests/qemu:tools /home/msyrt/sinirli.sh python3 -B - <<'PYTHON'
from pathlib import Path
from tempfile import TemporaryDirectory
from dalga53_arm_llvm import GIRIS, elf_derle
with TemporaryDirectory(dir="build") as d:
    elf_derle(Path(d), "build/codegen", GIRIS)
PYTHON
```

ARM64 Linux, clang ve lld 18.1.3. `calistir_kem_os_arm_ag` içinde ağ, kabuk,
masaüstü ve belirteç deneyleri geçti. Sonraki adımda `dalga53_arm_llvm.py`
içindeki `elf_derle` yüklenebilir bölümlerin havuzdan önce bittiğini doğrularken
durdu. Salt okunur bölüm sonu 0x5411fecf. Sayfa hizalı RW bölümünün aralığı
[0x54120000, 0x54120060). Havuz 0x54120000 adresinde başlıyor.

Araç ve sürücü girdilerini `c80b60498` kaynaklarından bellekte birleştirip
hata dizinindeki iki kaynakla bayt bayt karşılaştırdım. Konak şablonu, iki C
girdisi, bağlama betiği ve ilgili deney betikleri de aynı. Aynı nesnelerle
yeniden bağlama ve ayrı dizinde sıfırdan araç derlemesi birebir aynı ELF'i verdi. Bu program ağ sürücülerini almıyor.

Yama önerisi olarak `runtime/mimari/arm64/kullanici/kem_llvm.kem` içindeki
`KAT_LLVM_HEAP` başlangıcını bir sayfa ileri, 0x54121000 adresine taşımayı
ve üst sınırı korumayı öneriyorum. Böylece .bss için ayrı sayfa kalır.
Havuz 4096 bayt küçüleceği için en büyük derleme örnekleriyle kapasiteyi
yeniden ölçmek gerekir. Bölüm ve yazma izinleri denetimi korunmalı.
Bu değişiklik kapsam dışında ve uygulanmadı.

## C227-002 · Yerel işlev çağrısında örtük bölge parametresi eksik

[En küçük örnek](C227-002.kem.in) yalnız `oku_u8` adını içeri alır.
Modülde ayrıca `bayt_esit` adlı çıplak işlev var. Örneğin kendi
`bayt_esit` işlevi çıplak değil. Üretilen IR'ı çalıştırmadan karşılaştırmak için
depo kökünde şu komutlar yeterli.

```sh
cp docs/drivers/codex227_yamalar/C227-002.kem.in build/c227-002.kem
/home/msyrt/sinirli.sh build/kemgu --llvm build/c227-002.kem | grep '@bayt_esit('
```

Tanım üç parametre alıyor. Çağrı iki parametre gönderiyor.

```llvm
define internal i1 @bayt_esit(ptr %rho, ptr %a0, ptr %a1) {
  %9 = call i1 @bayt_esit(ptr %7, ptr %8)
```

`calistir_chatgpt_kopru` içindeki `tests/drivers/ortak/utf8_test.kem`
bu biçimde 139 koduyla durdu. Test, UTF-8 ve ortak bayt modülleri tabanla
aynı. Geçici kopyada yerel adı `yerel_esit` yapınca küçük örnekte üç parametre
çıktı. Aynı ad değişikliğiyle özgün UTF-8 testinin tamamı 0 döndü.

Yama önerisi olarak çağrının örtük bölge parametresine ilişkin kararı
çözümlenmiş simgenin kendi çıplaklık niteliğinden üretmek gerekir.
Yerel ve modül işlevleri aynı kısa adı taşıdığında tanım ile çağrıdaki
parametre sayısını sınayan bir gerileme testi eklenmeli. Derleyici ve
`tools/codex/b1.py` üreteci değiştirilmedi.
