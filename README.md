# dealer-inventory-search

A small, dependency-free Python toolkit for searching a network of car dealer inventories.
Give it a list of dealer stores and their inventory feeds, describe the car you want, and it returns a ranked,
de-duplicated list. A watch mode reports what is new or dropped in price since the last run.

This is a simplified, open version of a dealer-network search workflow originally built and run with Grok and other AI agents.
It contains the core logic only. It is not the full private production system, and it ships with no dealer, customer, or inventory data.

## What it does

1. **Store list and eligibility** (`stores.py`): loads a CSV of stores and keeps only stores whose `status` is `in`,
   whose `tier` is allowed by your config, and (optionally) that are within a maximum distance.
2. **Readers** (`readers.py`): reads a JSON inventory feed per store from a local file or an http(s) URL you are allowed to read.
   Per-host rate limiting is built in. A store that can't be read is reported as `unread` in the coverage summary, never silently skipped.
3. **Normalize** (`normalize.py`): maps differing feed field names (`modelYear`/`year`, `internetPrice`/`price`, ...) into one flat schema.
   Prices and miles are parsed from strings like `$31,995` or `42,100 mi`.
4. **VIN check** (`vin.py`): validates the 17-character VIN check digit and drops malformed or placeholder VINs.
   The car is kept, but its bad VIN is removed.
5. **Match** (`query.py`): filters by make, model, year range, max miles, max price, condition, trims and keywords.
   Unknown miles or price doesn't reject a car. It is flagged for a human to confirm.
6. **Rank and de-duplicate** (`rank.py`): one row per VIN, ordered by closeness to a target price, then lower miles, then newer year.
7. **Watch mode** (`watch.py`): saves each run's results under a name and reports new listings and price drops of $500 or more since the previous run.

## Run it (example data)

Requires Python 3.10+ and nothing else.

```bash
python3 -m unittest discover -s tests

# Search the bundled example network (fictional dealers, fake inventory)
python3 -m dealer_search --model Cayenne --max-miles 50000 --target-price 41000
python3 -m dealer_search --model Macan --max-miles 49000 --max-price 40000 --json

# Watch mode: first run reports everything as new, later runs report only changes
python3 -m dealer_search --model Macan --max-miles 49000 --watch macan
```

Everything under `examples/` is **example data**: `config.example.json` (config), `stores.example.csv` (fictional stores),
and `feeds/*.json` (fake listings with synthetic VINs).

## Use your own data

Copy `examples/config.example.json` and `examples/stores.example.csv`, then point `--config` (or the `DEALER_SEARCH_CONFIG`
environment variable) at your copy.

Store CSV columns: `dealer, city, tier, status, distance_miles, feed`. Lines starting with `#` are ignored.
`feed` is a local path (relative to the config file) or a URL returning a JSON list of vehicles, or `{"vehicles": [...]}`.

Only read feeds and sites you have permission to read, and respect their terms and robots.txt.

## Layout

```
dealer_search/   core package (stores, readers, normalize, vin, query, rank, search, watch, cli)
examples/        example config, fictional store list, fake feeds
tests/           unit tests (python3 -m unittest discover -s tests)
```

## License

MIT. See `LICENSE`.
