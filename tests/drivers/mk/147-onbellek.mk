ifndef DALGA147_DAHIL
DALGA147_DAHIL := 1
.PHONY: calistir_kullanici_onbellek147
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu: calistir_kullanici_onbellek147
kapi_sinifi_diger: calistir_kullanici_onbellek147
calistir_kullanici_onbellek147: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 test/kullanici_onbellek_test.py

# Her make için tek salt okunur ara ürün. Make son tüketiciden sonra
# dosyayı siler. Doğrudan harness çağrıları bağımsız çalışmayı sürdürür.
D147_KAPILAR := $(addprefix calistir_bm_x86_,cok_surec_hesap cok_surec_arka \
    cok_surec_cocuk_bolum_1 cok_surec_cocuk_bolum_6 v1_tam_bolum_1 v1_tam_bolum_6 \
    v1_kesinti kaynak_editor_bolum_1 kaynak_editor_bolum_6 \
    kaynak_cocuk_bolum_1 kaynak_cocuk_bolum_6 kabuk14_1 kabuk14_6)
ifeq ($(filter 0,$(KEMGU_ELF_ONBELLEK) $(KEMGU_CEKIRDEK_ONBELLEK)),)
ifneq ($(and $(wildcard /usr/share/OVMF/OVMF_CODE_4M.fd),$(shell command -v qemu-system-x86_64)),)
D147_TAR := $(BUILD)/surec-ortak-$(shell echo $$PPID).tar
.INTERMEDIATE: $(D147_TAR)
$(D147_TAR): $(X86_KAHIN_ON) FORCE
	@bash test/kullanici_onbellek.sh "$@"
$(D147_KAPILAR): private export SUREC_ORTAK_TAR := $(D147_TAR)
$(D147_KAPILAR): | $(D147_TAR)
endif
endif
else
calistir_kullanici_onbellek147:
	+$(MAKE) -f Makefile $@
endif
endif
