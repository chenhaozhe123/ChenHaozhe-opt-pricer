# Opt-Pricer

A fast, dependency-free CLI tool for European option pricing (Black-Scholes) and implied volatility calculation.

## Features
- Calculate Black-Scholes price for European Call and Put options.
- Solve implied volatility using a robust bisection method.
- Batch processing via standard input/output (JSONL format).
- Store and query calculation history using SQLite.
- Strict input validation and no-arbitrage bounds checking.

## Quick Start

### Local Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Calculate price
optpricer price --S 100 --K 100 --T 1 --r 0.05 --sigma 0.2 --type call

# Calculate implied volatility
optpricer implied-vol --price 10.450583572185565 --S 100 --K 100 --T 1 --r 0.05 --type call

## Docker Execution

If you have Docker installed, you can run this tool without setting up a Python environment:

```bash
docker build -t optpricer .
docker run --rm optpricer price --S 100 --K 100 --T 1 --r 0.05 --sigma 0.2 --type call
