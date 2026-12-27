"""Part 1, question 1: price the call swing option on the TTF Q1 2028 forward curve."""
import sys
from pathlib import Path
import pandas as pd

#Make the script works from any folder
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "pricing"))
from swing_options import Swing_Option

#Parameters given
K_ATM = 64.815 #EUR/MWh
qmin = 5.0 #GWh/day
qmax = 50.0 #same unit as qmin
Qn = 600.0 #GWh for Q1 2028
IV_ATM = 0.40
#Assumptions used
rf = 0.03
valuation_date = pd.Timestamp("2026-10-23")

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

#Question 5: Price a Put Swing Option using the same method
    put_swing = Swing_Option(K_ATM, qmin, qmax, Qn, option_type="put")
    total_put, base_put, flex_put = put_swing.valuation(ttf_curve, rf, maturities, IV_ATM)
    print("Put swing option, TTF Q1 2028")
    print(f"total: {total_put:,.0f} EUR")
    print(f"base: {base_put:,.0f} EUR")
    print(f"flex: {flex_put:,.0f} EUR")
