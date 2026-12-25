# Lab 3 | NYC yellow taxi data
INF4058

Download [January 2021 CSV.GZ](https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2021-01.csv.gz) into this folder. Keep the original filename and do not decompress it.

Use Python 3.12 or 3.13. Install dependencies with `python -m pip install -r requirements.txt`.
Run `python test_clean.py` for the small regression test. Open Lab3.ipynb in Jupyter and run both cells, or run `python taxi.py` directly. The script reads the sample separately and then makes one streaming pass over the file. Nothing is written to PostgreSQL.

The target is positive-fare, positive-distance trips starting in January, not a revenue ledger. Raw matches can overlap. Each row is charged only to its first drop rule. Zero passengers and missing optional fields are flagged. For independent use, call `clean(df)`. For a stream, create one set and pass it as `seen` on every call. The main loop shares its precomputed checks with clean so each row is registered once. The set holds SHA-256 signatures of all parsed columns, excluding the index, so memory for signatures grows with unique trips. A digest collision is theoretically possible.

The notebook calls the functions in taxi.py. Both files must stay together. No data, credentials or virtual environment belong in the repository.
