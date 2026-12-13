# EUR/USD Volatility and Market Risk Forecasting

A retrospective research implementation comparing rolling historical and Gaussian risk estimates with exponentially weighted volatility. It estimates one-observation value at risk (VaR) and expected shortfall (ES) at 95% and 99% confidence. Backtests report exceedance coverage, quantile loss and likelihood-ratio diagnostics.

## Run the synthetic demonstration

Requires Python 3.10+; no external packages.

    python -B demo.py
    python -B -m unittest -v

Open synthetic-dashboard.html locally and choose a demonstration period. All demo losses are deterministic invented values. None are observed exchange rates or measured research results.

## Research methodology and limitations

The private study used historical EUR reference-rate observations from the Federal Reserve Board H.10 release, with chronological development (2000–2014), validation (2015–2019) and test (2020–2025) splits. Missing observations were excluded without imputation. Forecasts use only preceding observations, with a 250-observation window and EWMA decay 0.94. A loss is the negative log return. Coverage and independence tests are diagnostics, not proof of regulatory compliance. Observation gaps, publication interruption, revisions, and reference-rate timing limit interpretation; this is not a point-in-time trading study.

## Source and release boundary

Historical source: Board of Governors of the Federal Reserve System, H.10, [EUR historical rates](https://www.federalreserve.gov/releases/h10/hist/dat00_eu.htm). See the [Board disclaimer](https://www.federalreserve.gov/disclaimer.htm). No source snapshot, observed rates, real forecast rows, measured results, logos or third-party artwork are included here. The original research runner in risk.py expects a separately obtained source snapshot; do not run it against the frozen private research workspace. The synthetic demo is the supported standalone workflow. Neither the Board nor any other institution endorses this project.

Code licensing is pending owner confirmation. This candidate is not yet authorized for publication.
