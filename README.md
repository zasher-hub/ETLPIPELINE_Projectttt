# Tubig Watch: Philippine Dam Water Levels

This is our final project for ADBMS. We took daily water level reports from PAGASA, cleaned the data step by step, and made a dashboard so anyone can explore and monitor water levels in major dams across Luzon, including Angat Dam, which supplies about 98% of Metro Manila's water.

## About the Data

We used PAGASA's daily dam water level reports, collected by the panukatan/paglaom project. The dataset contains 15,320 rows from 852 daily reports, covering April 17, 2024, to December 20, 2026.

The dataset includes 9 dams:
- Angat
- Ipo
- La Mesa
- Caliraya
- Ambuklao
- Binga
- San Roque
- Magat
- Pantabangan

The records include water levels, observation times, normal high water levels, rule curves, gate openings, inflow, and outflow.

**Dataset Source:** https://github.com/panukatan/paglaom  
**Data License:** CC0

## How the Pipeline Works

We followed the bronze, silver, and gold steps:

- **Bronze (`bronze.py`):** Reads the raw CSV and saves the data as it is without making changes.
- **Silver (`silver.py`):** Cleans the data by fixing data types, removing duplicate readings, correcting unusual water levels, and standardizing dam information.
- **Gold (`gold.py`):** Creates three summary tables containing daily water levels, monthly records, and the latest readings.
- **Dashboard (`app.py`):** A Streamlit dashboard that displays the processed data so users can explore and compare water levels across the 9 dams.

## How to Run It

1. Put all the project files in one folder, together with the dataset.

2. Install the required libraries:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the files in this order:

   ```bash
   python bronze.py
   python silver.py
   python gold.py
   streamlit run app.py
   ```

## Good to Know

- Some daily reports contain repeated readings from the previous day, so duplicates are removed during cleaning.
- Unusual readings caused by possible typing errors are corrected.
- Some dams have different normal high water level values over time, so the pipeline uses the most common value.
- The dashboard's fullness percentage compares each dam's water level with its lowest and highest recorded levels since April 2024. It does not represent official storage capacity.
- Angat Dam's minimum operating water level is 180 meters.
- Dam locations shown on the dashboard are approximate.

**GitHub Repository:** [Tubig Watch: Philippine Dam Water Levels](https://github.com/zasher-hub/ETLPIPELINE_Projectttt)

Group Members
Rodney Gulle Luzon Trillo
,James Prollo
