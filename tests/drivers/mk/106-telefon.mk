ifndef TELEFON106_DAHIL
TELEFON106_DAHIL := 1

# Telefona kopyalanacak tek dosya. Yayınlamaz. calistir_telefon aynı üreticinin paketini açıp baslat.sh ile koşar.
TELEFON_PAKETI := $(BUILD)/telefon/kemgu-telefon.tar.gz
.PHONY: telefon_paketi
telefon_paketi: calistir_kem_os_arm $(BUILD)/kemgu$(EXE)
	@$(D102_KONAK) konak tools/telefon $(D102_YOLLAR) -- tools/telefon/telefon_paketi.py $(TELEFON_PAKETI)

# Telefon kılavuzundaki komutlar bu makinede açılır. Telefonda sınama değildir.
.PHONY: calistir_telefon
test_tumu: calistir_telefon
kapi_sinifi_arm-qemu: calistir_telefon
calistir_telefon: export KEMGU_ELF_ONBELLEK := 1
calistir_telefon: calistir_kem_os_arm $(BUILD)/kemgu$(EXE)
	@$(D102_KONAK) yalniz:aarch64 tools/telefon $(D102_YOLLAR) -- tests/qemu/telefon.py

# Boşta uyku ve kesmeyle uyanma. Ölçü konuğun tur, uyku ve tık sayaçlarıdır, konak süresi değil.
.PHONY: calistir_arm_bosta106
test_tumu: calistir_arm_bosta106
kapi_sinifi_arm-qemu: calistir_arm_bosta106
calistir_arm_bosta106: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_bosta106: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/bosta106.kem
	@$(D102_ARM) tests/qemu/bosta106.py build/codegen$(EXE)

# ARM64 kabuğunun HTTP sunucusu art arda bağlantı kabul eder. Ölçü QEMU'nun kaydettiği kesitlerdir, süre değil.
.PHONY: calistir_arm_http111
test_tumu: calistir_arm_http111
kapi_sinifi_arm-qemu: calistir_arm_http111
calistir_arm_http111: calistir_kem_os_arm
	@$(D102_ARM) tests/qemu/http111.py

# Seriden Ctrl+C ön plandaki ELF'i keser (G242). Kabuk, arka plan işleri ve ham olay isteyen uygulama etkilenmez.
.PHONY: calistir_arm_kesme111
test_tumu: calistir_arm_kesme111
kapi_sinifi_arm-qemu: calistir_arm_kesme111
calistir_arm_kesme111: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_kesme111: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/kesme111.kem
	@$(D102_ARM) tests/qemu/kesme111.py build/codegen$(EXE)

# Durana dek çalışan sunucular istek başına bellek büyütmez (G243). Ölçü konuğun yığın ve çerçeve sayaçlarıdır.
.PHONY: calistir_hizmet111
test_tumu: calistir_hizmet111
kapi_sinifi_x86-qemu: calistir_hizmet111
calistir_hizmet111: export KEMGU_ELF_ONBELLEK := 1
calistir_hizmet111: calistir_kem_os_arm $(X86_KAHIN_ON) $(BUILD)/codegen$(EXE) test/kullanici/sunucu.kem
	@$(D102_ARM) tests/qemu/hizmet111.py build/codegen$(EXE) aarch64
	@$(D102_KONAK) yalniz:x86_64 $(D102_YOLLAR) -- tests/qemu/hizmet111.py build/codegen$(EXE) x86_64
endif
