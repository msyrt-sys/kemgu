
# Bağımsız çağrıda kök kapıyı bir kez çalıştır.
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
.PHONY: calistir_uretilenler
calistir_uretilenler:
	+$(MAKE) -f Makefile calistir_uretilenler
endif
lint calistir_dalga28_kilavuz _test_dalga31 _dalga45-masa-yardim _dalga58-yuzey \
dalga59-envanter dalga60-envanter dalga61-envanter dalga62-konak dalga63-konak: $(if $(filter 1,$(D84_KOPRU_HAZIR)),,calistir_uretilenler)

lint:
	@git diff --check
	@git diff --cached --check
	@python3 tools/codex/dalga27_kilavuz.py
	@python3 -B tools/codex/dalga42_envanter.py
	@python3 -B tools/kapi/surucu_envanteri.py 43
	@python3 -B tools/kapi/surucu_envanteri.py 44
	@python3 tools/codex/dalga31_envanter.py 33
	@python3 tools/codex/dalga31_envanter.py 34
	@python3 tools/codex/dalga31_envanter.py 35
	@python3 tools/codex/dalga31_envanter.py 36
