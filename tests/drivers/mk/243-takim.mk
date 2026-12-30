ifndef TAKIM243_DAHIL
TAKIM243_DAHIL := 1
.PHONY: calistir_takim243
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim243
calistir_takim243: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 -m unittest discover -s tests/takim243

# Aynı ESP'yi kuran kapılar. Her konuk kendi dosyasına yazar.
D243_IMAJ := calistir_bm_x86_surec calistir_kem_os_pc_matris_gpt calistir_kem_os_pc_matris_mbr
D243_IMAJ += calistir_bm_x86_boru calistir_bm_x86_cok_surec_arka calistir_bm_x86_ekran_fare_bolum_ps2 calistir_bm_x86_uefi_kabuk
$(D243_IMAJ): private export KEMGU_IMAJ_ONBELLEK ?= 1
calistir_bm_x86_surec: private export SUREC_ORTAK_ACILIS ?= 1
ifeq ($(PLATFORM),linux)
calistir_kem_os_arm_ag: private export KEMGU_ARM_NESNE_PAYLAS ?= 1
# Başka bir kabuk başlangıcını değiştirme. Özel dizin koşumun sonunda silinir.
ifeq ($(origin BASH_ENV),undefined)
calistir_asan_denetim: private export BASH_ENV := tools/kosucu/asan243.sh
endif
endif
else
calistir_takim243:
	+$(MAKE) -f Makefile $@
endif
endif
