import sys
from PIL import Image
src,name=sys.argv[1],sys.argv[2]
import shutil; shutil.copy2(src,f"assets/gen/menu/{name}.jpeg")
im=Image.open(src).convert("RGB"); im=im.resize((1360,round(1360*im.size[1]/im.size[0])),Image.LANCZOS)
im.save(f"club/img/{name}.webp","WEBP",quality=80,method=6); print(name,im.size)
