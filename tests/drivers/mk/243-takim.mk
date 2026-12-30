ifndef TAKIM243_DAHIL
TAKIM243_DAHIL := 1
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Aynı ESP'yi kuran kapılar. Her konuk kendi dosyasına yazar.
D243_IMAJ := calistir_bm_x86_surec calistir_kem_os_pc_matris_gpt calistir_kem_os_pc_matris_mbr
$(D243_IMAJ): private export KEMGU_IMAJ_ONBELLEK ?= 1
calistir_bm_x86_surec: private export SUREC_ORTAK_ACILIS ?= 1
# Başka bir kabuk başlangıcını değiştirme. Özel dizin koşumun sonunda silinir.
ifeq ($(PLATFORM),linux)
calistir_kem_os_arm_ag: private export KEMGU_ARM_NESNE_PAYLAS ?= 1
ifeq ($(origin BASH_ENV),undefined)
calistir_asan_denetim: private export BASH_ENV := tools/kosucu/asan243.sh
endif
endif
endif
endif
