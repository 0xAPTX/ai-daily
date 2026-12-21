import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import report_us_quotes as report


def utc(stamp):
    return datetime.fromisoformat(stamp.replace('Z', '+00:00'))


CALENDAR_RESPONSE = [
    {'date': '2026-12-24', 'open': '09:30', 'close': '13:00', 'session_close': '1700'},
    {'date': '2026-12-28', 'open': '09:30', 'close': '16:00'},
]


class StockCalendarTests(unittest.TestCase):
    def setUp(self):
        self.start, self.end = date(2026, 12, 23), date(2026, 12, 29)
        self.response = lambda: io.BytesIO(json.dumps(CALENDAR_RESPONSE).encode())
        with patch.object(report, 'urlopen', return_value=self.response()):
            self.days = report.fetch_calendar(self.start, self.end, {})

    def test_early_close_uses_calendar_and_extended_window(self):
        for stamp, expected in [
            ('2026-12-24T14:29:59Z', 'pre'),
            ('2026-12-24T14:30:00Z', 'regular'),
            ('2026-12-24T17:55:00Z', 'regular'),
            ('2026-12-24T18:00:00Z', 'post'),
            ('2026-12-24T18:15:00Z', 'post'),
            ('2026-12-24T22:00:00Z', 'closed'),
        ]:
            with self.subTest(stamp=stamp):
                self.assertEqual(report.session_at(utc(stamp), self.days), expected)

    def test_overnight_uses_following_calendar_date_without_skipping_holiday(self):
        for stamp, expected in [
            ('2026-12-24T01:07:00Z', 'overnight'),  # Wednesday evening before half-day
            ('2026-12-25T01:07:00Z', 'closed'),     # Thursday evening before holiday
            ('2026-12-25T08:59:59Z', 'closed'),
            ('2026-12-26T01:07:00Z', 'closed'),     # Friday evening before Saturday
            ('2026-12-28T01:07:00Z', 'overnight'),  # Sunday evening before Monday
            ('2026-12-28T08:59:59Z', 'overnight'),
            ('2026-12-28T09:00:00Z', 'pre'),
            ('2026-12-28T21:00:00Z', 'post'),       # normal day keeps after-hours
        ]:
            with self.subTest(stamp=stamp):
                self.assertEqual(report.session_at(utc(stamp), self.days), expected)

    def test_early_close_without_extended_hours_is_conservative(self):
        day = dict(CALENDAR_RESPONSE[0])
        del day['session_close']
        with patch.object(report, 'urlopen', return_value=io.BytesIO(json.dumps([day]).encode())):
            days = report.fetch_calendar(self.start, self.end, {})
        self.assertEqual(report.session_at(utc('2026-12-24T18:15:00Z'), days), 'closed')

    def test_calendar_falls_back_to_live_only_when_paper_rejects_keys(self):
        with patch.object(report, 'urlopen', side_effect=[
            HTTPError('', 401, 'Unauthorized', {}, None), self.response()
        ]) as urlopen:
            self.assertEqual(report.fetch_calendar(self.start, self.end, {}), self.days)
        first, second = [call.args[0].full_url for call in urlopen.call_args_list]
        self.assertTrue(first.startswith('https://paper-api.alpaca.markets/v2/calendar?'))
        self.assertTrue(second.startswith('https://api.alpaca.markets/v2/calendar?'))
        self.assertIn('start=2026-12-23&end=2026-12-29&date_type=TRADING', second)

    def test_trade_label_uses_trade_timestamp_and_preserves_staleness(self):
        now = utc('2026-12-24T19:00:00Z')
        trades = {'TSLA': {'t': '2026-12-24T17:55:00.123456789Z', 'p': '20.10'},
                  'NVDA': {'t': '2026-12-24T18:15:00Z', 'p': '30'}}
        card = report.build_card(now, trades, ['TSLA', 'NVDA'], 'delayed_sip', self.days)
        details = [row['detail'] for row in card['body']['elements'][0]['rows']]
        self.assertEqual(details, ['盘中 · 12-25 01:55:00 · 超过 30 分钟未更新',
                                   '盘后 · 12-25 02:15:00 · 超过 30 分钟未更新'])
        self.assertIn('15 分钟延迟', str(card))

    def run_entrypoint(self, stamp, *, argv=None, calendar=None):
        env = {'APCA_API_KEY_ID': 'fake-key', 'APCA_API_SECRET_KEY': 'fake-secret',
               'ALPACA_DAY_FEED': 'sip', 'ALPACA_OVERNIGHT_FEED': 'boats',
               'STOCK_SYMBOLS': 'TSLA'}
        now = utc(stamp)
        out = io.StringIO()
        data = {'TSLA': {'p': '20', 't': stamp}}
        with (patch.dict(report.os.environ, env, clear=True),
              patch.object(report.sys, 'argv', argv or ['report_us_quotes.py', '--send']),
              patch.object(report, 'datetime', wraps=datetime) as clock,
              patch.object(report, 'fetch_calendar', side_effect=calendar, return_value=self.days),
              patch.object(report, 'fetch_trades', return_value=data) as quotes,
              patch.object(report, 'send_to_feishu') as webhook,
              patch.object(report, 'urlopen', side_effect=AssertionError('Unexpected network call')),
              redirect_stdout(out)):
            clock.now.return_value = now
            if calendar:
                with self.assertRaisesRegex(RuntimeError, 'calendar is unavailable'):
                    report.main()
            else:
                report.main()
        return quotes, webhook, out.getvalue()

    def test_cli_closed_skips_all_quote_and_webhook_calls(self):
        for stamp in ['2026-12-25T01:07:00Z', '2026-12-25T15:07:00Z', '2026-12-26T15:07:00Z']:
            with self.subTest(stamp=stamp):
                quotes, webhook, output = self.run_entrypoint(stamp)
                quotes.assert_not_called()
                webhook.assert_not_called()
                self.assertIn('session is closed', output)

    def test_cli_selects_configured_feeds_and_builds_cards(self):
        for stamp, feed, label in [('2026-12-24T18:15:00Z', 'sip', '盘后'),
                                   ('2026-12-28T01:07:00Z', 'boats', '夜盘')]:
            with self.subTest(stamp=stamp):
                quotes, webhook, _ = self.run_entrypoint(stamp)
                self.assertEqual(quotes.call_args.args[:2], (['TSLA'], feed))
                webhook.assert_called_once()
                self.assertIn(label, str(webhook.call_args.args[0]))

    def test_cli_preview_never_calls_webhook(self):
        quotes, webhook, output = self.run_entrypoint('2026-12-24T18:15:00Z',
                                                     argv=['report_us_quotes.py'])
        quotes.assert_called_once()
        webhook.assert_not_called()
        self.assertIn('盘后', output)

    def test_cli_calendar_failure_does_not_fetch_or_send(self):
        quotes, webhook, _ = self.run_entrypoint('2026-12-24T18:15:00Z',
                                               calendar=RuntimeError('Alpaca market calendar is unavailable'))
        quotes.assert_not_called()
        webhook.assert_not_called()


if __name__ == '__main__':
    unittest.main()
