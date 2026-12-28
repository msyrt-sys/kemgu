# Dalga 125 yerine (D-1322): düzenli ifade kâhini std110 kapısının ön koşuludur.
.PHONY: regex-kahin
calistir_std110: regex-kahin
regex-kahin: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tools/derleme/regex_kahin.py
