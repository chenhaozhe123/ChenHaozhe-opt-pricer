from optpricer.domain import OptionInput, OptionType
from optpricer.pricing import black_scholes_price

def test_call_known_value():
    opt = OptionInput(100, 100, 1, 0.05, 0.2, OptionType.CALL)
    assert abs(black_scholes_price(opt) - 10.450583572185565) < 1e-6
