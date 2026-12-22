"""Create the tables by running every db/*.sql file in alphabetical order.

Run from the backend folder:
    python -m app.setup_db            create the tables that are missing
    python -m app.setup_db --reset    DELETE all tables and data, then create everything again
"""
import sys
from pathlib import Path
from sqlalchemy import inspect
from .db import engine

SQL_FOLDER = Path(__file__).resolve().parents[2] / 'db'

def setup(reset: bool = False) -> list[str]:
    if reset and engine.url.host not in ('localhost', '127.0.0.1'):
        sys.exit('Reset refused: this is not a local database.')
    with engine.begin() as conn:  # everything succeeds, or nothing is changed
        if reset:
            quote = engine.dialect.identifier_preparer.quote
            for table in inspect(conn).get_table_names():
                conn.exec_driver_sql(f'DROP TABLE IF EXISTS {quote(table)} CASCADE')
        for file in sorted(SQL_FOLDER.glob('*.sql')):
            # The raw psycopg connection accepts several statements in one file.
            conn.connection.driver_connection.execute(file.read_text(encoding='utf-8'))
            print(f'Ran {file.name}')
        return inspect(conn).get_table_names()

if __name__ == '__main__':
    print(f'Database: {engine.url.database} on {engine.url.host}:{engine.url.port}')
    print('Tables:', ', '.join(sorted(setup(reset='--reset' in sys.argv[1:]))))
