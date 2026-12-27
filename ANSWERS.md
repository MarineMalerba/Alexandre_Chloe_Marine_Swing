# Part 1 

## 2. Is it correct to use only the ATM vol? if not why?
No, it is not correct to use only the ATM vol. We use the ATM implied volatility as a simplification, since ATM options are the most liquid.
First, it assumes there is no skew, as we use ATM vol for all options, even for OTM or ITM options. The thing is, a swing option is a strip of options with different maturities and some of them are ITM (in the data, some days are below or above 64.815 EUR/MWh) and some others OTM and should thus not be priced using ATM vol.
Second, only using one ATM vol means that we are underestimating the short-term volatility, precisely when it is highest and where the largest number of trades take place.
Third, for the forward curve simulation (Part 2), the model relies on a static correlation based on past data and keeps it fixed, whereas in reality it should be variable.

## 3. TTF is the most liquid hub in Europe, how would you use TTF volatility surface to get an implied volatility surface of another hub ?
Since TTF is the most liquid hub in Europe, we can use its volatility surface to reproduce the implied volatility surface of a less liquid hub (just like we used Germany's volatility surface to build France's in the course).
First, we need to compare the historical volatilities of TTF and the target hub month by month across the different maturities. Since there is usually more volatility on the short term, we use historical data on the front month to estimate the short-term part of the curve.
Then, we determine the 50 delta (ATM) volatilities for the target hub, as ATM options are the most liquid. To do so, we multiply the TTF ATM vol by the ratio of the historical volatilities (target hub / TTF) for each maturity. To get the rest of the smile (OTM/ITM strikes), we compute the ratio of OTM and ITM volatilities relative to the ATM volatility on TTF, and apply those same ratios to the target hub's vols.
However, we still have to keep in mind the limits mentioned in question 2.

## 4. Do we need to alter the code to take into Qmin and Qmax if they exist ? How would you alter the code to take into account a Qmin and Qmax ? 
In a certain way, yes we need to alter the code, but only if Qmin and Qmax really limit and impact the total volume. In practice, Qmin exists because the holder has to pay a penalty if the total volume is below this level (take or pay).
For example, in our case if qmin=5 and qmax=50 (GWh/day), the total volume would already be between 455 and 4550 GWh. Therefore, a Qmin below 455 and a Qmax above 4550 would not change anything in the code and don't need to be taken into account. For Qmax, the code is already taking its value into account using Qn, since we stop exercising the options once Qn is reached. For Qmin, we have to alter the code, if adding qmin every day is not enough to reach Qmin, the holder of the option will have to buy the missing quantity (Qmin - total qmin, with total qmin=455 GWh). To take this into account, we will allocate this missing volume to the days where we have the highest S-K and account for it as a forward and not an option since the holder has the obligation to buy this additional quantity. Then, the volume left between Qmin and Qmax is priced as options, like before.
If we take Qmin=520 GWh, the holder has to buy 65 GWh more than the 455 GWh. We put 45 GWh on the day with the highest S-K (the maximum we can add per day) and 20 GWh on the second one, both as forwards. The 80 GWh left to reach Qn=600 are priced as options. Since we use forwards instead of options to take into account this difference we expect a lower price (less flexibility) and lower value of the swing option sold.

## 5. Price a Put Swing Option using the same methods.
