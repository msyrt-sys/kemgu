ifndef DALGA87_DAHIL
DALGA87_DAHIL := 1

# Eski X86_KAHIN_C_ON artık tanımlı değil. Temiz ağaçta EFI nesnelerini de hazırla.
ifneq ($(KURULUM_QEMU),)
calistir_kurulum_qemu kurulum_imajlari: $(X86_KAHIN_ON)
endif

.PHONY: calistir_ortak_kur
test_tumu: calistir_ortak_kur
kapi_sinifi_x86-qemu: calistir_ortak_kur
calistir_ortak_kur: $(X86_KAHIN_ON) tests/drivers/uart/sinir87.kem
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex tools/disk tools/g6 -- tests/drivers/uart/kur87.py

.PHONY: calistir_pi_kuyruk rpi_kuyruk_imajlari
kapi_sinifi_arm-qemu: calistir_pi_kuyruk
calistir_rpi: calistir_pi_kuyruk
calistir_pi_kuyruk rpi_kuyruk_imajlari: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@python3 -B tests/qemu/rpi_kuyruk.py $(if $(filter rpi_kuyruk_imajlari,$@),--paket)

.PHONY: calistir_kabul_egilim calistir_kabul_10dk kabul_2s kabul_24s
test_tumu: calistir_kabul_egilim
kapi_sinifi_diger: calistir_kabul_egilim
calistir_kabul_egilim:
	@python3 -B -X utf8 tools/kapi/konak.py konak tools/yuk -- tests/kosucu/kabul87_yapay.py

# Kısa prova yalnız seçiciye, iki saatlik prova dayanıklılık sınıfına bağlı.
kapi_secili_ek: calistir_kabul_10dk
.PHONY: calistir_kabul_2s
test_dayaniklilik kabul_2s: calistir_kabul_2s
calistir_kabul_10dk: KABUL_DAKIKA = 10
calistir_kabul_2s: KABUL_DAKIKA = 120
kabul_24s: KABUL_DAKIKA = 1440
.PHONY: kabul87_paketler
kabul87_paketler:
	@python3 -B -X utf8 tools/kapi/python_paketleri.py kabul87
calistir_kabul_10dk calistir_kabul_2s kabul_24s: kabul87_paketler $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools/codex tools/g6 -- tools/kosucu/kabul87_kos.py --dakika $(KABUL_DAKIKA)
endif

include tests/drivers/mk/93-kabul.mk
