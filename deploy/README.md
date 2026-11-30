# Public deployment

Canonical public URL: https://llm.xlap.pl/

Cloudflare Worker `llm-gateway-ranking` route `llm.xlap.pl/*`, proxied CNAME to `elconcept.github.io`. Worker serves the static frontend from the public GitHub repository and reads `data/catalog.json` as Actions updates it. Before the first snapshot exists it displays only candidates from `catalog/seeds.json`, explicitly queued. No credentials, upstream code copies, or arbitrary proxy paths are exposed. Deploy `worker.js` to update the Worker itself.
