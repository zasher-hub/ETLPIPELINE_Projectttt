# Tubig Watch: Philippine Dam Water Levels (ETL Pipeline and Dashboard)

A small ETL pipeline and Streamlit dashboard about water supply in the Philippines.
It uses PAGASA's daily water level reports for 9 dams in Luzon, including Angat Dam,
which supplies about 98% of Metro Manila's water.

## The data

`pagasa_dam_levels_2024_2026.csv`: 852 daily PAGASA reports (17 April 2024 to 20 December 2026) joined into one file, 15,320 rows.

- Dams: Angat, Ipo, La Mesa, Caliraya, Ambuklao, Binga, San Roque, Magat, Pantabangan
- Columns: date retrieved, dam name, observation time, water level (m), normal high water level, rule curve, gate opening, inflow and outflow

**Source:** PAGASA, collected by the panukatan/paglaom project (https://github.com/panukatan/paglaom), data license CC0.

Problems in the raw data that the pipeline fixes:
- Every daily report repeats yesterday's reading, so there are duplicates.
- A few readings are typos (for example Magat Dam at 86.98 m between 186.92 m and 187.20 m).
- PAGASA changed the "normal high water level" of some dams over time, so the pipeline uses the most common value.

## The files

| File | What it does |
|---|---|
| `bronze.py` | Reads the CSV and saves it as it is |
| `silver.py` | Cleans the data in 4 steps (types, duplicates, typos, dam facts) |
| `gold.py` | Makes 3 final tables: daily, monthly and latest reading |
| `app.py` | The Streamlit dashboard |

## How to run

```
pip install -r requirements.txt
python bronze.py
python silver.py
python gold.py
streamlit run app.py
```

Run them in this order, from inside this folder.

## Good to know

- "Fullness" compares a dam with its own lowest and highest level since April 2024. It is not the official storage.
- 180 m is Angat Dam's minimum operating level, as stated by PAGASA in news reports.
- Dam locations are approximate.
