import duckdb

duckdb.sql("""
    COPY (
        SELECT *
        FROM read_csv('pagasa_dam_levels_2024_2026.csv', header = true, all_varchar = true)
    ) TO 'bronze.parquet' (FORMAT PARQUET)
""")

print("Bronze done. Rows saved:")
print(duckdb.sql("SELECT COUNT(*) FROM 'bronze.parquet'"))
