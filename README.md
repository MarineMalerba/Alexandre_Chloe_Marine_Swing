# Alexandre_Chloe_Marine_Swing
The goal of this project was to price a swing option on the TTF gas forward curve for Q1 2028. The first step was to find the lower bound using the Keppo method. Since this method only uses one forward curve, we then simulated 10 000 curves and priced the option on each of them to get an upper bound.

All our written answers to the questions are in the file *ANSWERS.md*.

## How the project is structured 
Part 1 (in src/pricing):
- forward.py: This part of the code is for the pricing of the forward on the qmin volume
- european_options.py: This is the part of the code used for the pricing of the daily European calls and puts
- swing_options.py: it uses the two files described above to price a swing option, call (Q1) and put (Q5).

Part 2 (in src/simulation):
- forward_curve.py: In this part we simulate the 10 000 forward curves, using the 3 volatility factors.

Part 3 (in src/pricing):
- swing_upper_option.py: Here, the code takes each curve simulated in Part 2 and prices the swing option on each one, so we can look at the average and the 70% quantile.

Other files:
- scripts/main_run.py: the file to run to get all the prices of Part 1 and Part 3
- data: the TTF forward curve data given with the project (date of 22/10/2026)
- - results: We chose to add a summary of our results, in case the code does not run properly on another computer.
- requirements.txt: All Python packages needed to run the code.
- guidelines.docx: the word document with the guidelines of the project.

## How to run the code 
From the main folder of the project, please execute these commands:

    pip install -r requirements.txt
    python scripts/main_run.py
    python src/simulation/forward_curve.py
    
main_run.py should take around 1 minute to run because it has to price the option on the 10 000 curves. forward_curve.py shows the steps of the simulation (Part 2) and should run quite quickly.
