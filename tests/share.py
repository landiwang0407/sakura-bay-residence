"""Run only after a successful public desktop walkthrough."""
import sys
from pathlib import Path
import json
import subprocess
import qrcode
import zxingcpp
from PIL import Image

src=Path(sys.argv[1])
report=json.loads((src/'desktop.json').read_text())
url=report['base']
assert report['pass'] and report['status']==200 and url.startswith('https://') and url.endswith('/sakura-bay-residence/')
out=Path('docs/share')
out.mkdir(exist_ok=True)
qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,box_size=40,border=5)
qr.add_data(url)
qr.make(fit=True)
plain=out/'Sakura-Bay-QR.png'
qr.make_image(fill_color='black',back_color='white').save(plain)
subprocess.run(['node','tests/share.mjs',str(src)],check=True)
checks=[]
for path in (plain,out/'Sakura-Bay-Card.png'):
    image=Image.open(path)
    decoded=zxingcpp.read_barcode(image)
    assert decoded and decoded.text==url,path
    checks.append(dict(image=path.name,dimensions=image.size,decoded=decoded.text))
print(checks)
(out/'verified.json').write_text(json.dumps(checks,indent=2)+'\n')
