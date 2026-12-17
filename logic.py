import sqlite3

DATABASE = "example.db"


class DB_Manager:
    def __init__(self, database):
        self.database = database

    def create_tables(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS data (
                fighter_id TEXT,
                fighter_name TEXT,
                fighter_dob TEXT,
                fighter_height_cm TEXT,
                fighter_weight_lbs TEXT,
                fighter_reach_cm TEXT,
                fighter_stance TEXT,
                fighter_wins TEXT,
                fighter_losses TEXT,
                fighter_draws TEXT,
                fighter_slpm TEXT,
                fighter_str_acc TEXT,
                fighter_sapm TEXT,
                fighter_str_def TEXT,
                fighter_td_avg TEXT,
                fighter_td_acc TEXT,
                fighter_td_def TEXT,
                fighter_sub_avg TEXT,
                fighter_url TEXT
            )''')
            conn.commit()

    def __executemany(self, sql, data):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.executemany(sql, data)
            conn.commit()

    def __select_data(self, sql, data=tuple()):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute(sql, data)
            return cur.fetchall()

    def search_fighters(self, name_query, limit=5):
        cleaned = name_query.strip()
        sql = '''
            SELECT
                fighter_id,
                fighter_name,
                fighter_dob,
                fighter_height_cm,
                fighter_weight_lbs,
                fighter_reach_cm,
                fighter_stance,
                fighter_wins,
                fighter_losses,
                fighter_draws,
                fighter_slpm,
                "fighter_str_acc_%",
                fighter_sapm,
                "fighter_str_def_%",
                fighter_td_avg,
                "fighter_td_acc_%",
                "fighter_td_def_%",
                fighter_sub_avg,
                fighter_url
            FROM data
            WHERE LOWER(fighter_name) LIKE LOWER(?)
            ORDER BY
                CASE WHEN LOWER(fighter_name) = LOWER(?) THEN 0 ELSE 1 END,
                fighter_name ASC
            LIMIT ?
        '''
        pattern = f"%{cleaned}%"
        return self.__select_data(sql, (pattern, cleaned, limit))


if __name__ == '__main__':
    manager = DB_Manager(DATABASE)
    print(manager.search_fighters("Abe"))