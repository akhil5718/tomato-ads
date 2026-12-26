import sqlite3,csv,sys,pathlib
p=pathlib.Path(sys.argv[1])
assert not pathlib.Path('boost.db').exists(), 'Use an empty build directory'
db=sqlite3.connect('boost.db')
db.executescript('pragma journal_mode=off;pragma synchronous=off;pragma temp_store=memory;')
for file in p.glob('*.csv'):
 with file.open() as f:
  rows=csv.reader(f)
  cols=next(rows)
  t=file.stem
  db.execute(f"create table raw_{t}("+','.join(c+(' numeric' if c.endswith('_inr') or c in 'sessions impressions viewable_impressions rating rain_mm avg_item_price'.split() else ' text') for c in cols)+')')
  db.executemany(f"insert into raw_{t} values("+','.join('?'*len(cols))+')',rows)
  db.commit()
  print(t,flush=True)

db.executescript(pathlib.Path('models.sql').read_text())
db.executescript(pathlib.Path('cube.sql').read_text())
