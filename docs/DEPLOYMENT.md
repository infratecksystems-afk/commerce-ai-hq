# Deployment

Local: `python -m commerce_hq worker` + `python -m commerce_hq serve`.
Container: `docker build -t commerce-ai-hq .` then run the API (default CMD) and a second container with `python -m commerce_hq worker`, sharing `/data`.

Phase 7 plan (needs owner approval if paid): one small always-on container host + managed Postgres, secrets in the host's secret store,
daily DB backup, `/api/health` monitored, rollback = redeploy previous image tag. CI runs the tests on every PR.
