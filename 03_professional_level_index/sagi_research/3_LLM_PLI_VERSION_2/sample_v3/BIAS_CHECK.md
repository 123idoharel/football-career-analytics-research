# Do the weights remove the selection bias?

Test on development players, with existing classical scores only: 12 random draws with the version 3 mix of position, tier and value range. No evaluation score was read.

| measure | true value | unweighted | weighted (spread between draws) |
|---|---|---|---|
| Correlation of classical score with market value | 0.529 | 0.633 | 0.531 (±0.008) |
| Average classical score, all players | 48.1 | 51.5 | 48.1 (±0.2) |
| Average classical score, players with a value | 49.5 | 51.9 | 49.4 (±0.2) |