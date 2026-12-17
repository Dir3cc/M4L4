import csv
import sqlite3

def create_table(cursor, table_name, columns):
    columns_str = ', '.join(f'"{col}"' for col in columns)
    cursor.execute(f'CREATE TABLE IF NOT EXISTS "{table_name}" ({columns_str})')

def insert_data(cursor, table_name, columns, data):
    cols_str = ', '.join(f'"{col}"' for col in columns)
    placeholders = ', '.join(['?' for _ in range(len(columns))])
    cursor.executemany(f'INSERT INTO "{table_name}" ({cols_str}) VALUES ({placeholders})', data)

def csv_to_sqlite(csv_file, db_file, table_name, columns):
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    create_table(cursor, table_name, columns)

    with open(csv_file, 'r', newline='', encoding='utf-8') as csvfile:
        csvreader = csv.reader(csvfile)
        next(csvreader)  # Başlık satırını atla
        data = [row for row in csvreader]

    insert_data(cursor, table_name, columns, data)

    conn.commit()
    conn.close()

# Kodu kullanma
csv_file = 'ufc_fighters.csv'
db_file = 'example.db'
table_name = 'data'
columns = [
    "fighter_id","fighter_name","fighter_dob","fighter_height_cm",
    "fighter_weight_lbs","fighter_reach_cm","fighter_stance","fighter_wins",
    "fighter_losses","fighter_draws","fighter_slpm","fighter_str_acc_%",
    "fighter_sapm","fighter_str_def_%","fighter_td_avg","fighter_td_acc_%",
    "fighter_td_def_%","fighter_sub_avg","fighter_url"
]

csv_to_sqlite(csv_file, db_file, table_name, columns)