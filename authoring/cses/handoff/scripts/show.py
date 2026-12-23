"""列出題目的範例、解題思路與程式（省略敘述）。用法：python show.py <NN> <起> <迄> [--v1|--v2]"""
import glob, os, sys, re
W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, W+'/tools')
from mdparse import parse_problem, read_text
nn,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
base={'--v1':'_backup_v1','--v2':'_backup_v2'}.get(sys.argv[4] if len(sys.argv)>4 else '', 'src')
for f in sorted(glob.glob(f'{W}/{base}/{nn}_*/[0-9][0-9]_*.md')):
    k=int(os.path.basename(f)[:2])
    if not a<=k<=b: continue
    m=parse_problem(read_text(f))
    print('='*20, os.path.basename(f), m['name'], '/', '、'.join(m['tags']))
    print('敘述：', ' '.join(m['statement'])); print('範圍：', '；'.join(m['ranges']))
    for si,so in m['samples']: print('IN :', si.replace('\n',' ⏎ ')); print('OUT:', so.replace('\n',' ⏎ '))
    print('-- 解題思路'); print('\n'.join(m['ideas_raw']).strip())
    print('-- 程式'); print('\n'.join(l for l in m['code'].split('\n') if l not in ('#include <bits/stdc++.h>','using namespace std;')))
