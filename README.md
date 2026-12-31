# quotedesk-nebius-agent-router
Disposable Nebius hackathon build: an agent router that uses Nebius Token Factory to turn plain-English freight requests into structured QuoteDesk quote requests. QuoteDesk core IP is not included.

## What it does

QuoteDesk is an agent-ready freight quote page. This disposable router is the Nebius-powered front door: a Nebius Token Factory model extracts origin, destination, weight, mode, ready date and cargo from plain English, then a deterministic estimator returns an indicative SGD price with human confirmation required. No price is invented by the model.

## Run it

Offline demo (no key, no dependencies, Python 3 standard library only):

    python3 app.py --demo "Ship 500kg of electronics from Singapore to Rotterdam by sea, ready Friday"

With Nebius Token Factory:

    export NEBIUS_API_KEY=your_key
    export NEBIUS_MODEL=meta-llama/Llama-3.3-70B-Instruct
    python3 app.py "Ship 500kg of electronics from Singapore to Rotterdam by sea, ready Friday"

Base URL defaults to https://api.tokenfactory.nebius.com/v1/ and can be overridden with NEBIUS_BASE_URL.

## Links

- Live QuoteDesk demo: https://dashing-crostata-648a38.netlify.app/
- Agent contract: https://dashing-crostata-648a38.netlify.app/agents.json

All rights reserved. This hackathon build is published for judging; QuoteDesk core IP is not included or licensed here.
