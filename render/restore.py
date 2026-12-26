from pathlib import Path
import gzip,shutil,sqlite3
p=Path(__file__).resolve().parent
tmp=p/'analytics.partial'
with gzip.open(p/'analytics.gz','rb') as src,tmp.open('wb') as out:
 shutil.copyfileobj(src,out)
db=sqlite3.connect(tmp)
assert db.execute('pragma quick_check').fetchone()==('ok',)
assert db.execute('select sum(gmv),sum(attempts),sum(clicks) from summary').fetchone()==(440228493,811935,804876)
db.close()
tmp.replace(p/'analytics.sqlite')
