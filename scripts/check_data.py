#!/usr/bin/env python3
"""Check the supplied demo order and generated static browser data."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
order = json.loads((root / 'materials/order.json').read_text(encoding='utf-8'))
js = (root / 'data.js').read_text(encoding='utf-8')
assert js.startswith('window.ORDER = ') and js.rstrip().endswith(';'), 'data.js format'
assert json.loads(js[len('window.ORDER = '):].rstrip()[:-1]) == order, 'data.js differs from order.json'
with (root / 'materials/positions.csv').open(encoding='utf-8-sig', newline='') as source:
    rows = list(csv.DictReader(source))
assert len(order['items']) == order['totalCount'] == len(rows) == 10
assert sum(item['status'] == 'matched' for item in order['items']) == order['processedCount'] == 9
for item, row in zip(order['items'], rows):
    assert int(row['id']) == item['id'] and row['clientName'] == item['clientName']
    for key in ('supplierName', 'supplierSku', 'unit', 'shippingEta', 'status'):
        assert row[key] == (item[key] or ''), f'item {item["id"]}: {key}'
    for key in ('quantity', 'unitPriceKopecks', 'lineTotalKopecks'):
        assert row[key] == (str(item[key]) if item[key] is not None else ''), f'item {item["id"]}: {key}'
    if item['status'] == 'matched':
        assert item['quantity'] * item['unitPriceKopecks'] == item['lineTotalKopecks']
    else:
        assert item['supplierName'] is None and item['unitPriceKopecks'] is None and item['lineTotalKopecks'] is None
assert sum(item['lineTotalKopecks'] or 0 for item in order['items']) == order['totalKopecks'] == 13178600
assert (root / 'materials/invoice-demo.pdf').read_bytes().startswith(b'%PDF-')
print('OK: 10 позиций, 9 подборов, суммы, CSV, данные интерфейса и учебный PDF')
