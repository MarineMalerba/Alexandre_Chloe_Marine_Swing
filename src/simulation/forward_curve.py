import numpy as np
import pandas as pd

class ForwardCurveSimulator:
    """
    Class to simulate the daily price forward curve (PFC) with a three-factor log-normal model:
    dF/F = a/(T-t+d) dW1 + b/sqrt(T-t+d) dW2 + c dW3
    Parameters:
    ttf_curve: list or array, initial forward price for each delivery day (in EUR/MWh)
    delivery_dates: dates of delivery, same length as ttf_curve
    simulation_dates: dates on which the curve is simulated, the first one is the valuation date
    a: float, weight of the short-term factor, to model an impact that fades quickly
    b: float, weight of the mid-term factor
    c: float, weight of the long-term factor (parallel shift)
    d: float, keeps the volatility finite when the time to maturity gets close to 0
    n_simu: int, number of Monte Carlo scenarios
    rng: numpy random generator, fix its seed to get the same results at each run
    """
    def __init__(self, ttf_curve, delivery_dates, simulation_dates, a, b, c, d, n_simu, rng=None):
        self.ttf_curve = np.array(ttf_curve, dtype=float)
        self.delivery_dates = pd.DatetimeIndex(delivery_dates)
        self.simulation_dates = pd.DatetimeIndex(simulation_dates)
        if len(self.ttf_curve) != len(self.delivery_dates):
            raise ValueError("The TTF curve and the delivery dates must have the same length.")
        if np.any(self.ttf_curve <= 0):
            raise ValueError("Forward prices must be positive in a log-normal model.")
        if d <= 0:
            raise ValueError("d must be positive.")
        if n_simu <= 0:
            raise ValueError("n_simu must be positive.")
        self.a = a
        self.b = b
        self.c = c
        self.d = d
        self.n_simu = n_simu
        self.rng = rng if rng is not None else np.random.default_rng()

    def initialize_prices(self):
        """
        Step 1: create the array of forward prices, every scenario starts from the same daily PFC.
        Returns an array with one row per scenario and one column per delivery date.
        """
        return np.tile(self.ttf_curve, (self.n_simu, 1))

    def time_to_maturity(self, simulation_date):
        """
        Step 2: compute tau, the time left in years between simulation_date and each delivery date.
        Returns an array with one value per delivery date.
        """
        tau = (self.delivery_dates - simulation_date).days.to_numpy() / 365
        if np.any(tau < 0):
            raise ValueError("The simulation date must be before all the delivery dates.")
        return tau

    def factor_loadings(self, tau):
        """
        Step 3: compute the three volatility factors for each delivery date.
        Returns an array with one row per factor and one column per delivery date.
        """
        s1 = self.a / (tau + self.d)
        s2 = self.b / np.sqrt(tau + self.d)
        s3 = np.full_like(tau, self.c)
        #We put the 3 factors in one array (one row for each factor) to multiply them by the shocks later
        return np.stack([s1, s2, s3], axis=0)

    def brownian_shocks(self):
        """
        Step 4: draw three independent standard normal shocks for each scenario, for one simulation step.
        The same three shocks are used for all the delivery dates.
        The factors are all orthogonal like in a PCA, so there is no correlation between them.
        The function returns an array with one row per factor and one column per scenario.
        """
        return self.rng.standard_normal((3, self.n_simu))
        
    def stochastic_log_return(self, sigma, shocks, dt):
        """
        Step 5: compute the random part of the log-return, the shocks are scaled by sqrt(dt).
        Returns an array with one row per scenario and one column per delivery date.
        """
        return shocks.T @ sigma * np.sqrt(dt)

    def ito_correction(self, sigma, dt):
        """
        Step 6: compute the Ito correction, -0.5 * total instantaneous variance * dt (independent factors).
        Returns an array with one value per delivery date.
        """
        return -0.5 * np.sum(sigma**2, axis=0) * dt

    def update_prices(self, prices, log_return, correction):
        """
        Step 7: update the forward prices with the stochastic log-return and the Ito correction.
        Returns an array with one row per scenario and one column per delivery date.
        """
        return prices * np.exp(log_return + correction)
    
    def simulate(self,store_all=False):
        """
        Step 8: repeat steps 2 to 7 for every simulation date, updating the daily PFC of every scenario.
        Step 9: return the simulation results.
        Returns a DataFrame with one row per delivery date and one column per scenario,
        with the simulated forward prices in EUR/MWh at the last simulation date.
        """
        prices = self.initialize_prices()
        #If we set store_all as True we will store the daily PFCs for every date
        if store_all:
            self.all_curves = np.zeros((len(self.simulation_dates), self.n_simu, len(self.delivery_dates)))
            self.all_curves[0] = prices
        for i in range(len(self.simulation_dates) - 1):
            # tau and sigma are taken at the start of the step
            tau = self.time_to_maturity(self.simulation_dates[i])
            sigma = self.factor_loadings(tau)
            # calendar days between two simulation dates (3 days over a weekend)
            dt = (self.simulation_dates[i+1] - self.simulation_dates[i]).days / 365
            shocks = self.brownian_shocks()
            log_return = self.stochastic_log_return(sigma, shocks, dt)
            correction = self.ito_correction(sigma, dt)
            prices = self.update_prices(prices, log_return, correction)
            if store_all:
                self.all_curves[i+1] = prices
        results = pd.DataFrame(prices.T, index=self.delivery_dates)
        results.index.name = "Delivery date"
        results.columns.name = "Scenario"
        return results
        

if __name__ == "__main__":
    #Initial parameters
    a, b, c, d = 0.08, 0.12, 0.15, 0.25
    n_paths = 10_000
    rng = np.random.default_rng(42)
    valuation_date = pd.Timestamp("2026-10-23")
    end_date = pd.Timestamp("2027-12-31")
    delivery_dates = pd.date_range("2028-01-01", "2028-03-31", freq="D")
    simulation_dates = pd.bdate_range(valuation_date, end_date)

    # Initial daily PFC: we assume the Q1 2028 forward price for every delivery day
    average_price = 64.815 #EUR/MWh
    initial_curve = np.full(len(delivery_dates), average_price)

    simulator = ForwardCurveSimulator(initial_curve, delivery_dates, simulation_dates, a, b, c, d, n_paths, rng)

    #Step 1: Create a NumPy array containing one forward price per Monte Carlo scenario and delivery date. Initialize every scenario using the same daily PFC.
    prices = simulator.initialize_prices()
    print("Test step 1: initial prices")
    print("shape (scenarios, delivery dates):", prices.shape)
    print("average price:", prices.mean())

    #Step 2: For each simulation date, calculate the remaining time to every delivery date
    tau_start = simulator.time_to_maturity(simulation_dates[0])
    tau_end = simulator.time_to_maturity(simulation_dates[-1])
    print("Test step 2: time to maturity in years (first and last delivery date)")
    print("on", simulation_dates[0].date(), ":", tau_start[0], tau_start[-1])
    print("on", simulation_dates[-1].date(), ":", tau_end[0], tau_end[-1])

    #Step 3: a.	For every delivery date, calculate the three volatility factors:
    # s1 = a / (tau + d), 
    # s2 = b / np.sqrt(tau + d), 
    # s3 = np.full_like(tau, c)
    sigma_start = simulator.factor_loadings(tau_start)
    sigma_end = simulator.factor_loadings(tau_end)
    print("Test step 3: volatility factors s1, s2, s3 (first delivery date)")
    print("shape (factors, delivery dates):", sigma_start.shape)
    print("on", simulation_dates[0].date(), ":", sigma_start[:, 0])
    print("on", simulation_dates[-1].date(), ":", sigma_end[:, 0])

    #Step 4: Generate three independent standard normal random variables for each Monte Carlo scenario and simulation step.
    shocks = simulator.brownian_shocks()
    print("Test step 4: Brownian shocks (first step)")
    print("shape (factors, scenarios):", shocks.shape)
    print("mean and std:", shocks.mean(), shocks.std())

    #Step 5: Using the factor loadings and Brownian shocks, calculate the stochastic component of the log-return for every delivery date and scenario.
    dt = (simulation_dates[1] - simulation_dates[0]).days / 365
    log_return = simulator.stochastic_log_return(sigma_start, shocks, dt)
    print("Test step 5: stochastic log-return (first step)")
    print("shape (scenarios, delivery dates):", log_return.shape)

    #Step 6: Calculate the appropriate correction term using the total instantaneous variance of each forward price.
    correction = simulator.ito_correction(sigma_start, dt)
    print("Test step 6: Ito correction (first step, first delivery date)")
    print(correction[0])

    #Step 7: Update the forward prices using the stochastic log-return and the Ito correction.
    prices = simulator.update_prices(prices, log_return, correction)
    print("Test step 7: updated prices after the first step")
    print("shape (scenarios, delivery dates):", prices.shape)
    print("average price:", prices.mean())

    #Step 8: Repeat Steps 2–7 for every simulation date, storing the resulting daily PFCs.
    #Step 9: Return a pandas DataFrame containing the simulated daily Price Forward Curves
    # New simulator with the same seed, so the full simulation does not depend on the tests above
    simulator = ForwardCurveSimulator(initial_curve, delivery_dates, simulation_dates, a, b, c, d, n_paths, np.random.default_rng(42))
    results = simulator.simulate()
    print("Test steps 8-9: simulated daily PFCs on", simulation_dates[-1].date(), "(EUR/MWh)")
    print("shape (delivery dates, scenarios):", results.shape)
    print(results.iloc[:, :5].head())
    print("average price:", results.values.mean())
