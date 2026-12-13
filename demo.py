"""Generate a local dashboard from deterministic, invented losses."""
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dashboard
from risk import forecasts, metrics


def demo_page():
    losses = [0.006 * math.sin(i * 1.7) + 0.003 * math.cos(i * 0.13)
              for i in range(610)]
    groups = {}
    with TemporaryDirectory() as folder:
        root = Path(folder)
        with (root / "forecasts.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["split", "rolling_sd", "ewma_sd"])
            for i, sd, ew, models in forecasts(losses):
                split = ("development", "validation", "test")[(i - 250) // 120]
                writer.writerow([split, sd, ew])
                for name, (var, es) in models.items():
                    groups.setdefault(split, {}).setdefault(name, []).append((losses[i], var, es))
        result = {s: {name: metrics(rows, float(name.split("_")[-1]))
                      for name, rows in models.items()} for s, models in groups.items()}
        (root / "results.json").write_text(json.dumps({"metrics": result}), encoding="utf-8")
        with patch.object(dashboard, "ROOT", root):
            return dashboard.render()


if __name__ == "__main__":
    Path("synthetic-dashboard.html").write_text(demo_page(), encoding="utf-8")
    print("Generated synthetic-dashboard.html (invented inputs; not research results)")
