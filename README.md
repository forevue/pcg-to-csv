# PCG to CSV/JSON

Extract the French Plan Comptable Général (PCG) from the official ANC PDF into JSON or CSV.

## Usage

```bash
# Output JSON
uv run extract_pcg.py > pcg.json

# Output CSV
uv run extract_pcg.py --csv > pcg.csv
```

## Output

| Class | Description |
|-------|-------------|
| 1 | Capitaux |
| 2 | Immobilisations |
| 3 | Stocks |
| 4 | Tiers |
| 5 | Financiers |
| 6 | Charges |
| 7 | Produits |

Each account includes: `number`, `name`, `class`, `level` (number of digits).

## Source

[Plan de comptes PCG 2025](https://www.anc.gouv.fr/files/anc/files/1_Normes_fran%C3%A7aises/Plans%20comptables/Plan-de-comptes-PCG-2025.pdf) - Autorité des Normes Comptables
