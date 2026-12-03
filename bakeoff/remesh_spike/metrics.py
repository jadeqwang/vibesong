# blender -b -P metrics.py -- ref.obj a.obj b.obj ...  -> metrics.md
import bpy, sys, bmesh, os, random
from mathutils.bvhtree import BVHTree
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; ref=argv[0]; files=argv[1:]
def load(p):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.wm.obj_import(filepath=p,forward_axis='Y',up_axis='Z'); return bpy.context.selected_objects[0]
def bvh(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces[:]); 
    t=BVHTree.FromBMesh(bm); return t
def samples(o,n=4000):
    me=o.data; random.seed(1); pts=[v.co.copy() for v in me.vertices]
    for p in me.polygons: pts.append(p.center.copy())
    random.shuffle(pts); return pts[:n]
r=load(ref); rt=bvh(r); rp=samples(r)
rb=[v.co for v in r.data.vertices]; mn=Vector((min(v.x for v in rb),min(v.y for v in rb),min(v.z for v in rb))); mx=Vector((max(v.x for v in rb),max(v.y for v in rb),max(v.z for v in rb)))
dim=mx-mn; c=(mn+mx)/2
def inreg(p,xr,zr): # fractions of ref bbox
    fx=(p.x-c.x)/dim.x; fz=(p.z-mn.z)/dim.z; return xr[0]<=abs(fx)<=xr[1] and zr[0]<=fz<=zr[1]
EYE=((0.12,0.46),(0.50,0.72)); MOUTH=((0.0,0.28),(0.05,0.30))
rows=[]
for f in files:
    o=load(f); me=o.data; t=bvh(o)
    bm=bmesh.new(); bm.from_mesh(me)
    nq=sum(1 for p in bm.faces if len(p.verts)==4); nt=sum(1 for p in bm.faces if len(p.verts)==3); no=len(bm.faces)-nq-nt
    interior=[v for v in bm.verts if not v.is_boundary and v.link_faces]
    poles=[v for v in interior if len(v.link_edges)!=4]
    def cnt(reg): return sum(1 for v in poles if inreg(v.co,*reg))
    # distances
    d1=[]; 
    for p in samples(o):
        loc,n,i,d=rt.find_nearest(p); d1.append(d if loc else 0)
    d2=[]
    for p in rp:
        loc,n,i,d=t.find_nearest(p); d2.append(d if loc else 0)
    mean=(sum(d1)/len(d1)+sum(d2)/len(d2))/2; hd=max(max(d1),max(d2)); p99=sorted(d1+d2)[int(0.99*(len(d1)+len(d2)))]
    area=sum(p.calc_area() for p in bm.faces)
    rows.append((os.path.basename(f),len(bm.faces),100*nq/len(bm.faces),nt,no,len(poles),cnt(EYE),cnt(MOUTH),mean*1000,p99*1000,hd*1000))
with open(os.path.dirname(os.path.abspath(ref))+"/metrics.md","w") as fh:
    fh.write("| file | faces | quad% | tris | ngons | poles(valence!=4, interior) | poles eye zones | poles mouth zone | mean dist mm | p99 mm | Hausdorff mm |\n|--|--|--|--|--|--|--|--|--|--|--|\n")
    for r_ in rows: fh.write("| %s | %d | %.1f | %d | %d | %d | %d | %d | %.2f | %.2f | %.2f |\n"%r_)
print(open(os.path.dirname(os.path.abspath(ref))+"/metrics.md").read())
