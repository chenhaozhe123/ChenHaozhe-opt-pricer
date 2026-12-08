import math

from .domain import OptionInput, OptionType


def _norm_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def validate_option(opt: OptionInput, allow_zero_sigma: bool = False) -> None:
    values = (opt.S, opt.K, opt.T, opt.r, opt.sigma)
    if not all(math.isfinite(v) for v in values):
        raise ValueError("All numeric inputs must be finite.")
    if opt.S <= 0 or opt.K <= 0:
        raise ValueError("Spot price (S) and strike price (K) must be positive.")
    if opt.T <= 0:
        raise ValueError("Time to maturity (T) must be positive.")
    if not allow_zero_sigma and opt.sigma <= 0:
        raise ValueError("Volatility (sigma) must be positive.")
    if opt.sigma < 0:
        raise ValueError("Volatility (sigma) must be non-negative.")


def black_scholes_price(opt: OptionInput) -> float:
    """Calculate the Black-Scholes price of a European option without dividends."""
    sqrt_t = math.sqrt(opt.T)
    d1 = (math.log(opt.S / opt.K) + (opt.r + 0.5 * opt.sigma**2) * opt.T) / (
        opt.sigma * sqrt_t
    )
    d2 = d1 - opt.sigma * sqrt_t
    discount = math.exp(-opt.r * opt.T)

    if opt.option_type == OptionType.CALL:
        return opt.S * _norm_cdf(d1) - opt.K * discount * _norm_cdf(d2)
    return opt.K * discount * _norm_cdf(-d2) - opt.S * _norm_cdf(-d1)


def vega(opt: OptionInput) -> float:
    sqrt_t = math.sqrt(opt.T)
    d1 = (math.log(opt.S / opt.K) + (opt.r + 0.5 * opt.sigma**2) * opt.T) / (
        opt.sigma * sqrt_t
    )
    return opt.S * _norm_pdf(d1) * sqrt_t
