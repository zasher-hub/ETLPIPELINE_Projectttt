import duckdb

# ---------------------------------------------------------------- Table 1
# "fullness" compares a dam's level with its own lowest and highest level in the data:
#   0% = the lowest level it had, 100% = the highest level it had.
# Angat's minimum operating level (180 m) is the level where the dam can no longer supply normally.
duckdb.sql("""
    COPY (
        SELECT
            *,
            ROUND(
                (level_m - MIN(level_m) OVER (PARTITION BY dam))
                / (MAX(level_m) OVER (PARTITION BY dam) - MIN(level_m) OVER (PARTITION BY dam))
                * 100, 1
            ) AS fullness_pct,
            CASE WHEN dam = 'Angat' THEN 180 END AS min_operating_m
        FROM 'silver.parquet'
        ORDER BY dam, date
    ) TO 'gold_daily.parquet' (FORMAT PARQUET)
""")

# ---------------------------------------------------------------- Table 2
duckdb.sql("""
    COPY (
        SELECT
            dam,
            STRFTIME(date, '%Y-%m')   AS year_month,
            ROUND(AVG(level_m), 2)    AS avg_level_m,
            MIN(level_m)              AS lowest_level_m,
            ROUND(AVG(fullness_pct), 1) AS avg_fullness_pct,
            COUNT(*)                  AS days_with_data
        FROM 'gold_daily.parquet'
        GROUP BY dam, STRFTIME(date, '%Y-%m')
        ORDER BY dam, year_month
    ) TO 'gold_monthly.parquet' (FORMAT PARQUET)
""")

# ---------------------------------------------------------------- Table 3
duckdb.sql("""
    COPY (
        SELECT
            n.dam, n.province, n.main_use, n.lat, n.long,
            n.date, n.level_m, n.nhwl_m, n.below_full_m, n.fullness_pct,
            ROUND(n.level_m - w.level_m, 2) AS change_7_days_m,
            CASE
                WHEN n.fullness_pct < 25 THEN 'Very low'
                WHEN n.fullness_pct < 50 THEN 'Low'
                WHEN n.fullness_pct < 75 THEN 'Okay'
                ELSE 'High'
            END AS status
        FROM (
            -- the newest reading of each dam
            SELECT * FROM 'gold_daily.parquet'
            QUALIFY ROW_NUMBER() OVER (PARTITION BY dam ORDER BY date DESC) = 1
        ) AS n
        LEFT JOIN 'gold_daily.parquet' AS w
            ON w.dam = n.dam AND w.date = n.date - 7
        ORDER BY n.fullness_pct
    ) TO 'gold_latest.parquet' (FORMAT PARQUET)
""")

print("Gold done. Newest reading of each dam:")
print(duckdb.sql("SELECT dam, date, level_m, below_full_m, fullness_pct, status FROM 'gold_latest.parquet'"))
