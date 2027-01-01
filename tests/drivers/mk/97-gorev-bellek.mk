# [D-1060] G110 · dil görevlerinde ayırıcı, genel bölge ve görev bölgesi: üretim çekirdeği + sık kesme + sabotaj.
ifndef GOREV_BELLEK_DAHIL
GOREV_BELLEK_DAHIL := 1

.PHONY: calistir_bm_arm_gorev_bellek calistir_bm_x86_gorev_bellek
test_tumu: calistir_bm_arm_gorev_bellek calistir_bm_x86_gorev_bellek
kapi_sinifi_arm-qemu: calistir_bm_arm_gorev_bellek
kapi_sinifi_x86-qemu: calistir_bm_x86_gorev_bellek

calistir_bm_arm_gorev_bellek: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/bm_a64_start.o
	@python3 -B tools/kapi/konak.py yalniz:aarch64 tests/qemu tools -- tests/qemu/gorev_bellek_kahin.py arm

calistir_bm_x86_gorev_bellek: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py yalniz:x86_64 tests/qemu tools -- tests/qemu/gorev_bellek_kahin.py x86

# [D-1810] Sistem çağrısı, dosya, ELF ve zaman sınırları: üretim çekirdeği + konuk + her onarımı geri alan bozma.
.PHONY: calistir_bm_arm_sinir calistir_bm_x86_sinir
test_tumu: calistir_bm_arm_sinir calistir_bm_x86_sinir
kapi_sinifi_arm-qemu: calistir_bm_arm_sinir
kapi_sinifi_x86-qemu: calistir_bm_x86_sinir

calistir_bm_arm_sinir: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/bm_a64_start.o
	@python3 -B tools/kapi/konak.py yalniz:aarch64 tests/qemu tools -- tests/qemu/cekirdek_sinir_kahin.py arm

calistir_bm_x86_sinir: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py yalniz:x86_64 tests/qemu tools -- tests/qemu/cekirdek_sinir_kahin.py x86
endif

include tests/drivers/mk/101-eszaman.mk
