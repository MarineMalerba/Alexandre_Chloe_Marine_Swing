# Part 1 
## 1. Price of the swing option (call) on Q1 2028
Unlike a vanilla option, which can be exercised only once, a swing option can be exercised several times (strip of options) as long as storage is available.
Here, the code returns a value of 911 756 EUR for the swing call option and the given parameters. This can be decomposed into -704 638 EUR for the forwards and 1 616 394 EUR for the calls. For this calculation, we used a risk-free rate of 3% (assumption) and the 23/10/2026 as the valuation date, the date given in Part 2.
The forward part is negative, as we could have expected, since the average price of the curve (63.20 EUR/MWh) is below the current strike (64.815), so buying the qmin volume at K means losing money.


## 2. Is it correct to use only the ATM vol? if not why?
No, it is not correct to use only the ATM vol. We use the ATM implied volatility as a simplification, since ATM options are the most liquid.
First, it assumes there is no skew, as we use ATM vol for all options, even for OTM or ITM options. The thing is, a swing option is a strip of options with different maturities and some of them are ITM (in the data, some days are below or above 64.815 EUR/MWh) and some others OTM and should thus not be priced using ATM vol.
Second, only using one ATM vol means that we are underestimating the short-term volatility, precisely when it is highest and where the largest number of trades take place. 

## 3. TTF is the most liquid hub in Europe, how would you use TTF volatility surface to get an implied volatility surface of another hub ?
Since TTF is the most liquid hub in Europe, we can use its volatility surface to reproduce the implied volatility surface of a less liquid hub (just like we used Germany's volatility surface to build France's in the course).
First, we need to compare the historical volatilities of TTF and the target hub month by month across the different maturities. Since there is usually more volatility on the short term, we use historical data on the front month to estimate the short-term part of the curve.
Then, we determine the 50 delta (ATM) volatilities for the target hub, as ATM options are the most liquid. To do so, we multiply the TTF ATM vol by the ratio of the historical volatilities (target hub / TTF) for each maturity. To get the rest of the smile (OTM/ITM strikes), we compute the ratio of OTM and ITM volatilities relative to the ATM volatility on TTF, and apply those same ratios to the target hub's vols.  This last step assumes that the smile has the same shape on both hubs.
However, we still have to keep in mind the limits mentioned in question 2.

## 4. Do we need to alter the code to take into Qmin and Qmax if they exist ? How would you alter the code to take into account a Qmin and Qmax ? 
In our case Qn = Qmin = Qmax = 600 GWh, so the code allocates exactly Qn over the period and doesn't need separate Qmin and Qmax arguments. If Qmin and Qmax were different, we would have to add them as arguments: the volume needed to reach Qmin would be priced as forwards, since it is an obligation, and the volume between Qmin and Qmax as options.
So, yes we need to alter the code if we have different values, but only if Qmin and Qmax really limit and impact the total volume. In practice, Qmin comes from a take-or-pay clause: the holder has to pay for at least Qmin over the period, whether the gas is needed or not, so we treat Qmin as an obligation to buy.
For example, in our case if qmin=5 and qmax=50 (GWh/day), the total volume would already be between 455 and 4550 GWh. Therefore, a Qmin below 455 and a Qmax above 4550 would not change anything in the code and don't need to be taken into account. For Qmax, the code is already taking its value into account using Qn, since we stop exercising the options once Qn is reached. For Qmin=!Qmax, we have to alter the code, if adding qmin every day is not enough to reach Qmin, the holder of the option will have to buy the missing quantity (Qmin - total qmin, with total qmin=455 GWh). To take this into account, we will allocate this missing volume to the days where we have the highest S-K and account for it as a forward and not an option since the holder has the obligation to buy this additional quantity. Then, the volume left between Qmin and Qmax is priced as options, like before.
If we take Qmin=520 GWh, the holder has to buy 65 GWh more than the 455 GWh. We put 45 GWh on the day with the highest S-K (the maximum we can add per day) and 20 GWh on the second one, both as forwards. The 80 GWh left to reach Qn=600 are priced as options. Since we use forwards instead of options to take into account this difference we expect a lower price (less flexibility) and lower value of the swing option sold.

## 5. Price a Put Swing Option using the same methods
Holding a Put Swing Option means that the holder has the right to sell gas at K instead of buying it, and earns money when the spot price S is below K, so we optimise K-S (instead of S-K for the call). The days with the best payoff are thus the ones with the lowest prices on the forward curve. We are short the forward for the qmin volume since the holder has the obligation to sell qmin every day at the price K, so its value is K-S. The daily options are puts instead of calls. With the same parameters as in question 1, we get a value of 2 950 610 EUR (704 638 EUR for the forwards and 2 245 972 EUR for the puts).
As expected, the put is worth more than the call (911 756 EUR) because the average price of the curve is 63.20 EUR/MWh, which is below the strike of 64.815, so selling at K is more interesting than buying at K.

# Part 2
In this second part, the curve simulation Part, the parameters a,b,c,d were already given so we only had to compute the vol using the volatility factors. With these values, we got a simulated vol between 21% and 25%, which is lower than the 40% ATM vol used in Part 1.
The average price of the simulated curves obtained is very close to our initial price (64.85 vs 64.815 EUR/MWh), which is what we expected since there is no drift or any new term that would change the average price.
However, we obtained very different values for the curves from one scenario to another, meaning that looking only at the average level may not be enough (we look at this in Part 3).
We also saw that the vol obtained is higher for the first days of January than for other dates such as end of March, showing that the vol increases when we get closer to the delivery date.
