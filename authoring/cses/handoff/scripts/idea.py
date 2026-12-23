"""列出題目目前的解題思路。用法（在 authoring/cses 執行）：python handoff/scripts/idea.py <NN> <題號…>"""
import sys,glob
for a in sys.argv[2:]:
    f=glob.glob(f'src/{sys.argv[1]}_*/*_{a}.md')[0]
    t=open(f,encoding='utf-8').read()
    i=t.index('### 解題思路'); j=t.find('\n### ',i+5)
    print('='*10,f); print(t[i:j])
