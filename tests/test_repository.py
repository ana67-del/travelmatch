import unittest
from unittest.mock import MagicMock

from app.db import TravelMatchRepository


class TestTravelMatchRepository(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock()
        self.cursor = MagicMock()
        self.conn.cursor.return_value.__enter__.return_value = self.cursor
        self.repo = TravelMatchRepository(self.conn)

    def test_fetch_offers_applies_filters(self):
        expected = [
            (
                13,
                "РЖД-Бизнес",
                "Поезд Купе",
                "Корстон 4*",
                "HB",
                "—",
                142000,
                "В лимите",
                "ДА",
                False,
                True,
            )
        ]
        self.cursor.fetchall.return_value = expected

        rows = self.repo.fetch_offers(
            req_id=104,
            max_price=180000.0,
            transfer_type="Поезд",
            hide_over_budget=True,
        )

        self.assertEqual(rows, expected)
        args, _ = self.cursor.execute.call_args
        params = args[1]
        self.assertEqual(params[0], 104)
        self.assertEqual(params[1], 180000.0)
        self.assertEqual(params[3], "Поезд")
        self.assertEqual(params[4], "%Поезд%")
        self.assertTrue(params[5])

    def test_approve_offer_commits(self):
        self.repo.approve_offer(13)

        self.cursor.execute.assert_called_once()
        self.conn.commit.assert_called_once()
        self.conn.rollback.assert_not_called()

    def test_approve_offer_rolls_back_on_error(self):
        self.cursor.execute.side_effect = RuntimeError("DB failure")

        with self.assertRaises(RuntimeError):
            self.repo.approve_offer(13)

        self.conn.rollback.assert_called_once()
        self.conn.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
