#!/bin/bash
set -e
python3 build.py
for i in 1 2 3; do
  ~/workspace/tools/resvg-0.51.0/usvg --use-font-file /usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc --skip-system-fonts src-tier$i.svg great-wave-tier$i.svg 2>/dev/null
  ~/workspace/tools/resvg-0.51.0/resvg -w 760 great-wave-tier$i.svg check-tier$i.png
done
python3 - <<'PY'
from PIL import Image
orig=Image.open('original.jpg').convert('RGB')
for i in (1,2,3):
    chk=Image.open(f'check-tier{i}.png').convert('RGB')
    o=orig.resize((760,chk.height))
    sheet=Image.new('RGB',(1520,chk.height),'white')
    sheet.paste(o,(0,0)); sheet.paste(chk,(760,0))
    sheet.save(f'compare-tier{i}.png')
print('ok')
PY
ls -la great-wave-tier*.svg
