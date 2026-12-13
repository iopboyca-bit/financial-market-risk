"""H.10 retrospective risk research; Python standard library only."""
import csv, json, math, statistics as st, hashlib, re
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
from statistics import NormalDist
ROOT = Path(__file__).resolve().parent
W = 250
CONF = (0.95, 0.99)
LAM = 0.94

class Table(HTMLParser):

    def __init__(self):
        super().__init__()
        self.active = False
        self.row = None
        self.cell = None
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == 'table' and 'Historical Rates for the EU Euro' in dict(attrs).get('title', ''):
            self.active = True
        if self.active and tag == 'tr':
            self.row = []
        if self.active and tag in ('td', 'th'):
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if self.active and tag in ('td', 'th') and (self.cell is not None):
            if self.row is not None:
                self.row.append(''.join(self.cell).strip())
            self.cell = None
        if self.active and tag == 'tr' and (self.row is not None):
            self.rows.append(self.row)
            self.row = None
        if tag == 'table':
            self.active = False

def parse(raw):
    t = Table()
    t.feed(raw.decode('utf-8', errors='strict'))
    rows = []
    for row in t.rows:
        if row == ['Date', 'Rate']:
            continue
        if len(row) != 2:
            raise ValueError(row)
        d = datetime.strptime(row[0], '%d-%b-%y').date()
        if not 2000 <= d.year <= 2025:
            continue
        v = None if row[1] == 'ND' else float(row[1])
        if v is not None and (not math.isfinite(v) or v <= 0):
            raise ValueError(row)
        rows.append((d, v))
    if len(rows) < 6000 or any((a[0] >= b[0] for a, b in zip(rows, rows[1:]))):
        raise ValueError('missing or unordered source')
    return rows

def returns(rows):
    valid = [(d, v) for d, v in rows if v is not None]
    return [(d, -math.log(v / p), (d - prev).days) for (prev, p), (d, v) in zip(valid, valid[1:])]

def forecasts(losses):
    variance = st.mean((x * x for x in losses[:W]))
    for i in range(W, len(losses)):
        window = sorted(losses[i - W:i])
        mean = st.mean(window)
        sd = st.stdev(window)
        models = {}
        for c in CONF:
            z = NormalDist().inv_cdf(c)
            phi = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
            k = math.ceil(round((1 - c) * W, 10))
            models[f'historical_{c}'] = (window[math.ceil(c * W) - 1], st.mean(window[-k:]))
            models[f'gaussian_{c}'] = (mean + z * sd, mean + sd * phi / (1 - c))
            models[f'ewma_{c}'] = (z * math.sqrt(variance), math.sqrt(variance) * phi / (1 - c))
        yield (i, sd, math.sqrt(variance), models)
        variance = LAM * variance + (1 - LAM) * losses[i] ** 2

def ll(k, n, p):
    return (k * math.log(p) if k else 0) + ((n - k) * math.log1p(-p) if n - k else 0)

def metrics(rows, c):
    n = len(rows)
    hits = [int(x > v) for x, v, e in rows]
    k = sum(hits)
    lr = max(0, 2 * (ll(k, n, k / n) - ll(k, n, 1 - c)))
    counts = [sum((a == i and b == j for a, b in zip(hits, hits[1:]))) for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]
    a, b, d, e = counts
    n0 = a + b
    n1 = d + e
    ind = None if not n0 or not n1 else max(0, 2 * (ll(b, n0, b / n0) + ll(e, n1, e / n1) - ll(b + e, n0 + n1, (b + e) / (n0 + n1))))
    return dict(n=n, exceedances=k, expected=n * (1 - c), coverage=1 - k / n, kupiec_lr=lr, kupiec_p=math.erfc(math.sqrt(lr / 2)), independence_lr=ind, independence_p=None if ind is None else math.erfc(math.sqrt(ind / 2)), transitions=counts, quantile_loss=st.mean(((c if x >= v else c - 1) * (x - v) for x, v, e in rows)), mean_es=st.mean((e for x, v, e in rows)), realized_exceedance_mean=st.mean((x for x, v, e in rows if x > v)) if k else None)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run():
    rows = parse((ROOT / 'h10-source.html').read_bytes())
    rr = returns(rows)
    quality = dict(rows=len(rows), missing=sum((v is None for d, v in rows)), first=str(rows[0][0]), last=str(rows[-1][0]), returns=len(rr), max_gap=max((g for d, l, g in rr)), gaps_over_3=sum((g > 3 for d, l, g in rr)), source_sha256=sha(ROOT / 'h10-source.html'))
    out = {}
    details = []
    for i, sd, ew, models in forecasts([l for d, l, g in rr]):
        d, l, g = rr[i]
        split = 'test' if d.year >= 2020 else 'validation' if d.year >= 2015 else 'development'
        for key, (v, e) in models.items():
            out.setdefault((split, key), []).append((l, v, e))
            details.append((str(d), split, key, l, v, e, sd, ew, g))
    result = {s: {k: metrics(v, float(k.split('_')[-1])) for (ss, k), v in out.items() if ss == s} for s in ('development', 'validation', 'test')}
    (ROOT / 'results.json').write_text(json.dumps(dict(quality=quality, metrics=result), indent=2), encoding='utf-8')
    with (ROOT / 'forecasts.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['date', 'split', 'model', 'loss', 'var', 'es', 'rolling_sd', 'ewma_sd', 'gap_days'])
        w.writerows(details)
    print(json.dumps(dict(quality=quality, test=result['test']), indent=2))
if __name__ == '__main__':
    run()
