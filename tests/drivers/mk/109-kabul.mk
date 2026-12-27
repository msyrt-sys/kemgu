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
endif
