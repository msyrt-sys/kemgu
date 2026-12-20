"""Mevcut anlamsal belirteç sözlüğünü ve UTF-16 koordinatlarını ölç."""
import unittest

from uzanti_test import lsp


class AnlamTest(unittest.TestCase):
    def test_tam(self):
        belge = {"uri": "file:///olcum.kem"}
        metin = "işlev ölç() -> tam32 { ver 1; }"
        ac, tani, tam, son = lsp(
            ("textDocument/didOpen", None, {"textDocument": {
                **belge, "version": 1, "languageId": "kemgu", "text": metin}}),
            ("textDocument/semanticTokens/full", 3, {"textDocument": belge}))
        self.assertFalse(tani["params"]["diagnostics"])
        saglayici = ac["result"]["capabilities"]["semanticTokensProvider"]
        self.assertTrue(saglayici["full"])
        turler = saglayici["legend"]["tokenTypes"]
        self.assertEqual(turler, ["keyword", "string", "number", "operator", "variable"])
        self.assertEqual(tam["id"], 3)
        veri = tam["result"]["data"]
        self.assertEqual(len(veri) % 5, 0)
        sonuc = []
        yer = bitis = 0
        u16 = metin.encode("utf-16-le")
        for i in range(0, len(veri), 5):
            satir, sutun, boy, tur, maske = veri[i:i+5]
            self.assertEqual((satir, maske), (0, 0))
            yer += sutun
            self.assertGreaterEqual(yer, bitis)
            bitis = yer + boy
            self.assertLessEqual(2 * bitis, len(u16))
            self.assertIn(tur, range(len(turler)))
            sonuc.append((u16[2*yer:2*bitis].decode("utf-16-le"), turler[tur]))
        self.assertEqual(sonuc, [("işlev", "keyword"), ("ölç", "variable"), ("->", "operator"),
                                  ("tam32", "variable"), ("ver", "keyword"), ("1", "number")])
