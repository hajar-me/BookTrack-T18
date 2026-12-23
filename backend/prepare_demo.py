"""Initialise the local classroom database only when it is absent or empty."""
from pathlib import Path
import pymysql
from pymysql.constants import CLIENT
from config import Config

def prepare():
    if Config.DB_NAME != 'booktrack' or Config.DB_HOST not in ('127.0.0.1','localhost'):
        raise SystemExit('Automatic setup only supports a local booktrack database. See START_HERE.md.')
    sql = (Path(__file__).resolve().parents[1] / 'database' / 'booktrack.sql').read_text(encoding='utf-8')
    with pymysql.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
                         password=Config.DB_PASSWORD, charset='utf8mb4', connect_timeout=5,
                         client_flag=CLIENT.MULTI_STATEMENTS) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='booktrack'")
            if cur.fetchone()[0]:
                print('Existing database detected. Skipping automatic import.')
            else:
                cur.execute(sql)
                while cur.nextset():
                    pass
                print('Created the five BookTrack tables and imported sample data.')
            for table in ('users','books','clubs','club_members','reading_records'):
                cur.execute(f'SELECT COUNT(*) FROM booktrack.{table}')
                print(table,cur.fetchone()[0])

if __name__ == '__main__':
    try:
        prepare()
    except pymysql.MySQLError as exc:
        print('Database error:', exc)
        raise SystemExit('Check XAMPP MySQL, backend/.env and START_HERE.md.')
