"""
Part 1 (questions 1 and 5): price the call and put swing options on the TTF Q1 2028 forward curve.
Part 3: price the call swing option on each forward curve simulated with the class of Part 2.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

#Make the script works from any folder
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "pricing"))
sys.path.insert(0, str(ROOT / "src" / "simulation"))
from swing_options import Swing_Option
from swing_upper_option import swing_upper_bound
from forward_curve import ForwardCurveSimulator

#Parameters given
K_ATM = 64.815 #EUR/MWh
qmin = 5.0 #GWh/day
qmax = 50.0 #same unit as qmin
Qn = 600.0 #GWh for Q1 2028
IV_ATM = 0.40
#Assumptions used
rf = 0.03
valuation_date = pd.Timestamp("2026-10-23")
#Parameters given for the simulation (Part 2)
a, b, c, d = 0.08, 0.12, 0.15, 0.25
n_paths = 10_000
end_date = pd.Timestamp("2027-12-31")
average_price = 64.815 #EUR/MWh, initial price for every delivery day

def load_ttf_curve(start, end):
    """Use the daily TTF forward curve and only keep the delivery days between start and end."""
    path = ROOT/"data"/"raw_Gas_TTF_Daily_261022.xlsx"
    #We skip the first row which is a header
    data = pd.read_excel(path, header=None, skiprows=1, names=["date", "price"])
    data["date"] = pd.to_datetime(data["date"], format="%d-%m-%Y")
    data["price"] = data["price"].astype(float)
    return data[(data["date"]>=start)&(data["date"]<=end)]

if __name__=="__main__":
    q1_28 = load_ttf_curve("2028-01-01", "2028-03-31")
    #We add the two lists expected by the function valuation()
    ttf_curve = q1_28["price"].tolist()
    maturities = ((q1_28["date"]-valuation_date).dt.days/365).tolist()
    print(f"{len(ttf_curve)} days, average price {q1_28['price'].mean():.2f} EUR/MWh")
    swing = Swing_Option(K_ATM, qmin, qmax, Qn, option_type="call")
    total,base,flex = swing.valuation(ttf_curve, rf, maturities, IV_ATM)
    print("Call swing option, TTF Q1 2028")
    print(f"total: {total:,.0f} EUR")
    print(f"base: {base:,.0f} EUR")
    print(f"flex: {flex:,.0f} EUR")
    print("best days for the call:", [str(day.date()) for day in q1_28.nlargest(4, "price")["date"]])

#Question 5: Price a Put Swing Option using the same method
    put_swing = Swing_Option(K_ATM, qmin, qmax, Qn, option_type="put")
    total_put, base_put, flex_put = put_swing.valuation(ttf_curve, rf, maturities, IV_ATM)
    print("Put swing option, TTF Q1 2028")
    print(f"total: {total_put:,.0f} EUR")
    print(f"base: {base_put:,.0f} EUR")
    print(f"flex: {flex_put:,.0f} EUR")

#Part 3: Upper Bound Solution, we price the call swing option on each simulated forward curve
    delivery_dates = pd.date_range("2028-01-01", "2028-03-31", freq="D")
    simulation_dates = pd.bdate_range(valuation_date, end_date)
    initial_curve = np.full(len(delivery_dates), average_price)
    simulator = ForwardCurveSimulator(initial_curve, delivery_dates, simulation_dates, a, b, c, d, n_paths, np.random.default_rng(42))
    simulated_curves = simulator.simulate()
    #Lower bound on the same initial curve as the simulation, to compare the two methods
    lower_bound, _, _ = swing.valuation(initial_curve.tolist(), rf, maturities, IV_ATM)
    print(f"Part 3: pricing on {n_paths:,} simulated curves (about 1 minute)")
    upper = swing_upper_bound(swing, simulated_curves, valuation_date, simulation_dates[-1])
    prices = upper.valuation(rf, IV_ATM)
    print(f"lower bound on the initial curve: {lower_bound:,.0f} EUR")
    print(f"average price: {upper.average_price():,.0f} EUR")
    print(f"70% quantile price: {upper.quantile_price(0.70):,.0f} EUR")
    #print(f"5% and 95% quantiles: {upper.quantile_price(0.05):,.0f} EUR and {upper.quantile_price(0.95):,.0f} EUR")
    #print(f"scenarios with a negative price: {(prices<0).mean():.0%}")
