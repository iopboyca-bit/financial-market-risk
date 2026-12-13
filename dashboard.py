import csv, html, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def render():
    result = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    volatility = {}
    with (ROOT / "forecasts.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            bucket = volatility.setdefault(row["split"], {"rolling": [], "ewma": []})
            bucket["rolling"].append(float(row["rolling_sd"]))
            bucket["ewma"].append(float(row["ewma_sd"]))

    metric_rows = []
    volatility_rows = []
    for split, models in result["metrics"].items():
        for name, m in models.items():
            independence = "undefined" if m["independence_p"] is None else f'{m["independence_p"]:.4f}'
            metric_rows.append(
                f'<tr data-split="{html.escape(split)}"><td>{html.escape(name)}</td>'
                f'<td>{m["n"]}</td><td>{m["exceedances"]}</td><td>{m["expected"]:.2f}</td>'
                f'<td>{m["coverage"]:.2%}</td><td>{m["quantile_loss"]:.6f}</td>'
                f'<td>{m["kupiec_p"]:.4f}</td><td>{independence}</td>'
                f'<td>{m["mean_es"]:.4%}</td></tr>'
            )
        v = volatility.get(split, {"rolling": [], "ewma": []})
        rolling = statistics.mean(v["rolling"]) if v["rolling"] else float("nan")
        ewma = statistics.mean(v["ewma"]) if v["ewma"] else float("nan")
        volatility_rows.append(
            f'<tr data-split="{html.escape(split)}"><td>{html.escape(split)}</td>'
            f'<td>{rolling:.6%}</td><td>{ewma:.6%}</td></tr>'
        )

    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EUR/USD risk lab - synthetic demonstration</title>
<style>
:root{color-scheme:light}body{font:16px/1.5 system-ui,sans-serif;margin:1rem;background:#f0f4f8;color:#172a3a}
main{max-width:1150px;margin:auto}section{overflow-x:auto;background:white;margin:1rem 0;padding:.5rem;border-radius:.5rem}
table{border-collapse:collapse;width:100%;min-width:720px}caption{text-align:left;font-weight:700;padding:.6rem}
td,th{padding:.65rem;border-bottom:1px solid #ddd;text-align:left;white-space:nowrap}
th{background:#e8eef5}select{padding:.55rem;font:inherit}a:focus,select:focus{outline:3px solid #245fbd;outline-offset:2px}
.notice{background:#fff4d6;padding:.8rem;border-left:4px solid #9a6b00}
</style></head><body><main>
<h1>EUR/USD risk lab - synthetic demonstration</h1>
<p class="notice">Invented inputs only; not measured research results. These are not executable market prices, investment advice, trading signals or regulatory validation.</p>
<label for="period">Evaluation period </label>
<select id="period" aria-label="Choose evaluation period">
<option value="test">Synthetic test</option>
<option value="validation">Synthetic validation</option>
<option value="development">Synthetic development</option>
</select>
<section><table><caption>Risk-model backtest diagnostics — selected period</caption>
<thead><tr><th scope="col">Model</th><th scope="col">N</th><th scope="col">Exceedances</th>
<th scope="col">Expected</th><th scope="col">Coverage</th><th scope="col">Quantile loss</th>
<th scope="col">Kupiec p</th><th scope="col">Independence p</th><th scope="col">Mean forecast ES</th></tr></thead>
<tbody>""" + "".join(metric_rows) + """</tbody></table></section>
<section><table><caption>Average forecast volatility — selected period (per observation)</caption>
<thead><tr><th scope="col">Period</th><th scope="col">250-observation rolling SD</th>
<th scope="col">EWMA forecast SD (λ = 0.94)</th></tr></thead><tbody>""" + "".join(volatility_rows) + """</tbody></table></section>
<p>All displayed values are calculated from invented losses, not observed exchange rates. This is not a real-time or point-in-time strategy test.</p>
<script>
const selector=document.getElementById("period");
function filterRows(){document.querySelectorAll("tbody tr[data-split]").forEach(row=>{row.hidden=row.dataset.split!==selector.value;});}
selector.addEventListener("change",filterRows);filterRows();
</script></main></body></html>"""


if __name__ == "__main__":
    raise SystemExit("Run python demo.py for the synthetic demonstration.")
