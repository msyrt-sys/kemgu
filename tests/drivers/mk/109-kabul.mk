ifndef DALGA109_DAHIL
DALGA109_DAHIL := 1
.PHONY: calistir_masa109_8s lint109
test_dayaniklilik: calistir_masa109_8s
kapi_sinifi_uzun-x86-qemu: calistir_masa109_8s
calistir_masa109_8s: export KEMGU_ELF_ONBELLEK := 1
calistir_masa109_8s: $(D107_ON)
	@$(D105_PY) tests/qemu/masa108.py --gen 1024 --sure 28800

.PHONY: calistir_usb109 calistir_arm_yanki109
test_dayaniklilik: calistir_usb109 calistir_arm_yanki109
kapi_sinifi_uzun-x86-qemu: calistir_usb109
kapi_sinifi_uzun-arm-qemu: calistir_arm_yanki109
calistir_usb109: $(X86_KAHIN_ON)
	@KEMGU_USB_TUR=50 SUREC_SENARYO=fd-yalitim SUREC_KAHIN=usb109 bash test/bm_x86_surec_harness.sh
calistir_arm_yanki109: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/yanki109.kem
	@$(D102_ARM) tests/qemu/yanki109.py

# Dalga 83'te kaldırılan ikinci derleyici turunun varsayımını koru.
.PHONY: calistir_eslik109
test_tumu: calistir_eslik109
kapi_sinifi_diger: calistir_eslik109
calistir_eslik109: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@cmp $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/kosucu/genis109.py --denetle
	@python3 -B -X utf8 tools/kosucu/genis109.py --esleme > $(BUILD)/esleme109.tsv

.PHONY: calistir_pi109 rpi4_sd109
test_tumu: calistir_pi109
kapi_sinifi_arm-qemu: calistir_pi109
calistir_pi109 rpi4_sd109: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tests/qemu/rpi109.py $(if $(filter rpi4_sd109,$@),--paket)

.PHONY: calistir_masa109 calistir_hata109
test_dayaniklilik: calistir_masa109 calistir_hata109
kapi_sinifi_uzun-x86-qemu: calistir_masa109 calistir_hata109
calistir_masa109 calistir_hata109: export KEMGU_ELF_ONBELLEK := 1
calistir_masa109: calistir_kem_os_arm $(D107_ON)
	@$(D105_PY) tests/qemu/masa109.py
calistir_hata109: $(D107_ON)
	@$(D105_PY) tests/qemu/hata109.py

.PHONY: calistir_ag109 calistir_arm_ag109
test_dayaniklilik: calistir_ag109 calistir_arm_ag109
kapi_sinifi_uzun-x86-qemu: calistir_ag109
kapi_sinifi_uzun-arm-qemu: calistir_arm_ag109
calistir_ag109 calistir_arm_ag109: export KEMGU_ELF_ONBELLEK := 1
calistir_ag109: $(D107_ON)
	@$(D105_PY) tests/qemu/ag109.py x86_64
calistir_arm_ag109: calistir_kem_os_arm
	@$(D102_ARM) tests/qemu/ag109.py aarch64

.PHONY: calistir_sabotaj109
test_dayaniklilik: calistir_sabotaj109
kapi_sinifi_uzun-x86-qemu: calistir_sabotaj109
calistir_sabotaj109: export KEMGU_ELF_ONBELLEK := 1
calistir_sabotaj109: calistir_kem_os_arm $(D107_ON)
	@$(D102_KONAK) konak $(D102_YOLLAR) -- tests/qemu/sabotaj109.py konak
	@$(D105_PY) tests/qemu/sabotaj109.py x86_64
	@$(D102_ARM) tests/qemu/sabotaj109.py aarch64

.PHONY: calistir_arm_ilk109
test_dayaniklilik: calistir_arm_ilk109
kapi_sinifi_uzun-arm-qemu: calistir_arm_ilk109
calistir_arm_ilk109: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_ilk109: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/ilk109.py

lint: lint109
lint109:
	@git diff --check origin/main -- tests/qemu/*109* tests/drivers/mk/109-* test/kapi_haritasi.d/109-* docs/drivers/codex109_* tools/kosucu/genis109.py
	@python3 -B -Werror -c 'import sys, pathlib; [compile(pathlib.Path(p).read_bytes(), p, "exec") for p in sys.argv[1:]]' tests/qemu/*109.py tools/kosucu/genis109.py
endif

include tests/drivers/mk/115-masa.mk
