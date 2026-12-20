import unittest
from datetime import date, timedelta

from card import weekly
from data import parse_calendar


class CardRules(unittest.TestCase):
    def test_weeks_end_on_the_latest_day_and_drop_the_partial_first_one(self):
        days = {date(2026, 1, 1) + timedelta(i): 1 for i in range(16)}
        self.assertEqual(weekly(days), [(date(2026, 1, 3), 7), (date(2026, 1, 10), 7)])

    def test_calendar_page_is_read_by_cell_id(self):
        page = ('<td data-date="2026-01-01" id="a-1"></td><td data-date="2026-01-02" id="a-2"></td>'
                '<tool-tip for="a-2">No contributions on January 2nd.</tool-tip>'
                '<tool-tip for="a-1">1,204 contributions on January 1st.</tool-tip>')
        self.assertEqual(parse_calendar(page), {date(2026, 1, 1): 1204, date(2026, 1, 2): 0})


if __name__ == '__main__':
    unittest.main()
