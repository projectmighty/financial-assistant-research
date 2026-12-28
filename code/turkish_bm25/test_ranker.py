"""Unit tests for Turkish BM25 + character n-gram + RRF tool ranker with RBAC pre-filtering."""
from __future__ import annotations

import unittest

from code.turkish_bm25.hybrid_tool_ranker import (
    RBACHybridToolRanker,
    ToolDescriptor,
    turkish_normalize,
)


class TestTurkishHybridToolRanker(unittest.TestCase):
    def setUp(self) -> None:
        self.tools = [
            ToolDescriptor(
                name="pos_commission",
                description="POS kredi kartı tahsilat komisyon oranı, brüt net ve taksit valör hesabı",
                parameters_text="brut_tutar komisyon_orani taksit_sayisi",
                allowed_roles=frozenset({"store_staff", "accounting", "admin"}),
            ),
            ToolDescriptor(
                name="invoice_preview",
                description="Altın, sarrafiye, pırlanta ve gümüş satış faturası KDV ve matrah önizlemesi",
                parameters_text="urun_turu gram has_fiyat kdv_orani",
                allowed_roles=frozenset({"store_staff", "accounting", "admin"}),
            ),
            ToolDescriptor(
                name="central_bank_ledger",
                description="Merkez banka hesapları ekstre mutabakatı, havale ve EFT hareketleri",
                parameters_text="hesap_id baslangic_tarihi bitis_tarihi",
                allowed_roles=frozenset({"accounting", "admin"}),
            ),
            ToolDescriptor(
                name="stock_reconcile",
                description="Mağaza altın stok sayımı, çeyrek gram farkı, kargo ve emanet karşılaştırması",
                parameters_text="magaza_id tarih urun_grubu",
                allowed_roles=frozenset({"store_staff", "accounting", "admin"}),
            ),
        ]
        self.ranker = RBACHybridToolRanker(self.tools)

    def test_empty_and_unsupported_queries(self) -> None:
        for query in ("", "!!!", "zzzzzzzzz"):
            self.assertEqual(self.ranker.rank(query, caller_role="accounting"), [])
        ranked = self.ranker.rank("zzzzzzzzz", caller_role="accounting", dense_ranking=["stock_reconcile"])
        self.assertEqual([t.name for t, _ in ranked], ["stock_reconcile"])

    def test_turkish_case_folding(self) -> None:
        self.assertEqual(turkish_normalize("Iİ", ascii_fold=False), "ıi")
        self.assertEqual(turkish_normalize("İŞLEM IŞIK ÇEYREK", ascii_fold=True), "islem isik ceyrek")

    def test_rbac_fail_closed_blocks_central_bank_for_store_staff(self) -> None:
        ranked = self.ranker.rank(
            "Merkez banka havale EFT ekstre hareketlerini getir",
            caller_role="store_staff",
            top_k=5,
            dense_ranking=["central_bank_ledger", "pos_commission"],
        )
        names = [t.name for t, _ in ranked]
        self.assertNotIn("central_bank_ledger", names)

    def test_morphological_and_noisy_turkish_ranking(self) -> None:
        ranked = self.ranker.rank(
            "Kredi kartindan cekilen tutarin komisyonu ve taksit kesintisi kac lira?",
            caller_role="store_staff",
            top_k=3,
        )
        self.assertEqual(ranked[0][0].name, "pos_commission")

    def test_rrf_combines_dense_and_lexical_for_authorized_role(self) -> None:
        ranked = self.ranker.rank(
            "Bankaya gelen hangi havale kayitsiz kalmis?",
            caller_role="accounting",
            top_k=3,
            dense_ranking=["central_bank_ledger", "stock_reconcile"],
        )
        self.assertEqual(ranked[0][0].name, "central_bank_ledger")


if __name__ == "__main__":
    unittest.main()
