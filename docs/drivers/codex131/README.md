# Çekirdek ve kullanıcı çalışma zamanı denetimi

Depo kökünde hazır bir `build/kemgu` ile hızlı denetim, olumsuz örnekler ve karşılaştırma için aşağıdaki komutlar kullanılabilir.

```sh
make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_hedef131
make -j2 -f Makefile -f tests/drivers/Makefile.drivers hedef131-kanit
python3 -B tools/kapi/hedef131.py --matris > build/hedef131.md
diff -u docs/drivers/codex131_matris.md build/hedef131.md
```

İlk iki hedef sürücü alt yapımında tanımlı. Kök takımda `calistir_surucu_konak` içindeki `calistir_mmio_mock_test` üzerinden de çalışırlar. Hızlı denetim yalnız ham LLVM IR üretir. Bir eksik bulunduğunda hedefi, çağıranın kaynağını, işlevi ve eksik simgeyi yazar.

```text
ARM64/ana stdlib/regex.kem (stdlib.regex.ara) → kdl_metin_baytlari_r güçlü tanım yok
```

## Hangi kaynaklar denetleniyor?

- GNU make tariflerinden birleşim sırası, hedef seçenekleri ve bağlanan C nesneleri okunur. C tanımları gerçek hedef ve önişlem seçenekleriyle Clang IR’ından alınır. BIOS ve UEFI betiklerinin kaynak seçimleri ayrıca izlenir.
- ARM64 deneylerinin girişleri ayrı adlara çevrilir. Aynı çekirdek üzerinde bir kez derlenirler. Çalışma zamanı tanımı getiren bir deney bu gruba kabul edilmez. Kâhinlerin ürettiği sayısal çalışma parametreleri için örnek sabitler kullanılır.
- ELF kalıbının eşleştiği programlar ve bağımsız test girişleri için `surec_elf` kaynak birleştiricisi kullanılır. Gömülü IR çalışma zamanı ve konuk derleyicisinin ek birimleri de denetlenir. Son ELF’in içerik kontrolü ve önyükleme ayrı aşamalardır.
- Kullanılmayan bir bildirim tek başına çağrı sayılmaz. Gerçek çağrılar, alınan işlev adresleri, bildirim ve güçlü tanım imzaları karşılaştırılır. Zayıf veya birime özel bir tanım dışarıya hizmet sağlamaz. T002 durumunda ikinci geçiş yalnız tanıyı zenginleştirir.
- Bu denetim çalışma zamanı simgelerine odaklanır. Genel bağlayıcı, donanım davranışı, ELF izin listesi ve çalışma sırasında oluşturulan bütün program varyantları kapsam dışındadır. Kayıtlı bağımsız UART örneğinin olumsuz beklentisi [bulgularda](../../../otomasyon/chatgpt/codex131_bulgular.md) açıklanıyor.

## Kanıtların sınırı

Olumsuz örnekler kaynakların ve tariflerin geçici kopyalarını değiştirir. Linux karşılaştırması çekirdek IR’ındaki yeni gövdeleri konakta çalıştırır. C kâhini gerçek çalışma zamanı kaynaklarından gelir. ASan için KEMGU gövdeleri de işaretlenir. Seri hat ve MMIO için konak tamponları kullanılır. Bellek tükenmesi ayrı süreçlerde karşılaştırılır. Bu karşılaştırma çekirdek ayırıcısının tamamını sınamaz.

[Matris](../codex131_matris.md) belirli bir programın çağrılarının ötesinde, yeni bir programın kullanabileceği simgeleri de gösterir. Derleyici için [ret önerisi](hedef-ret.patch) ayrı incelemeye bırakıldı.
