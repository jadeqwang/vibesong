from pathlib import Path
import xmg_guitar
# Standard asset textures were already produced in the parent recipe. Read the cached pixels.
folder=Path('../astra_guitar/tex')
xmg_guitar.textures=lambda:{k:str(folder/f'xmg_{v}.png') for k,v in {'GuitarBody':'body_ash','GuitarNeck':'neck_maple','GuitarBoard':'board_rosewood','GuitarStrap':'strap_webbing'}.items()}
p=Path('../astra_guitar/xmg_append.py');exec(compile(p.read_text(),str(p),'exec'))
