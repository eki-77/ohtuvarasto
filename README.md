# ohtuvarasto 2026

[![workflow badge](https://github.com/eki-77/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/eki-77/ohtuvarasto/actions)

[![codecov](https://codecov.io/github/eki-77/ohtuvarasto/branch/main/graph/badge.svg?token=QH84WGV40U)](https://codecov.io/github/eki-77/ohtuvarasto)

## Web interface

Run the warehouse interface with `uv run python src/app.py` and open
http://127.0.0.1:5000. Create warehouses with a name and size, then use each
warehouse's form to add or withdraw stock. Warehouse data is kept in memory
while the application is running.