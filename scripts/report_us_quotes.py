"""Fetch US stock trades over Alpaca REST and format them for a chat."""

import argparse
import base64
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hmac
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


STOCK_NAMES = {
    'PDD': '拼多多',
    'JD': '京东',
    'NVDA': '英伟达',
    'TSLA': '特斯拉',
    'BABA': '阿里巴巴',
}
NEW_YORK = ZoneInfo('America/New_York')
BEIJING = ZoneInfo('Asia/Shanghai')
SESSION_LABELS = {'pre': '盘前', 'regular': '盘中', 'post': '盘后', 'overnight': '夜盘'}
FEED_LABELS = {
    'delayed_sip': 'Alpaca SIP · 15 分钟延迟',
    'sip': 'Alpaca SIP · 实时',
    'overnight': 'Alpaca Overnight · 15 分钟延迟',
    'boats': 'Alpaca Blue Ocean · 实时',
}


def load_symbols(configured):
    if configured is None or not configured.strip():
        return list(STOCK_NAMES)

    tokens = re.split(r'[,，\s]+', configured.upper())
    symbols = list(dict.fromkeys(filter(None, tokens)))
    if not symbols or any(not re.fullmatch(r'[A-Z][A-Z0-9]*(?:[.-][A-Z0-9]+)*', symbol) for symbol in symbols):
        raise ValueError('STOCK_SYMBOLS must contain US stock ticker symbols')
    return symbols


def session_at(timestamp):
    eastern = timestamp.astimezone(NEW_YORK)
    clock = eastern.time()
    if clock < time(4) or clock >= time(20):
        return 'overnight'
    if clock < time(9, 30):
        return 'pre'
    if clock < time(16):
        return 'regular'
    return 'post'


def fetch_trades(symbols, feed, credentials):
    query = urlencode({'symbols': ','.join(symbols), 'feed': feed})
    request = Request(
        'https://data.alpaca.markets/v2/stocks/trades/latest?' + query,
        headers=credentials,
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response, parse_float=Decimal)['trades']
    except HTTPError as error:
        raise RuntimeError(f'Alpaca returned HTTP {error.code} for feed {feed}') from None
    except URLError:
        raise RuntimeError(f'Alpaca is unavailable for feed {feed}') from None


def build_report(now, trades, symbols, feed):
    rows = []
    for symbol in symbols:
        name = STOCK_NAMES.get(symbol)
        label = f'{symbol} {name}' if name else symbol
        trade = trades.get(symbol)
        if trade is None:
            rows.append(f'{label} · 暂无成交数据')
            continue

        try:
            # The API returns RFC 3339 timestamps at nanosecond precision.
            iso_timestamp = trade['t'].replace('Z', '+00:00')
            iso_timestamp = re.sub(r'(\.\d{6})\d+(?=[+-])', r'\1', iso_timestamp)
            timestamp = datetime.fromisoformat(iso_timestamp)
            price = Decimal(trade['p'])
            if timestamp.tzinfo is None or timestamp > now or not price.is_finite() or price <= 0:
                raise ValueError('Invalid trade price or timestamp')
        except (AttributeError, InvalidOperation, KeyError, TypeError, ValueError):
            rows.append(f'{label} · 成交数据异常')
            continue

        session = SESSION_LABELS[session_at(timestamp)]
        observed = timestamp.astimezone(BEIJING).strftime('%m-%d %H:%M:%S')
        stale = ' · 超过 30 分钟未更新' if now - timestamp > timedelta(minutes=30) else ''
        rows.append(f'{label} · ${price:,.2f} · {session} · {observed}{stale}')

    checked_at = now.astimezone(BEIJING).strftime('%m-%d %H:%M')
    return '\n'.join([f'美股行情｜{checked_at} 北京时间', *rows, FEED_LABELS[feed]])


def send_to_feishu(text, webhook, signing_secret):
    if not re.fullmatch(r'https://open\.feishu\.cn/open-apis/bot/v2/hook/[A-Za-z0-9-]+', webhook or ''):
        raise ValueError('Configure FEISHU_STOCK_WEBHOOK with a Feishu custom bot URL')

    payload = {'msg_type': 'text', 'content': {'text': text}}
    if signing_secret:
        timestamp = str(int(datetime.now(timezone.utc).timestamp()))
        signing_key = f'{timestamp}\n{signing_secret}'.encode('utf-8')
        signature = hmac.digest(signing_key, b'', 'sha256')
        payload.update(timestamp=timestamp, sign=base64.b64encode(signature).decode('ascii'))

    request = Request(
        webhook,
        data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
        headers={'Content-Type': 'application/json; charset=utf-8'},
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.load(response)
    except HTTPError as error:
        raise RuntimeError(f'Feishu webhook returned HTTP {error.code}') from None
    except URLError:
        raise RuntimeError('Feishu webhook is unavailable') from None

    code = result.get('code', result.get('StatusCode'))
    if code != 0:
        error_code = code if isinstance(code, int) else 'unknown'
        raise RuntimeError(f'Feishu did not accept the message (code {error_code})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--send', action='store_true', help='Post the quote report to the Feishu bot')
    args = parser.parse_args()
    symbols = load_symbols(os.getenv('STOCK_SYMBOLS'))
    now = datetime.now(timezone.utc)
    if session_at(now) == 'overnight':
        feed = os.getenv('ALPACA_OVERNIGHT_FEED') or 'overnight'
        if feed not in ('overnight', 'boats'):
            raise ValueError('ALPACA_OVERNIGHT_FEED must be overnight or boats')
    else:
        feed = os.getenv('ALPACA_DAY_FEED') or 'delayed_sip'
        if feed not in ('delayed_sip', 'sip'):
            raise ValueError('ALPACA_DAY_FEED must be delayed_sip or sip')

    credentials = {
        'APCA-API-KEY-ID': os.getenv('APCA_API_KEY_ID'),
        'APCA-API-SECRET-KEY': os.getenv('APCA_API_SECRET_KEY'),
    }
    if not all(credentials.values()):
        raise ValueError('Configure APCA_API_KEY_ID and APCA_API_SECRET_KEY')

    trades = fetch_trades(symbols, feed, credentials)
    report = build_report(datetime.now(timezone.utc), trades, symbols, feed)
    if args.send:
        send_to_feishu(report, os.getenv('FEISHU_STOCK_WEBHOOK'), os.getenv('FEISHU_BOT_SIGNING_SECRET'))
        print(f'Feishu accepted a report for {len(symbols)} symbols')
    else:
        print(report)


if __name__ == '__main__':
    try:
        main()
    except (KeyError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
