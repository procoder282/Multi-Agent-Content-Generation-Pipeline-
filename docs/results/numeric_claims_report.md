# Numeric-claims robustness check

Only claims containing a digit (statistics, counts, dates). Includes some incidental numbers (for example 'five megatrends'). Supported means found in the retrieved snippets; it does not mean true.

| Variant | Posts | Numeric claims / post | Supported (all evidence) | Supported (independent only) | Supported / post (independent only) | Contradicted |
|---|---|---|---|---|---|---|
| baseline | 15 | 0.47 | 0% | 0% | 0.00 | 1 |
| linear | 15 | 7.47 | 2% | 2% | 0.13 | 3 |
| feedback | 15 | 6.93 | 0% | 0% | 0.00 | 3 |
| grounded | 15 | 2.67 | 95% | 60% | 1.60 | 0 |

## Claims labelled contradicted (review by hand)

- feedback t10: IDC forecasts 28.7 million professional developers by 2025
- feedback t10: SlashData estimates 78.5 million developers worldwide in 2022
- feedback t06: The median base salary for software engineers with a master’s is about 12% higher than the $95,000 median for bachelor-only peers
- linear t02: The U.S. BLS projects a 25% growth in software-developer jobs through 2032.
- baseline t10: The global pool of professional developers surpassed 27 million in 2024.
- linear t07: MarketsandMarkets projects a $2.5 billion global vector-database market by 2028
- linear t07: The global vector-database market has a 38.5% CAGR