# Step 2.7 — freeze and score (2026-12-23)

Configuration: context **{'GK': 'C1', 'DEF': 'C3', 'MID': 'C3', 'FWD': 'C3'}**, weights **W2_prior**.

## Validation — frozen re-implementation vs steps 2.2 / 2.6 (development + calibration)

- rows compared: 340,507
- max |Δ| block score: 2.39e-05
- max |Δ| latent: 8.22e-07
- max |Δ| 0-100 score: 7.46e-05

## Freeze

- classical_sha256: `68bd05f42e02ee12ccb562137fbb11ce5294191e27f7e5f51f420b3c9705525d`
- parameters: `deb4483f8721ec41be49820a20d93a639da302d10914301727104909408b327d`
- code: `59d81647cb7a235e8bfb1e1e3802b85bc57091a4627d24e58382cbfebaab8c6a`

## Scored

- rows: 427,558 (expected 427,558); players 111,935
- by partition: {'development': 254923, 'evaluation': 87051, 'calibration': 85584}
- missing scores: 52
- PLI_CLASSICAL.parquet sha256: `bf2f1363922bb34b85fb1d332c3874f3fe257f4a2a9e3012a42fb83aaecd9123`

Descriptive summaries below use development + calibration rows only; evaluation rows are scored but not inspected here (they belong to Phase 4).

### Median score by position and tier (development + calibration)

| position_group | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| DEF | 64.900 | 57.600 | 54.700 | 50.900 | 48.500 | 46.100 | 43.600 | 40.600 |
| FWD | 62.100 | 54.400 | 51.700 | 49.700 | 47.800 | 45.400 | 42.700 | 40.700 |
| GK | 53.500 | 47.200 | 50.500 | 46.200 | 39.600 | 40.100 | 37.900 | 35.800 |
| MID | 64.300 | 56.100 | 54.000 | 50.500 | 48.000 | 45.700 | 43.000 | 41.000 |

### Score quantiles by position (development + calibration)

| position_group | 0.01 | 0.1 | 0.25 | 0.5 | 0.75 | 0.9 | 0.99 |
|---|---|---|---|---|---|---|---|
| DEF | 22.800 | 33.100 | 39.300 | 47.700 | 58.100 | 68.600 | 81.100 |
| FWD | 23.500 | 33.500 | 39.300 | 46.500 | 54.300 | 62.300 | 76.600 |
| GK | 25.400 | 30.400 | 33.100 | 40.700 | 52.500 | 69.000 | 84.900 |
| MID | 22.900 | 33.800 | 40.100 | 47.600 | 55.800 | 64.000 | 77.500 |