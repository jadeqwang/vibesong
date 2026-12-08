import sys; sys.path.insert(0,'.'); from lib3d import *
tag=sys.argv[1]; d=np.load(f'out/{tag}.npz'); V=np.load(f'out/{tag}_Vjade.npy'); F=d['F']; fc=d['C'][F].mean(1)
rows=[]
for v in VIEWS:
    a=cv2.imread(f'{V5}/{v}.png'); b=raster_col([(V,F,fc)],v,shade=False)
    rows.append(np.hstack([cv2.resize(a,(410,512)),cv2.resize(b,(410,512))]))
cv2.imwrite(f'out/{tag}_views.jpg',np.vstack([np.hstack(rows[i:i+2]) if i+1<len(rows) else np.hstack([rows[i],np.zeros_like(rows[i])]) for i in range(0,len(rows),2)]))
