import numpy as np
import pandas as pd

class swing_upper_bound:
    """
    We create a class to price the swing option on each simulated forward curve in Part 2, using the lower bound solution found.
    The curves simulated in Part 2 are taken as an input (last simulation date values).
    Parameters:
    swing_option: the call or put contract to price
    simulated_curves: DataFrame, one row per delivery date and one column per scenario
    valuation_date: the date of the price searched
    simulation_date: the date of the simulated curves (last simulation date)
    """
    
    def __init__(self, swing_option, simulated_curves, valuation_date, simulation_date):
        self.swing_option = swing_option
        self.simulated_curves = simulated_curves
        self.valuation_date = pd.Timestamp(valuation_date)
        self.simulation_date = pd.Timestamp(simulation_date)
        if self.simulation_date<self.valuation_date:
          raise ValueError("The simulation date has to be after the valuation date")
        if self.simulation_date>simulated_curves.index[0]:
          raise ValueError("The simulation date must be before the delivery dates")

    def valuation(self, rf_rate, sigma):
        """
        We price the swing option on every curve simulated in Part2 and store the price returned for each scenario in an array
        """
        #Since we know the curves at the simulation date, we only have to measure the time left after this date
        maturities = ((self.simulated_curves.index - self.simulation_date).days / 365).tolist()
        #Discounting of the price at the simulation date to get its value at the valuation date
        discount_factor = np.exp(-rf_rate * (self.simulation_date - self.valuation_date).days / 365)
        prices = []
        for scenario in self.simulated_curves.columns:
            curve = self.simulated_curves[scenario].tolist()
            total, base, flex = self.swing_option.valuation(curve, rf_rate, maturities, sigma)
            prices.append(total * discount_factor)
        self.prices = np.array(prices)
        return self.prices

    def average_price(self):
        """ returns the average of all the simulated prices"""
        return self.prices.mean()

    def quantile_price(self, level=0.70):
        """
        This function computes the price at the 70% quantile of the distribution of the simulated prices.
        We choose a level of 0.70 since it was mentioned during the class as a good level when we are the seller of the option. When we are the seller, we want a safety margin above the average price,
        but a higher quantile (95% for example) would give a price too high for a buyer. This level depends on the risk appetite, so it can be changed to reflect this.
        """
        return np.quantile(self.prices, level)
