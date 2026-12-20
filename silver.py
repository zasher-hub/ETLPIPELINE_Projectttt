import duckdb

con = duckdb.connect()

# ---------------------------------------------------------------- Step 1
con.execute("""
    CREATE TABLE step1 AS
    SELECT
        REPLACE(TRIM("Dam Name"), ' Dam', '')                  AS dam,
        CAST("Date Retrieved" AS DATE)                         AS date_retrieved,
        CAST("Observation Time & Date" AS TIMESTAMP)           AS observed_at,
        CAST("Reservoir Water Level (RWL) (m)" AS DOUBLE)      AS level_m,
        CAST("Normal High Water Level (NHWL) (m)" AS DOUBLE)   AS nhwl_m,
        CAST("Rule Curve Elevation (m)" AS DOUBLE)             AS rule_curve_m
    FROM 'bronze.parquet'
    WHERE "Reservoir Water Level (RWL) (m)" <> 'NA'
""")

# ---------------------------------------------------------------- Step 2
# Keep only ONE reading for each dam on each day:
# the latest reading of the day, from the newest report.
con.execute("""
    CREATE TABLE step2 AS
    SELECT dam, observed_at, level_m, nhwl_m, rule_curve_m
    FROM (
        SELECT *,
               ROW_NUMBER() OVER (
                   PARTITION BY dam, CAST(observed_at AS DATE)
                   ORDER BY observed_at DESC, date_retrieved DESC
               ) AS row_number
        FROM step1
    )
    WHERE row_number = 1
""")

# ---------------------------------------------------------------- Step 3
# A typo is a level that is much higher (or much lower) than BOTH the day before
# and the day after. For example Magat Dam: 186.92 -> 86.98 -> 187.20.
con.execute("""
    CREATE TABLE step3 AS
    SELECT dam, observed_at, level_m, nhwl_m, rule_curve_m
    FROM (
        SELECT *,
               LAG(level_m)  OVER (PARTITION BY dam ORDER BY observed_at) AS before_m,
               LEAD(level_m) OVER (PARTITION BY dam ORDER BY observed_at) AS after_m
        FROM step2
    )
    WHERE before_m IS NULL
       OR after_m IS NULL
       OR NOT (level_m > before_m + 5 AND level_m > after_m + 5)
          AND NOT (level_m < before_m - 5 AND level_m < after_m - 5)
""")

# ---------------------------------------------------------------- Step 4
# A small table with facts about each dam (locations are approximate).
con.execute("""
    CREATE TABLE dam_info AS
    SELECT * FROM (VALUES
        ('Angat',       'Bulacan',      'Drinking water for Metro Manila', 14.90, 121.15),
        ('Ipo',         'Bulacan',      'Drinking water for Metro Manila', 14.87, 121.12),
        ('La Mesa',     'Quezon City',  'Drinking water for Metro Manila', 14.74, 121.07),
        ('Caliraya',    'Laguna',       'Power',                           14.33, 121.55),
        ('Ambuklao',    'Benguet',      'Power',                           16.48, 120.78),
        ('Binga',       'Benguet',      'Power',                           16.50, 120.72),
        ('San Roque',   'Pangasinan',   'Power and irrigation',            16.13, 120.65),
        ('Magat',       'Isabela',      'Irrigation and power',            16.83, 121.43),
        ('Pantabangan', 'Nueva Ecija',  'Irrigation and power',            15.80, 121.10)
    ) AS t(dam, province, main_use, lat, long)
""")

# PAGASA changed the "normal high water level" of some dams over time,
# so we use the most common value for each dam. Caliraya has no value (0), so it becomes empty.
con.execute("""
    COPY (
        SELECT
            s.dam,
            i.province,
            i.main_use,
            i.lat,
            i.long,
            CAST(s.observed_at AS DATE)                    AS date,
            s.level_m,
            u.nhwl_m,
            ROUND(u.nhwl_m - s.level_m, 2)                 AS below_full_m,
            NULLIF(s.rule_curve_m, 0)                      AS rule_curve_m
        FROM step3 AS s
        JOIN dam_info AS i
            ON s.dam = i.dam
        JOIN (
            SELECT dam, NULLIF(MODE(nhwl_m), 0) AS nhwl_m
            FROM step3
            GROUP BY dam
        ) AS u
            ON s.dam = u.dam
    ) TO 'silver.parquet' (FORMAT PARQUET)
""")

print("Silver done.")
print("Rows in bronze:", con.execute("SELECT COUNT(*) FROM 'bronze.parquet'").fetchall()[0][0])
print("Rows in silver:", con.execute("SELECT COUNT(*) FROM 'silver.parquet'").fetchall()[0][0])
print(con.sql("SELECT * FROM 'silver.parquet' ORDER BY date DESC LIMIT 5"))
