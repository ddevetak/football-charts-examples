# Does past xG help someone using Football Charts results?

We chose this comparison after checking coverage and before running the forecasts. This is a retrospective comparison with the stored scores and statistics. Historical revisions and the original publication times of xG are unknown.

- Use the top divisions in England, France, Germany, Italy and Spain. Compare 2023/24, 2024/25 and 2025/26 separately and together. Reserve 2025/26 for the newest season check. Keep regular league matches. Reset team history between seasons. Score a match only after both teams have eight prior matches in that league season.
- The starting forecast uses goals for and against from each side’s last eight games regardless of venue. The second uses half actual goals and half expected goals (xG) for each of those same past games. A missing pair of xG values falls back to actual goals in that game. The evaluated game contributes no information to its own forecast. Update every team after all forecasts for that date are made.
- Smooth each for and against average with four matches at 1.35 goals per side. Average one team’s attack with its opponent’s goals conceded. Apply fixed home and away factors of 1.10 and 0.90 respectively. Use independent Poisson distributions for the home and away scores. Both alternatives have the same assumptions.
- The main measure is average natural log loss on the home, draw or away outcome, lower is better. Compare probabilities on identical fixtures. Report most likely outcome accuracy as a check, even if it gets worse. Include every league. Resample the 15 complete league seasons in pairs as a rough sensitivity check. These seasons share teams, so the range is descriptive.
- Two challenges to the main result are stronger smoothing (eight prior matches of weight instead of four) and longer history (16 matches). In the latter, compare both inputs on the same smaller set of later matches. No setting selected by performance. No odds, match-day data, staking assumptions or claims about future profitability.

## Results by league

| League | Games scored | Goals only, log loss | With past xG, log loss |
|---|---:|---:|---:|
| Premier League | 900 | 1.02748 | 1.02398 |
| La Liga | 899 | 1.02242 | 1.02087 |
| Bundesliga | 702 | 1.03567 | 1.03374 |
| Serie A | 900 | 1.02844 | 1.03155 |
| Ligue 1 | 701 | 1.02339 | 1.02243 |

## How sensitive is the result?

The table shows the relative reduction in average log loss from including past xG. A negative value means that forecast did worse.

| Test | Matches | Reduction | 2025/26 alone |
|---|---:|---:|---:|
| Last eight games with four games of prior weight | 4,102 | +0.090% | −0.030% |
| Last eight with eight games of prior weight | 4,102 | −0.044% | −0.127% |
| Last 16 with four games of prior weight | 2,936 | +0.024% | +0.013% |

The middle 95% of 20,000 paired resamples ran from a 0.095% worsening to a 0.293% improvement in log loss. Each draw sampled 15 league seasons with replacement and included all matches in each selected group. The two forecasts always stayed together. We used Python’s random generator with seed 20261215. This range includes zero.

The free file includes all 5,256 results. The first 1,154 fixtures lack enough earlier games for one or both teams. Those fixtures can still contribute to later forecasts. Match counts differ slightly across leagues because postponed games change when a team reaches eight appearances.

For a full reconstruction with your own xG files, run the script with one Results CSV per league season, including only regular-season games. It will also accept one combined CSV with league and season columns. The two alternatives use the same dates and the same match order. The result counts are independent of the order of games on a single date.
