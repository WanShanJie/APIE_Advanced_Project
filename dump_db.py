"""
Quick database dumper — exports all tables as SQL INSERT statements.
Run: python dump_db.py
Output: cybercast_backup.sql
"""
import psycopg2
import psycopg2.extras

conn = psycopg2.connect(
    host="db.mrdpfqmvktqzerewmwlj.supabase.co",
    port=5432,
    dbname="postgres",
    user="postgres",
    password="Www2@3thuhsm",
    sslmode="require",
)
cur  = conn.cursor()

# Get all user-created tables (exclude pg_* internal tables)
cur.execute("""
    SELECT tablename FROM pg_tables
    WHERE schemaname = 'public'
    ORDER BY tablename;
""")
tables = [row[0] for row in cur.fetchall()]

print(f"Found {len(tables)} tables: {tables}\n")

lines = []
lines.append("-- CyberCast Database Backup")
lines.append("-- Paste this into Supabase SQL Editor and click Run\n")

for table in tables:
    print(f"Exporting {table}...")

    # Get column names
    cur.execute(f"SELECT * FROM {table} LIMIT 0")
    cols = [desc[0] for desc in cur.description]

    # Get all rows
    cur.execute(f"SELECT * FROM {table}")
    rows = cur.fetchall()

    if not rows:
        lines.append(f"-- Table: {table} (empty)\n")
        continue

    lines.append(f"-- Table: {table} ({len(rows)} rows)")
    lines.append(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE;")

    col_list = ", ".join(f'"{c}"' for c in cols)
    for row in rows:
        values = []
        for val in row:
            if val is None:
                values.append("NULL")
            elif isinstance(val, bool):
                values.append("TRUE" if val else "FALSE")
            elif isinstance(val, (int, float)):
                values.append(str(val))
            elif isinstance(val, dict):
                import json
                escaped = json.dumps(val).replace("'", "''")
                values.append(f"'{escaped}'")
            else:
                escaped = str(val).replace("'", "''")
                values.append(f"'{escaped}'")
        val_list = ", ".join(values)
        lines.append(f"INSERT INTO {table} ({col_list}) VALUES ({val_list});")
    lines.append("")

cur.close()
conn.close()

output = "\n".join(lines)
with open("cybercast_backup.sql", "w", encoding="utf-8") as f:
    f.write(output)

print(f"\nDone! cybercast_backup.sql created ({len(output):,} bytes)")
print("Send this file to the other person to paste into their Supabase SQL Editor.")
