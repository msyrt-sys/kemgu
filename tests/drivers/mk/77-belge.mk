# Dil kitabı ve kurulum kapıları
ifndef DALGA77_DAHIL
DALGA77_DAHIL := 1

.PHONY: calistir_kitap
test_tumu: calistir_kitap
kapi_sinifi_diger: calistir_kitap
calistir_kitap: calistir_uretilenler $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/belge/ornek_test.py
	@python3 -B -X utf8 tools/belge/ornek_denetle.py $(filter-out belgeler/kitap/tani-dizini.md,$(wildcard belgeler/kitap/*.md)) belgeler/KURULUM.md

.PHONY: calistir_kurulum calistir_kurulum_qemu kurulum_imajlari
test_tumu: calistir_kurulum calistir_kurulum_qemu
kapi_sinifi_diger: calistir_kurulum
kapi_sinifi_x86-qemu: calistir_kurulum_qemu
calistir_kurulum:
	@python3 -B -X utf8 tools/belge/paketler.py

# ARM kabuğu, USB ve PXE aynı çağrıda sırayla açılır.
KURULUM_QEMU ?= $(and $(KEMGU_QEMU_ARM),$(KEMGU_QEMU_X86),$(wildcard /usr/share/OVMF/OVMF_CODE_4M.fd))
ifneq ($(KURULUM_QEMU),)
calistir_kurulum_qemu kurulum_imajlari: $(X86_KAHIN_ON) calistir_kem_os_arm
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tests/drivers/uart tools/codex -- tests/qemu/kurulum77.py $(if $(filter kurulum_imajlari,$@),--sakla)
else
calistir_kurulum_qemu:
	@echo "ATLANDI (Linux, iki QEMU veya OVMF eksik): kurulum"
kurulum_imajlari:
	@echo "Kurulum imajları için Linux, iki QEMU ve OVMF gerekli"; exit 1
endif
endif

include tests/drivers/mk/85-belge.mk
