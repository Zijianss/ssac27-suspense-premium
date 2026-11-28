# The Time Value of a Trophy: Terminal-Uncertainty Resolution and Price Reversal in Sports Collectible Markets

Data and code for the full manuscript submitted to the MIT Sloan Sports Analytics Conference (SSAC27) Research Paper Competition, Business of Sports track (Paper ID 114).

Every price in this repository is a public secondary-market sale recorded by [Card Ladder Pro](https://cardladder.com). No proprietary trading records are used.

## Main result in one paragraph

For the 2019–2025 NBA Finals, I compare PSA 10 Prizm card prices over the 14 days before and after the deciding game, net of two control cards. Champion (Finals MVP) cards are flat on average (−1.2%, n = 7, p = .82). Runner-up cards fall 30.8% (n = 4, p = .015). Averaged over the winner and the loser of the same Finals, prices fall in all four clean Finals (mean −15.7%, p = .013). None of 20,000 placebo draws from earlier playoff windows falls that far. The premium for the open series disappears through the loser's card, not through a reversal in the winner's. The four-case pilot that motivated the project (folder `data/`, top level) suggested a winner reversal; the pre-specified panel does not support it.

## Reproduce

```bash
pip install pandas numpy scipy matplotlib
python scripts/build_panel.py          # raw sales -> filtered analysis file
python scripts/panel_event_study.py    # every panel statistic in the paper (Tables 2-4, Section 5)
python scripts/make_panel_figure.py    # Figures 1 and 2 -> figures/
python scripts/statistical_tests.py    # pilot statistics (Table B1, Section 5.1)
python scripts/robustness_extra.py     # pilot robustness, Messi and Haliburton G7 contrast cases
```

Output of each run is saved in `results/`.

## Files

```
data/panel/cardladder_raw_sales.csv   Raw Card Ladder pull (7,055 sales): pull id, date, price, seller (hashed), sale type, listing title
data/panel/panel_sales.csv            Filtered analysis file (4,289 PSA 10 base and Silver sales) produced by build_panel.py
data/*.csv                            Pilot event files (Tatum, Brown, Gilgeous-Alexander, Haliburton), contrast cases, Brown 14-day check
scripts/                              Code; see above
results/                              Per-card event results and console output
figures/                              Figures in the manuscript
```

## Panel rules (fixed before estimation)

- Events: deciding game of every NBA Finals, 2019–2025.
- Cards: earliest Panini Prizm base card, PSA 10, of the champion's Finals MVP and the runner-up's leading star (plus Jayson Tatum 2024, used in the pilot).
- Inclusion: at least three sales on each side of the event in the window.
- Window: days −14..−1 vs +1..+14; day 0 excluded. Checks at ±7 and ±21 days.
- Title filter: PSA 10, set year present, no other card number, no parallel, autograph, serial number, other grader, lower grade or lot (`build_panel.py`).
- Controls: Luka Dončić 2018 Prizm #280 and Zion Williamson 2019 Prizm #248 in years their players were not in the Finals.
- Inference: card-specific placebo dates (days −60..−16), day-level aggregation, event-level t and Wilcoxon tests; pair placebo with 20,000 draws, seed 1.

## Limitations

Four usable Finals pairs; the pair test assumes winners' and losers' cards respond symmetrically to the outcome; two control cards are a thin market benchmark; one card per player; listing-title classification will misclassify some sales. Card Ladder's PSA 10 coverage before 2019 is too thin for these cards. Details are in Section 7 of the manuscript.

## Data source and license

Code: MIT license. Sale records are public marketplace transactions aggregated by Card Ladder Pro; please credit Card Ladder Pro as the aggregator. Seller names are replaced by short hashes.
