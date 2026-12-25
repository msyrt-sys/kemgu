# Köprü ve tekil kapılar aynı girdileri aynı betikle doğrular.
ifndef DALGA84_BIRIM_DAHIL
DALGA84_BIRIM_DAHIL := 1
D84_calistir_dalga36_seri_birim := tests/drivers/girdi/seri_tus_test.kem
D84_calistir_dalga37_tasima := tests/drivers/ag/ssh_tasima_test.kem tests/drivers/ag/ssh_kex_test.kem
D84_dalga46-hda := tests/drivers/uygulama/hda_analog_test.kem
D84_dalga59-css := $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,css sec stil hesap css_bulanik))
D84_dalga59-ek := $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,kutu baglanti olcum))
D84_dalga59-html := $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,html dom dokum bulanik))
D84_dalga60-kutu := $(addprefix tests/drivers/uygulama/t2_,$(addsuffix _test.kem,agac kutu))
D84_dalga60-yerlesim := $(addprefix tests/drivers/uygulama/t2_,$(addsuffix _test.kem,blok satir sinir kaydir boya tablo alt))
D84_dalga61-alan := tests/drivers/uygulama/t3_alan_test.kem
D84_dalga61-bulanik := tests/drivers/uygulama/t3_bulanik_test.kem
D84_dalga61-butce := tests/drivers/uygulama/t3_butce_test.kem
D84_dalga61-cerez := tests/drivers/uygulama/t3_cerez_test.kem
D84_dalga61-dis := tests/drivers/uygulama/t3_dis_test.kem
D84_dalga61-form := tests/drivers/uygulama/t3_form_test.kem
D84_dalga61-genis := tests/drivers/uygulama/t3_genis_test.kem
D84_dalga61-gezin := tests/drivers/uygulama/t3_gezin_test.kem
D84_dalga61-gonder := tests/drivers/uygulama/t3_gonder_test.kem
D84_dalga61-resim := tests/drivers/uygulama/t3_resim_test.kem
D84_dalga61-resim-bulanik := tests/drivers/uygulama/t3_resim_bulanik_test.kem
D84_dalga61-stil := tests/drivers/uygulama/t3_stil_test.kem
D84_dalga65-konak := $(wildcard tests/drivers/uygulama/t6_*_test.kem)
D84_dalga69-birim := $(wildcard tests/drivers/ag/mavlink_*_test.kem)

D84_BIRIM := calistir_dalga36_seri_birim calistir_dalga37_tasima dalga46-hda dalga59-css dalga59-ek \
	dalga59-html dalga60-kutu dalga60-yerlesim dalga61-alan dalga61-bulanik dalga61-butce \
	dalga61-cerez dalga61-dis dalga61-form dalga61-genis dalga61-gezin dalga61-gonder dalga61-resim \
	dalga61-resim-bulanik dalga61-stil dalga65-konak dalga69-birim

# Eşleşmeyen jokeri koru. Dosya silindiyse doğrulayıcı hata vermeli.
d84_girdiler = $(foreach g,$1,$(or $(wildcard $(g)),$(g)))
d84_kalan = $(filter-out $(D84_BITEN),$(call d84_girdiler,$1))
d84_dogrula = $(if $(call d84_kalan,$1),bash otomasyon/chatgpt/dogrula.sh $(call d84_kalan,$1),:)
ifeq ($(D84_KOPRU_HAZIR),1)
D84_BITEN := $(CHATGPT_TESTLER)
endif

D84_DOSYALAR := $(foreach k,$(D84_BIRIM),$(D84_$(k)))
.PHONY: $(D84_BIRIM)
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
.PHONY: d84_birim_hazir
d84_birim_hazir:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
$(D84_BIRIM): d84_birim_hazir
else
$(D84_BIRIM): $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
.PHONY: d84_kopru
d84_kopru: $(D84_BIRIM)
endif

$(D84_BIRIM):
	@bash otomasyon/chatgpt/dogrula.sh $(D84_$@)
endif

include tests/drivers/mk/99-metin.mk
