ifndef DALGA87_DAHIL
DALGA87_DAHIL := 1

# Eski X86_KAHIN_C_ON artık tanımlı değil. Temiz ağaçta EFI nesnelerini de hazırla.
ifneq ($(KURULUM_QEMU),)
calistir_kurulum_qemu kurulum_imajlari: $(X86_KAHIN_ON)
endif

.PHONY: calistir_ortak_kur
test_tumu: calistir_ortak_kur
kapi_sinifi_x86-qemu: calistir_ortak_kur
calistir_ortak_kur: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex tools/disk tools/g6 -- tests/drivers/uart/kur87.py

.PHONY: calistir_pi_kuyruk rpi_kuyruk_imajlari
calistir_rpi: calistir_pi_kuyruk
calistir_pi_kuyruk rpi_kuyruk_imajlari: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@python3 -B tests/qemu/rpi_kuyruk.py $(if $(filter rpi_kuyruk_imajlari,$@),--paket)
endif
