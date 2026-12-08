import math

from .domain import OptionInput, OptionType
from .pricing import black_scholes_price, validate_option


def _bounds(S: float, K: float, T: float, r: float, option_type: OptionType) -> tuple[float, float]:
    discount = math.exp(-r * T)
    if option_type == OptionType.CALL:
        return max(S - K * discount, 0.0), S
    return max(K * discount - S, 0.0), K * discount


def implied_volatility(
    market_price: float,
    S: float,
    K: float,
    T: float,
    r: float,
    option_type: OptionType,
    tol: float = 1e-10,
    max_iter: int = 100,
) -> float:
    """Solve implied volatility using a robust bisection method on [1e-8, 5.0]."""
    if market_price < 0 or not math.isfinite(market_price):
        raise ValueError("Market price must be a finite non-negative number.")

    base = OptionInput(S, K, T, r, 1e-8, option_type)
    validate_option(base, allow_zero_sigma=True)

    lower, upper = _bounds(S, K, T, r, option_type)
    if market_price < lower - 1e-10:
        raise ValueError("Market price is below the no-arbitrage lower bound.")
    if market_price > upper + 1e-10:
        raise ValueError("Market price is above the no-arbitrage upper bound.")
    if market_price <= lower + 1e-12:
        return 1e-8

    def price_at(sigma: float) -> float:
        return black_scholes_price(OptionInput(S, K, T, r, sigma, option_type))

    lo, hi = 1e-8, 5.0
    if price_at(hi) < market_price:
        raise ValueError("Market price is not attainable with sigma <= 5.0.")

    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        price = price_at(mid)
        if abs(price - market_price) <= tol:
            return mid
        if price < market_price:
            lo = mid
        else:
            hi = mid

    return (lo + hi) / 2.0
