"""Rebuild portfolio reports offline with Python 3.9+."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data/raw/UCI_Credit_Card.csv'
OUT = ROOT / 'reports'
FIELDS = ('ID LIMIT_BAL SEX EDUCATION MARRIAGE AGE PAY_0 PAY_2 PAY_3 PAY_4 PAY_5 PAY_6'.split()
          + [f'{prefix}{i}' for prefix in ('BILL_AMT', 'PAY_AMT') for i in range(1, 7)]
          + ['default.payment.next.month'])


from decimal import Decimal

def integer(value):
    number = Decimal(value)
    if not number.is_finite() or number != int(number):
        raise ValueError(value)
    return int(number)


def load(path=DATA):
    db = sqlite3.connect(':memory:')
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        if next(reader, []) != FIELDS:
            raise ValueError('Unexpected source headers or column order')
        cols = ', '.join(k + ' INTEGER NOT NULL' for k in FIELDS[:-1])
        db.execute(f'CREATE TABLE cards ({cols}, outcome INTEGER NOT NULL, PRIMARY KEY(ID),'
                   'CHECK(LIMIT_BAL>0 AND outcome IN (0,1)))')
        db.executemany('INSERT INTO cards VALUES (' + ','.join('?' * 25) + ')',
                       (tuple(integer(v) for v in row) for row in reader))
    if db.execute('SELECT COUNT(*) FROM cards').fetchone()[0] != 30000:
        raise ValueError('Expected the complete UCI sample')
    db.executescript((ROOT / 'sql/portfolio.sql').read_text())
    return db


def summarize(db):
    return db.execute("""
        SELECT segment, prior_delays>0 AS earlier_delay, count(*) AS accounts,
               sum(outcome) AS defaults, sum(line) AS limits,
               sum(baseline) AS original, sum(screened) AS revised
        FROM audit GROUP BY 1,2 ORDER BY 1,2
    """)


def main():
    db = load()
    OUT.mkdir(exist_ok=True)
    query = summarize(db)
    rows = query.fetchall()
    with (OUT / 'segments.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow([c[0] for c in query.description])
        writer.writerows(rows)
    from dashboard import render
    (OUT / 'index.html').write_text(render(rows), encoding='utf-8')


if __name__ == '__main__':
    main()
