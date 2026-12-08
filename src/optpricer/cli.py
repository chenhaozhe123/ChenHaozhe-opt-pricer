import argparse
import json
import sys

from .domain import OptionInput, OptionType
from .implied_vol import implied_volatility
from .pricing import black_scholes_price, validate_option
from .storage import HistoryRepository


def _emit(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False, allow_nan=False))


def _err(message: str) -> int:
    print(json.dumps({"error": message}, ensure_ascii=False), file=sys.stderr)
    return 2


def _option_from_args(args: argparse.Namespace) -> OptionInput:
    return OptionInput(
        S=args.S,
        K=args.K,
        T=args.T,
        r=args.r,
        sigma=args.sigma,
        option_type=OptionType(args.type),
    )


def cmd_price(args: argparse.Namespace) -> int:
    opt = _option_from_args(args)
    validate_option(opt)
    price = black_scholes_price(opt)
    request = {
        "S": args.S,
        "K": args.K,
        "T": args.T,
        "r": args.r,
        "sigma": args.sigma,
        "type": args.type,
    }
    HistoryRepository(args.db).save("price", request, {"price": price})
    _emit({"price": price})
    return 0


def cmd_implied_vol(args: argparse.Namespace) -> int:
    iv = implied_volatility(
        market_price=args.price,
        S=args.S,
        K=args.K,
        T=args.T,
        r=args.r,
        option_type=OptionType(args.type),
    )
    request = {
        "S": args.S,
        "K": args.K,
        "T": args.T,
        "r": args.r,
        "market_price": args.price,
        "type": args.type,
    }
    HistoryRepository(args.db).save(
        "implied_vol", request, {"implied_volatility": iv}
    )
    _emit({"implied_volatility": iv})
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    for line_no, line in enumerate(sys.stdin, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            opt = OptionInput(
                S=float(obj["S"]),
                K=float(obj["K"]),
                T=float(obj["T"]),
                r=float(obj["r"]),
                sigma=float(obj["sigma"]),
                option_type=OptionType(str(obj["type"]).lower()),
            )
            validate_option(opt)
            _emit({"line": line_no, "price": black_scholes_price(opt)})
        except Exception as exc:
            _emit({"line": line_no, "error": str(exc)})
    return 0


def cmd_history(args: argparse.Namespace) -> int:
    _emit({"items": HistoryRepository(args.db).recent(args.limit)})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="optpricer", description="European Option Pricing CLI")
    parser.add_argument("--db", default="optpricer.db", help="Path to SQLite history database")
    sub = parser.add_subparsers(required=True)

    price = sub.add_parser("price", help="Calculate the price of a European option")
    price.add_argument("--S", type=float, required=True, help="Spot price")
    price.add_argument("--K", type=float, required=True, help="Strike price")
    price.add_argument("--T", type=float, required=True, help="Time to maturity in years")
    price.add_argument("--r", type=float, required=True, help="Risk-free interest rate")
    price.add_argument("--sigma", type=float, required=True, help="Volatility")
    price.add_argument("--type", choices=["call", "put"], default="call", help="Option type")
    price.set_defaults(func=cmd_price)

    iv = sub.add_parser("implied-vol", help="Calculate implied volatility")
    iv.add_argument("--price", type=float, required=True, help="Market price of the option")
    iv.add_argument("--S", type=float, required=True)
    iv.add_argument("--K", type=float, required=True)
    iv.add_argument("--T", type=float, required=True)
    iv.add_argument("--r", type=float, required=True)
    iv.add_argument("--type", choices=["call", "put"], default="call")
    iv.set_defaults(func=cmd_implied_vol)

    batch = sub.add_parser("batch", help="Read JSONL from stdin and print JSONL results")
    batch.set_defaults(func=cmd_batch)

    history = sub.add_parser("history", help="Show recent calculation history")
    history.add_argument("--limit", type=int, default=10, help="Number of records to show")
    history.set_defaults(func=cmd_history)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        return _err(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
