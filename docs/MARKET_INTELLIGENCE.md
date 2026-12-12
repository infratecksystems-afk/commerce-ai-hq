# Market intelligence method

1. Watchlist of topics across categories (seeded with 32, any category allowed).
2. Monthly Wikipedia pageviews per topic, 36 months.
3. Metrics: YoY growth, 3-month momentum, acceleration, seasonality (24+ months), anomaly z-score.
4. Class: emerging, sustained_growth, seasonal, spike, stable, declining, insufficient_data. Spikes are discounted.
5. Trend score 0-100 and a separate confidence (history length + noise).
6. Emerging / sustained topics with score >= 60 become opportunities with the evidence and a list of what is missing.
Research sessions can add candidates via `research_import.py`; each item must have a source link.
