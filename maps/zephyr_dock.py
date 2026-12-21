# ---------------------------------------------------------------- palettes
_where=where
def where(f,lo,hi):                 # the library pads these bounds by a block; keep them exact
    lo=tuple(math.ceil(v-1e-6) for v in lo); hi=tuple(math.floor(v+1e-6) for v in hi)
    return _where(lambda X,Y,Z:f(X,Y,Z)&(X>=lo[0])&(X<=hi[0])&(Y>=lo[1])&(Y<=hi[1])&(Z>=lo[2])&(Z<=hi[2]),lo,hi)
HZ={"north":(0,-1),"south":(0,1),"west":(-1,0),"east":(1,0)}
OPP={"north":"south","south":"north","east":"west","west":"east"}
def gm(names,lo,hi,seed=0,j=1.1,blob=1.6,sc=5):
    "height gradient, broken up by blobs of noise and a dithered edge"
    return gradient(names,axis=lambda X,Y,Z:Y+blob*noise(X,Y,Z,sc,seed),lo=lo,hi=hi,jitter=j,seed=seed)
STONE=["cobbled_deepslate","tuff","mossy_cobblestone","cobblestone","cobblestone","stone_bricks","andesite","stone_bricks","stone_bricks","cracked_stone_bricks","stone","andesite"]
STONE_LIGHT=["tuff","cobblestone","stone_bricks","stone","andesite","stone_bricks","andesite","polished_andesite","diorite","polished_diorite","calcite","calcite"]
STONE_DARK=["blackstone","cobbled_deepslate","deepslate_bricks","cobbled_deepslate","deepslate_bricks","tuff","tuff_bricks","polished_tuff","stone_bricks"]
WALLS={ # foot -> eaves
 "white":["mushroom_stem","mushroom_stem","bone_block","calcite","calcite","smooth_quartz","calcite"],
 "cream":["packed_mud","mushroom_stem","bone_block","smooth_sandstone","bone_block","smooth_sandstone","bone_block"],
 "rose":["terracotta","white_terracotta","white_terracotta","white_terracotta","mushroom_stem","white_terracotta"],
 "ochre":["mud_bricks","packed_mud","jungle_planks","packed_mud","jungle_planks","packed_mud","mud_bricks"],
 "brick":["granite","bricks","bricks","granite","bricks","polished_granite","bricks"],
 "wood":["dark_oak_planks","spruce_planks","spruce_planks","stripped_spruce_wood","spruce_planks","spruce_planks"]}
FOOT={"stone":["cobbled_deepslate","mossy_cobblestone","cobblestone","cobblestone","stone_bricks","andesite","stone_bricks","cracked_stone_bricks"],
 "brick":["mossy_cobblestone","cobblestone","granite","bricks","bricks","granite","bricks","bricks"]}
RAMPS={ # stems of stairs/slab families, eaves -> ridge; "full" blocks beside them
 "red":[("mangrove","mangrove_planks"),("brick","bricks"),("brick","bricks"),("granite","granite"),("brick","bricks"),("polished_granite","polished_granite"),("granite","granite")],
 "wood":[("dark_oak","dark_oak_planks"),("dark_oak","dark_oak_planks"),("spruce","spruce_planks"),("dark_oak","dark_oak_planks"),("spruce","spruce_planks"),("spruce","spruce_planks")],
 "slate":[("polished_blackstone_brick","polished_blackstone_bricks"),("deepslate_tile","deepslate_tiles"),("deepslate_tile","deepslate_tiles"),("deepslate_brick","deepslate_bricks"),("polished_deepslate","polished_deepslate"),("cobbled_deepslate","cobbled_deepslate"),("polished_deepslate","polished_deepslate")],
 "teal":[("dark_prismarine","dark_prismarine"),("dark_prismarine","dark_prismarine"),("warped","warped_planks"),("dark_prismarine","dark_prismarine"),("warped","warped_planks"),("waxed_oxidized_cut_copper","waxed_oxidized_cut_copper"),("prismarine_brick","prismarine_bricks")]}
FULL=lambda ramp:[f for _,f in RAMPS[ramp]]
TRIM={"red":"dark_oak","wood":"spruce","slate":"spruce","teal":"polished_deepslate"}
def n1(x,y,z,sc,seed): return float(noise(float(x),float(y),float(z),sc,seed))
def rampat(ramp,t,x,y,z,seed):
    r=RAMPS[ramp]; v=t*len(r)+1.3*n1(x,y,z,4,seed)+(float(rand(x,y,z,seed))-.5)*.9
    return r[max(0,min(len(r)-1,int(v)))]
def bays(posts):
    ps=sorted(posts); return [(a+1,c-1) for a,c in zip(ps,ps[1:]) if c-a>1]
def postset(h):
    base={1:[1],2:[2],3:[3],4:[0,4],5:[1,5],6:[2,6],7:[3,7],8:[0,4,8],9:[1,5,9],10:[2,6,10],11:[3,7,11],12:[0,4,8,12]}[h]
    return sorted({s*q for q in base for s in (-1,1)})

# ---------------------------------------------------------------- roofs
def roof(p,x1,z1,x2,z2,y,ramp,along="x",over=1,trim=None,gable=None,steep=False,seed=0,over_a=1,hip=False):
    """Graded gable roof. gable(a_side,across,y)->block fills the ends. Returns ridge y."""
    trim=trim or TRIM[ramp]
    a1,a2,b1,b2=(x1,x2,z1,z2) if along=="x" else (z1,z2,x1,x2)
    put=(lambda a,yy,c,s:p.set(a,yy,c,s)) if along=="x" else (lambda a,yy,c,s:p.set(c,yy,a,s))
    low,high=("south","north") if along=="x" else ("east","west")
    n=(b2-b1)//2+1; H=max(1,(n*2 if steep else n)+over)
    lo,hi,yy=b1-over,b2+over,y-over; i=0; y0=yy
    while lo<=hi:
        st=steep and lo>=b1+0
        for a in range(a1-over_a,a2+over_a+1):
            edge=a in (a1-over_a,a2+over_a)
            for c,f in ((lo,low),(hi,high)):
                X,Z=(a,c) if along=="x" else (c,a)
                stem,full=rampat(ramp,(yy-y0)/H,X,yy,Z,seed)
                if edge: stem,full=trim,(trim+"_planks" if trim in("dark_oak","spruce") else trim)
                if lo==hi:
                    if st: put(a,yy,c,full); put(a,yy+1,c,trim+"_slab")
                    else: put(a,yy,c,trim+"_slab")
                    break
                if st: put(a,yy,c,full); put(a,yy+1,c,f"{stem}_stairs|facing={f}")
                else: put(a,yy,c,f"{stem}_stairs|facing={f}")
                if edge and hi-lo>2:
                    q=1 if c==lo else -1
                    put(a,yy+(1 if st else 0),c+q,f"{trim}_stairs|half=top,facing={OPP[f]}")
        if gable:
            for q in ((0,1) if st else (0,)):
                if yy+q>=y:
                    for a in (a1,a2):
                        for c in range(max(lo+1,b1),min(hi-1,b2)+1):
                            g=gable(a,c,yy+q)
                            if g: put(a,yy+q,c,g)
        yy+=2 if st else 1; lo+=1; hi-=1; i+=1
    return yy-1

# ---------------------------------------------------------------- house
def house(w,d,floors=2,wall="white",base="stone",ramp="red",wood="dark_oak",ridge="z",jetty=1,steep=False,seed=0,shop=None,dormer=False,chim=1,porch=False,balcony=False,ivy=.3,inside=True,sign=None):
    """Timber-framed house on cells x +-w//2, z +-d//2, front to the south, ground floor at y=0."""
    p=Canvas(); R=random.Random(seed); hw,hd=w//2,d//2; j=jetty if floors>1 else 0
    top=5+4*(floors-1); zf=hd+j
    log=f"stripped_{wood}_log"; bark=f"{wood}_log"; plank=f"{wood}_planks"
    W=gm(WALLS[wall],4,top+2,seed,blob=1.8,sc=4); F=gm(FOOT["brick" if base=="brick" else "stone"],0,5,seed+3,blob=1.4,sc=4)
    mixfoot=gm(["cobbled_deepslate","mossy_cobblestone","cobblestone","andesite"]+WALLS[wall][1:5]*2,0,6,seed+3,blob=1.3,sc=4)
    ground=F if base in("stone","brick") else mixfoot
    trap="spruce_trapdoor" if wood=="dark_oak" else "dark_oak_trapdoor"
    # masses
    p.box(-hw,-7,-hd,hw,0,hd,gm(["cobbled_deepslate","tuff","mossy_cobblestone","cobblestone","cobblestone","andesite"],-7,2,seed,j=1.6))
    p.box(-hw,1,-hd,hw,4,hd,ground)
    p.box(-hw,5,-hd,hw,top,zf,W)
    p.carve(box(-hw+1,1,-hd+1,hw-1,4,hd-1))
    p.box(-hw+1,0,-hd+1,hw-1,0,hd-1,{"spruce_planks":5,"stripped_spruce_wood":1})
    for f in range(1,floors):
        yb=1+4*f
        p.carve(box(-hw+1,yb+1,-hd+1,hw-1,yb+3,zf-1))
        p.box(-hw+1,yb,-hd+1,hw-1,yb,zf-1,"spruce_planks")
    p.box(-hw+1,top,-hd+1,hw-1,top,zf-1,"spruce_planks")
    # quoins on the stone storey
    for x in (-hw,hw):
        for z in (-hd,hd):
            for y in range(1,5): p.set(x,y,z,(("stone_bricks","polished_andesite")[y%2] if base in("stone","brick") else bark))
    # frames
    px=postset(hw); pz=sorted(set(postset(hd))|{zf})
    if j: pz=[q for q in pz if q!=hd]
    for x in range(-hw,hw+1):
        for z in (-hd,zf): p.set(x,5,z,bark+"|axis=x")
        if j: p.set(x,5,hd,bark+"|axis=x")
    for z in range(-hd,zf+1):
        for x in (-hw,hw): p.set(x,5,z,bark+"|axis=z")
    p.set(-hw,5,zf,bark+"|axis=z"); p.set(hw,5,zf,bark+"|axis=z")
    for f in range(1,floors):
        yb=1+4*f
        for y in range(yb+1,yb+5):
            for x in px:
                for z in (-hd,zf): p.set(x,y,z,log)
            for z in pz:
                for x in (-hw,hw): p.set(x,y,z,log)
        yt=yb+4
        for x in range(-hw,hw+1):
            for z in (-hd,zf): p.set(x,yt,z,log+"|axis=x")
        for z in range(-hd+1,zf):
            for x in (-hw,hw): p.set(x,yt,z,log+"|axis=z")
    pots=["potted_poppy","potted_azalea_bush","potted_allium","potted_cornflower","potted_oxeye_daisy","potted_red_tulip","potted_fern"]
    def window(face,c,y,shut=True,h=2,box_=True):
        dx,dz=HZ[face]
        edge={"south":(zf if y>4 else hd),"north":-hd,"east":hw,"west":-hw}[face]
        at=(lambda k,o:(k,edge+o*dz)) if dz else (lambda k,o:(edge+o*dx,k))
        for q in range(h): X,Z=at(c,0); p.set(X,y+q,Z,"glass_pane")
        if shut:
            for s in (-1,1):
                for q in range(h): X,Z=at(c+s,1); p.set(X,y+q,Z,f"{trap}|open=true,facing={face}")
        X,Z=at(c,1)
        if box_ and R.random()<.7:
            p.set(X,y-1,Z,f"{trap}|half=top,facing={face}"); p.set(X,y,Z,R.choice(pots))
        elif y>5: p.set(X,y+h,Z,f"{wood}_slab|type=bottom") if R.random()<.5 else None
    # upper windows
    for f in range(1,floors):
        y=1+4*f+2
        for face,ps in (("south",px),("north",px),("east",pz),("west",pz)):
            for a,c in bays(ps):
                L=c-a+1
                if L==3 or L==4: window(face,(a+c)//2,y-0,True)
                elif L==1:
                    if R.random()<.45: window(face,a,y,False)
                elif L==2: window(face,a if R.random()<.5 else c,y,False)
                else:
                    m=(a+c)//2; window(face,m-1,y,False); window(face,m+1,y,False)
                    for s in (-2,2):
                        dx,dz=HZ[face]; e={"south":zf,"north":-hd,"east":hw,"west":-hw}[face]
                        for q in (0,1): p.set(*((m+s,y+q,e+dz) if dz else (e+dx,y+q,m+s)),f"{trap}|open=true,facing={face}")
    # door
    dx0=0 if hw in(2,3,6,7) or shop else R.choice([-2,2]) if hw>=4 else 0
    if shop: dx0=-hw+2
    p.box(dx0-1,1,hd,dx0+1,3,hd,bark); p.set(dx0,3,hd,bark+"|axis=x"); p.set(dx0-1,3,hd,bark+"|axis=x"); p.set(dx0+1,3,hd,bark+"|axis=x")
    p.door(dx0,1,hd,"south","spruce" if wood=="dark_oak" else "dark_oak")
    # ground windows
    if shop:
        for x in range(dx0+3,hw):
            p.set(x,1,hd,plank)
            for y in (2,3): p.set(x,y,hd,"glass_pane")
        for x in range(dx0+2,hw+1):
            col=shop[(x-dx0)%2]
            p.set(x,4,hd+1,f"{col}_wool"); p.set(x,3,hd+2,f"{col}_wool") if j==0 else p.set(x,4,hd+1,f"{col}_wool")
        for x in range(dx0+3,hw,2): p.set(x,1,hd+1,R.choice(["barrel|facing=up","composter","barrel|facing=south","hay_block"]))
    else:
        for x in range(-hw+2,hw-1):
            if abs(x-dx0)>=3 and (x-dx0)%3==0: window("south",x,2,False)
    for face,h in (("east",hd),("west",hd),("north",hw)):
        for c in range(-h+2,h-1,3):
            if face=="east" and chim and abs(c-0)<=2: continue
            if R.random()<.75: window(face,c,2,False,box_=R.random()<.4)
    # brackets and lanterns under the jetty
    if j:
        for x in px: p.set(x,4,hd+1,f"{wood}_stairs|half=top,facing=north")
        lx=dx0+1 if (dx0+1) not in px else dx0
        if not shop: p.set(lx,4,hd+1,"lantern|hanging=true")
    else:
        for x in (dx0-1,dx0,dx0+1): p.set(x,3,hd+1,f"{wood}_stairs|facing=north")
        p.set(dx0+2 if dx0+2<=hw else dx0-2,3,hd+1,"wall_torch|facing=south")
    # roof
    gab_posts=set(px if ridge=="z" else pz)
    def gable(a,c,y):
        if c in gab_posts and abs(c)<max(hw,hd)-0: return log
        return None
    a_=(-hw,hw) if ridge=="z" else (-hd,zf)
    Wg=gm(WALLS[wall],top-2,top+10,seed+8,blob=1.5,sc=4)
    tri=[]
    def gab(a,c,y): tri.append((a,c,y)); return "white_wool"
    # with the ridge front to back the span is the width, otherwise the depth
    over=1
    ry=roof(p,-hw,-hd,hw,zf,top+1,ramp,along="z" if ridge=="z" else "x",over=over,gable=gab,steep=steep,seed=seed,over_a=1)
    p.fill(where(lambda X,Y,Z:Y>=top+1,(-hw,top+1,-hd),(hw,ry+1,zf)),Wg,only=["white_wool"])
    mid=(0 if ridge=="z" else (zf-hd)//2)
    for a,c,y in tri:
        if c in gab_posts and c!=mid: p.set(*((c,y,a) if ridge=="z" else (a,y,c)),log)
        elif (y-top)%4==0: p.set(*((c,y,a) if ridge=="z" else (a,y,c)),log+("|axis=x" if ridge=="z" else "|axis=z"))
    span=(hw if ridge=="z" else (hd+zf)//2)
    if span>=3:
        for a,face in (((-hd,"north"),(zf,"south")) if ridge=="z" else ((-hw,"west"),(hw,"east"))):
            dx,dz=HZ[face]
            for y in (top+1,top+2):
                p.set(*((mid,y,a) if ridge=="z" else (a,y,mid)),"glass_pane")
                if span>=4:
                    for s in (-1,1): p.set(*((mid+s,y,a+dz) if ridge=="z" else (a+dx,y,mid+s)),f"{trap}|open=true,facing={face}")
            if span>=5: p.set(*((mid,ry-2,a) if ridge=="z" else (a,ry-2,mid)),bark+"|axis=y")
    # dormers on a front slope
    if dormer and ridge=="x":
        for cx in ([0] if hw<6 else [-hw//2-0,hw//2+0]):
            for z in range(zf,zf-5,-1):
                surf=top+1+(zf-z)*(2 if steep else 1)
                for x in range(cx-1,cx+2):
                    for y in range(top+1,top+4):
                        if y>=surf-0: p.set(x,y,z,log if abs(x-cx)==1 and z==zf else W and "calcite" if wall in("white",) else WALLS[wall][3])
                if top+3>=surf: p.set(cx,top+4,z,WALLS[wall][3])
            for y in (top+2,top+3): p.set(cx,y,zf,"glass_pane")
            p.set(cx,top+1,zf,log+"|axis=x")
            for z in range(zf+1,zf-6,-1):
                surf=top+1+(zf-z)*(2 if steep else 1)
                for k in range(3):
                    y=top+3+k
                    if y>=surf:
                        stem=TRIM[ramp] if z==zf+1 else rampat(ramp,.6,cx,y,z,seed)[0]
                        if k==2: p.set(cx,y,z,stem+"_slab")
                        else: p.set(cx-2+k,y,z,stem+"_stairs|facing=east"); p.set(cx+2-k,y,z,stem+"_stairs|facing=west")
    # chimney stack on the east side
    if chim:
        cm=gm(["cobbled_deepslate","cobblestone","cobblestone","granite","bricks","bricks","granite","bricks"],0,ry+2,seed+5) if ramp!="slate" else gm(STONE,0,ry+2,seed+5)
        cz=0
        rr=ry; ry=min(ry,top+2+(ry-top)//2) if ridge=="z" else ry-1
        p.box(hw+1,-7,cz-1,hw+1,3,cz+1,cm); p.set(hw+1,4,cz-1,"cobblestone_stairs|facing=south"); p.set(hw+1,4,cz+1,"cobblestone_stairs|facing=north")
        p.box(hw+1,4,cz,hw+1,ry+1,cz,cm)
        cap="brick" if ramp!="slate" else "stone_brick"
        for s,f in ((-1,"south"),(1,"north")): p.set(hw+1,ry+1,cz+s,f"{cap}_stairs|half=top,facing={f}")
        p.set(hw+2,ry+1,cz,f"{cap}_stairs|half=top,facing=west"); p.set(hw,ry+1,cz,f"{cap}_stairs|half=top,facing=east")
        p.set(hw+1,ry+2,cz,"campfire")
        for f,(dx,dz) in HZ.items(): p.set(hw+1+dx,ry+2,cz+dz,f"iron_trapdoor|open=true,facing={f}" if False else f"spruce_trapdoor|open=true,facing={f}")
        ry=rr
        if inside: p.set(hw-1,1,cz,"furnace|facing=west"); p.set(hw-1,1,cz-1,"barrel|facing=up")
    if balcony and floors>=3:
        y=9; z=zf+1
        for x in range(-2,3): p.set(x,y,z,f"{wood}_slab|type=top"); p.set(x,y,z+1,f"{wood}_slab|type=top"); p.set(x,y+1,z+1,f"{wood}_fence")
        for x in (-2,2): p.set(x,y+1,z,f"{wood}_fence"); p.set(x,y-1,z,f"{wood}_stairs|half=top,facing=north")
        p.set(0,y+1,zf,"air"); p.set(0,y+2,zf,"air"); p.door(0,y+1,zf,"south","spruce")
        for x in (-1,1): p.set(x,y+1,z,"air"); p.set(x,y+2,z,"air")
        p.set(0,y+1,z,"air"); p.set(0,y+2,z,"air")
    if sign:
        x=hw if hw not in(dx0,) else -hw; y=4
        p.set(-hw,4,hd+1+j,f"{wood}_fence"); p.set(-hw,4,hd+2+j,f"{wood}_fence"); p.set(-hw,3,hd+2+j,sign)
    # rooms
    if inside:
        p.set(0,4,0,"lantern|hanging=true")
        if hw>=3:
            p.set(-1,1,0,"spruce_fence"); p.set(-1,2,0,"brown_carpet"); p.set(-2,1,0,"spruce_stairs|facing=west"); p.set(0,1,0,"spruce_stairs|facing=east")
        p.set(hw-1,1,-hd+1,"bookshelf"); p.set(hw-1,2,-hd+1,"bookshelf"); p.set(hw-2,1,-hd+1,"crafting_table")
        for y in range(1,top): p.set(-hw+1,y,-hd+1,"ladder|facing=south")
        for f in range(1,floors):
            yb=1+4*f
            p.set(0,yb+3,0,"lantern|hanging=true")
            p.bed(hw-1,yb+1,-hd+2,"north",R.choice(["red","cyan","blue","green","brown"])); p.set(hw-2,yb+1,-hd+1,"barrel|facing=up")
            p.box(-1,yb+1,-1,1,yb+1,1,R.choice(["red_carpet","cyan_carpet","brown_carpet","gray_carpet"])); p.set(-hw+1,yb+1,zf-1,"chiseled_bookshelf|facing=north")
    # ivy climbing from the foot
    if ivy:
        s=seed+77
        p.scatter({"vine":1},.85,on=None,faces="sides",within=where(lambda X,Y,Z:(noise(X,Y*.35,Z,4,s)>.75-ivy*.5+.05*Y)&((np.abs(X)>hw)|(np.abs(Z)>hd))&(Y<top+1)&(Y>0),(-hw-2,1,-hd-2),(hw+2,top,zf+2)),seed=s)
        p.replace("vine","air",within=box(-1.4+dx0,1,hd+1,dx0+1.4,3,hd+2))
    return p
def stamp(p,x,y,z,facing="south"):
    b.paste(p,x,y,z,rotate={"south":0,"west":90,"north":180,"east":270}[facing])
# ================================================================ ZEPHYR DOCK: 5v5 bomb defuse. Attack south, defend north
RAMPS["copper"]=[("waxed_exposed_cut_copper","waxed_exposed_cut_copper"),("waxed_cut_copper","waxed_cut_copper"),("waxed_cut_copper","waxed_cut_copper"),("waxed_exposed_cut_copper","waxed_exposed_cut_copper"),("waxed_cut_copper","waxed_cut_copper")]
RAMPS["verdigris"]=[("waxed_weathered_cut_copper","waxed_weathered_cut_copper"),("waxed_oxidized_cut_copper","waxed_oxidized_cut_copper"),("waxed_oxidized_cut_copper","waxed_oxidized_cut_copper"),("waxed_weathered_cut_copper","waxed_weathered_cut_copper"),("waxed_oxidized_cut_copper","waxed_oxidized_cut_copper")]
R=80; N=2*R+1; rng=np.random.default_rng(3); PR=random.Random(3)
X,Z=np.meshgrid(np.arange(-R,R+1),np.arange(-R,R+1),indexing="ij")
def nz(sc,s): return noise(X.astype(float),0.*X,Z.astype(float),sc,s)
def ix(x,z): return int(x)+R,int(z)+R
walk=np.zeros((N,N),bool); fixed=np.full((N,N),np.nan); num=np.zeros((N,N)); den=np.full((N,N),1e-12); AREA={}
def area(n,x1,z1,x2,z2,h):
    s=(slice(x1+R,x2+R+1),slice(z1+R,z2+R+1)); walk[s]=True; fixed[s]=h; AREA[n]=(x1,z1,x2,z2,h)
def lane(pts,w):
    for (x1,z1,h1),(x2,z2,h2) in zip(pts,pts[1:]):
        n=int(max(abs(x2-x1),abs(z2-z1))*2)+1
        for t in np.linspace(0,1,n):
            x,z,h=x1+(x2-x1)*t,z1+(z2-z1)*t,h1+(h2-h1)*t
            walk[np.maximum(np.abs(X-x),np.abs(Z-z))<=w/2]=True; g=np.exp(-((X-x)**2+(Z-z)**2)/5); num[:]+=g*h; den[:]+=g
# lanes first, rooms over them
lane([(-12,54,0),(-28,54,0),(-40,50,0),(-40,42,0)],7); lane([(12,54,0),(28,54,0),(41,50,0),(41,40,0)],7)
lane([(0,50,0),(0,39,0),(14,35,0),(14,24,0),(5,18,0)],7)                                   # mid approach, bent
lane([(-43,32,0),(-43,21,0),(-55,16,0),(-55,3,0),(-55,-8,2.5)],7)                       # A main
lane([(-9,8,0),(-24,8,1),(-24,-14,2.5),(-32,-14,2.5)],6)                                    # A short
lane([(43,30,0),(43,21,-1),(55,15,-2),(55,-8,-3)],7)                                    # B main
lane([(30,30,0),(30,13,-1),(39,9,-1.5),(39,-8,-3)],6)                                                 # B tunnel
lane([(9,1,0),(20,1,-1),(20,-15,-3),(30,-15,-3)],6)                                    # B short
lane([(0,-14,0),(-5,-22,1),(-5,-33,1),(9,-38,1),(9,-46,1)],6)                                       # mid to defence
lane([(-10,-52,1),(-27,-52,1.5),(-40,-45,2.5),(-42,-34,2.5)],7); lane([(12,-52,1),(28,-51,0),(41,-45,-2),(43,-32,-3)],7)
lane([(-5,-26,1),(-17,-26,1.5),(-17,-33,2),(-32,-31,2.5)],5); lane([(9,-39,1),(20,-39,0),(20,-29,-2),(30,-28,-3)],5)
area("attack spawn",-14,49,14,61,0); area("A lobby",-51,31,-30,44,0); area("B lobby",28,29,52,43,0); area("mid",-11,-14,11,19,0)
area("A site",-61,-37,-31,-9,2.5); area("B site",29,-36,61,-9,-3); area("defence spawn",-13,-60,14,-46,1)
gs=num/den; H=np.where(walk,np.where(np.isnan(fixed),gs,fixed),0.)
for _ in range(60):                                            # settle ramps next to rooms, half a block at a time
    lo=np.minimum.reduce([np.where(np.roll(walk,s,a),np.roll(H,s,a),99) for a in (0,1) for s in (1,-1)])+.5
    hi=np.maximum.reduce([np.where(np.roll(walk,s,a),np.roll(H,s,a),-99) for a in (0,1) for s in (1,-1)])-.5
    H=np.where(walk&np.isnan(fixed),np.clip(H,np.minimum(hi,lo),np.maximum(hi,lo)),H)
H=np.where(walk,np.round(H*2)/2,0.)
for _ in range(80):
    lo=np.minimum.reduce([np.where(np.roll(walk,s,a),np.roll(H,s,a),99) for a in (0,1) for s in (1,-1)])+.5
    H=np.where(walk&np.isnan(fixed),np.minimum(H,lo),H)
HI=np.floor(H).astype(int)
# land round the lanes; open sky on the outer side of the sites and spawns
dist=np.where(walk,0,99); near=np.where(walk,H,0.)
for k in range(1,22):
    for a,s in ((0,1),(0,-1),(1,1),(1,-1)):
        m=(dist==99)&(np.roll(dist,s,a)==k-1); near[m]=np.roll(near,s,a)[m]; dist[m]=k
sky=((X<-61)&(Z<-6)&(Z>-41))|((X>61)&(Z<-6)&(Z>-41))|((Z>61)&(np.abs(X)<24))|((Z<-60)&(np.abs(X)<24))|((X<-57)&(Z>-8)&(Z<12))
land=((dist<=8+1.5*nz(9,4))|((np.abs(X)<44)&(np.abs(Z)<46)))&~sky; mass=land&~walk
def bil(A,x,z):
    x=np.clip(np.asarray(x,float)+R,0,N-1.001); z=np.clip(np.asarray(z,float)+R,0,N-1.001); i=np.floor(x).astype(int); j=np.floor(z).astype(int); u=x-i; v=z-j
    return A[i,j]*(1-u)*(1-v)+A[i+1,j]*u*(1-v)+A[i,j+1]*(1-u)*v+A[i+1,j+1]*u*v
def at_(A,x,z): return A[np.clip(np.rint(x).astype(int)+R,0,N-1),np.clip(np.rint(z).astype(int)+R,0,N-1)]
full=lambda f,y1,y2:where(f,(-R,y1,-R),(R,y2,R))
# ---- the floating rock
void=~land; dv=np.where(void,0,99)
for k in range(1,60):
    for a,s in ((0,1),(0,-1),(1,1),(1,-1)): dv=np.where((dv==99)&(np.roll(dv,s,a)==k-1),k,dv)
base=np.where(walk,HI,np.floor(near)).astype(int)
under=-5-np.minimum(dv,26)*(.75+.35*nz(15,8))-2.2*np.abs(nz(5,9))
b._room((-R,-42,-105),(R,60,105))
b.fill(full(lambda x,y,z:at_(land,x,z)&(y<=at_(base,x,z))&(y>=at_(under,x,z)),-42,6),"stone")
rock=strata([(3,"stone"),(2,"andesite"),(2,"tuff"),(3,"calcite"),(1,"diorite"),(2,"stone"),(2,"tuff"),(1,"cobbled_deepslate")],wobble=4,seed=5,start=-60)
b.paint(full(lambda x,y,z:y<at_(base,x,z),-42,6),rock)
b.paint(full(lambda x,y,z:(y<at_(base,x,z)-3)&(noise(x,y,z,5,12)>.75),-42,6),{"moss_block":2,"mossy_cobblestone":1})
# ---- floors: quiet, so players stand out; edges and rooms colour-coded
def zone(x,z):
    if x<-28 and z<16: return "A"
    if x>26 and z<16: return "B"
    return "M"
FL={"M":["andesite","polished_andesite","andesite","stone_bricks","polished_andesite"],"A":["calcite","polished_diorite","smooth_quartz","polished_diorite","calcite"],"B":["stone_bricks","polished_andesite","stone_bricks","polished_tuff","tuff_bricks"]}
SL={"andesite":"andesite_slab","polished_andesite":"polished_andesite_slab","stone_bricks":"stone_brick_slab","calcite":"polished_diorite_slab","polished_diorite":"polished_diorite_slab","smooth_quartz":"smooth_quartz_slab","polished_tuff":"polished_tuff_slab","tuff_bricks":"tuff_brick_slab","waxed_cut_copper":"waxed_cut_copper_slab","waxed_oxidized_cut_copper":"waxed_oxidized_cut_copper_slab"}
fn=nz(6,20)*.5+.5
for i,j in zip(*np.nonzero(walk)):
    x,z=i-R,j-R; k=zone(x,z); m=FL[k][int(np.clip(fn[i,j]*5+(rng.random()-.5)*.8,0,4))]
    edge=not(walk[i-1,j] and walk[i+1,j] and walk[i,j-1] and walk[i,j+1])
    if edge: m="waxed_cut_copper" if z>16 else "waxed_oxidized_cut_copper"
    b.set(x,HI[i,j],z,m)
    if H[i,j]>HI[i,j]: b.set(x,HI[i,j]+1,z,SL[m])
# ---- buildings between the lanes: blocks of about nine, each its own height, wall and roof
seeds=[(a+PR.uniform(-3,3),c+PR.uniform(-3,3)) for a in range(-75,80,10) for c in range(-70,75,10)]
Dm=np.stack([np.maximum(np.abs(X-a),np.abs(Z-c))+.15*np.abs(X-a) for a,c in seeds]); reg=Dm.argmin(0)
HT=[PR.choice([7,8,9,9,10,11,12]) for _ in seeds]; WL=[PR.choice(["white","white","cream","brick","rose"]) for _ in seeds]
rn=np.zeros((N,N),int); topy=np.zeros((N,N),int)
for r in range(len(seeds)):
    m=mass&(reg==r)
    if m.any(): topy[m]=int(np.round(near[m].max()))+HT[r]
diff=mass.copy()
for a,s in ((0,1),(0,-1),(1,1),(1,-1)): diff&=mass&(np.roll(reg,s,a)==reg)&np.roll(mass,s,a)
de=np.where(mass&~diff,0.,np.where(mass,9.,-1.))
for k in range(1,9):
    for a,s in ((0,1),(0,-1),(1,1),(1,-1)): de=np.where((de==9)&(np.roll(de,s,a)==k-1),k,de)
gb=np.floor(near).astype(int); NZ=noise(X.astype(float),0.*X,Z.astype(float),3,40)
b.fill(full(lambda x,y,z:at_(mass,x,z)&(y>at_(gb,x,z))&(y<=at_(topy,x,z)),-4,20),"stone")
FOOTN=["tuff","mossy_cobblestone","cobblestone","stone_bricks","andesite","stone_bricks"]
for i,j in zip(*np.nonzero(mass)):
    x,z=i-R,j-R; r=reg[i,j]; t=topy[i,j]; g=gb[i,j]; W=WALLS[WL[r]]
    seam=False
    for f,(dx,dz) in HZ.items():
        q=reg[i+dx,j+dz] if mass[i+dx,j+dz] else -1; lo=(topy[i+dx,j+dz] if mass[i+dx,j+dz] else HI[i+dx,j+dz] if walk[i+dx,j+dz] else g-3)
        if lo>=t or q==r: continue
        c=(x if dz else z); cd=(1,0) if dz else (0,1)
        ends=[not(mass[i+s*cd[0],j+s*cd[1]] and reg[i+s*cd[0],j+s*cd[1]]==r) for s in (1,-1)]
        onwalk=walk[i+dx,j+dz]
        for y in range(max(lo+1,g-3),t+1):
            rel=y-g; v=rel/(t-g)+.16*n1(x,y,z,4,31)+(rng.random()-.5)*.12
            if rel<=3: m=FOOTN[int(np.clip((rel+n1(x,y,z,3,33)*1.3+.8)*1.5,0,5))]
            else: m=W[int(np.clip(v*len(W),0,len(W)-1))]
            if any(ends): m="stripped_dark_oak_log" if rel>4 else ("polished_andesite" if rel%2 else "stone_bricks")
            elif rel==4: m="dark_oak_log|axis="+("x" if dz else "z")
            elif y==t: m="stripped_dark_oak_log|axis="+("x" if dz else "z")
            elif c%4==1 and (rel in (6,7) or (rel in (10,11) and t-g>11)): m="light_blue_stained_glass" if (x*7+z*3+rel//4)%3 else "ochre_froglight"
            b.set(x,y,z,m)
        # overhead dressing only: nothing here changes cover at head height
        X_,Z_=x+dx,z+dz
        if lo<t-3 or onwalk:
            if not b.solid(X_,t+0,Z_): b.set(X_,t,Z_,f"dark_oak_stairs|half=top,facing={OPP[f]}")
            if c%4==1 and not any(ends): b.set(X_,g+5,Z_,f"dark_oak_trapdoor|half=top,facing={f}"); b.set(X_,g+6,Z_,PR.choice(["potted_red_tulip","potted_azalea_bush","potted_cornflower","potted_fern"]))
            elif c%4 in (0,2) and not any(ends) and not ((c+1)%4==1 and ends[0]): b.set(X_,g+6,Z_,f"spruce_trapdoor|open=true,facing={f}"); b.set(X_,g+7,Z_,f"spruce_trapdoor|open=true,facing={f}")
            if onwalk and c%8==3 and not any(ends): b.set(X_,g+4,Z_,f"dark_oak_trapdoor|half=top,facing={f}") if False else (b.set(X_,g+5,Z_,"dark_oak_fence"),b.set(X_,g+4,Z_,"lantern|hanging=true"))
rh=np.where(mass,topy+np.minimum(de,4)*1.0+.2,-50.)
for col,cond in (("copper",Z>16),("verdigris",(Z<=16)&(X<14)),("slate",(Z<=16)&(X>=14))):
    M=mass&cond&(topy>0); 
    b.fill(where(lambda x,y,z,M=M:at_(M,x,z)&(y>at_(topy,x,z)+.4)&(y<=bil(rh,x,z)+.6),(-R,2,-R),(R,26,R)),gm(FULL(col),6,18,50,j=1,blob=2.5,sc=4),smooth=True)
# ================================================================ SITES, COVER, MID TOWER, AIRSHIPS
def g(x,z): return HI[ix(x,z)]+(1 if H[ix(x,z)]>HI[ix(x,z)] else 0)
def crate(x,z,w=2,d=2,h=2,kind="spruce"):
    y=int(min(HI[ix(a,c)] for a in range(x,x+w) for c in range(z,z+d)))
    for a in range(x,x+w):
        for c in range(z,z+d):
            for k in range(1,h+1): b.set(a,y+k,c,PR.choice(["barrel|facing=up","spruce_planks","stripped_spruce_wood","barrel|facing=south"]) if kind=="spruce" else kind)
    if h>=2 and w*d>=4: b.set(x,y+h+1,z,"spruce_slab")
def container(x1,z1,x2,z2,col,h=3):
    y=HI[ix(x1,z1)]
    for a in range(x1,x2+1):
        for c in range(z1,z2+1):
            for k in range(1,h+1):
                e=(a in (x1,x2))+(c in (z1,z2))+(k in (1,h)); rib=((a if x2-x1>z2-z1 else c)%2)
                b.set(a,y+k,c,f"{col}_concrete" if rib or (k==h and e<2) else f"{col}_terracotta")
def letter(ch,cx,cz,mat):
    P={"A":["01110","10001","10001","11111","10001","10001","10001"],"B":["11110","10001","10001","11110","10001","10001","11110"]}[ch]
    for r_,row in enumerate(P):
        for c_,v in enumerate(row):
            if v=="1": b.set(cx-2+c_,HI[ix(cx-2+c_,cz-3+r_)],cz-3+r_,mat)
def half(y): return y
def pave(x1,z1,x2,z2,edge,fill):
    for a in range(x1,x2+1):
        for c in range(z1,z2+1):
            y=HI[ix(a,c)]; m=edge if a in(x1,x2) or c in(z1,z2) else fill
            b.set(a,y,c,m)
            if H[ix(a,c)]>y: b.set(a,y+1,c,None)
# A: site floors sit on a half step, so lay the plant zone flush
A=(-51,-28,-39,-16); B_=(38,-28,50,-16)
def zonepave(x1,z1,x2,z2,edge,fill,ch,ink):
    for a in range(x1,x2+1):
        for c in range(z1,z2+1):
            y=HI[ix(a,c)]; m=edge if a in(x1,x2) or c in(z1,z2) else fill
            up=H[ix(a,c)]>y
            if up: b.set(a,y+1,c,SL.get(m,"smooth_quartz_slab"))
            b.set(a,y,c,m)
    P={"A":["01110","10001","10001","11111","10001","10001","10001"],"B":["11110","10001","10001","11110","10001","10001","11110"]}[ch]
    cx,cz=(x1+x2)//2,(z1+z2)//2
    for r_,row in enumerate(P):
        for c_,v in enumerate(row):
            if v=="1":
                a,c=cx-2+c_,cz-3+r_; y=HI[ix(a,c)]
                b.set(a,y+1 if H[ix(a,c)]>y else y,c,ink[1] if H[ix(a,c)]>y else ink[0])
SL["yellow_terracotta"]="waxed_cut_copper_slab"
zonepave(*A,"waxed_cut_copper","polished_diorite","A",("waxed_cut_copper","waxed_cut_copper_slab")); zonepave(*B_,"purple_terracotta","polished_andesite","B",("purple_concrete","purpur_slab"))
# site A: open observatory, columns, a half dome over the back and high ground
yA=2
for x,z in ((-55,-33),(-55,-12),(-36,-33),(-36,-13)):
    b.box(x,yA+1,z,x+1,yA+8,z+1,"quartz_pillar"); b.box(x-1,yA+1,z-1,x+2,yA+1,z+2,"polished_diorite"); b.box(x-1,yA+9,z-1,x+2,yA+9,z+2,"waxed_cut_copper"); b.set(x,yA+10,z,"sea_lantern")
def platform(x1,z1,x2,z2,y,mat,edge,open_=()):
    b.box(x1,y,z1,x2,y,z2,mat)
    for a in range(x1,x2+1):
        for c in range(z1,z2+1):
            if a in(x1,x2) or c in(z1,z2):
                b.set(a,y,c,edge)
                if not any(p<=a<=q and r<=c<=s for p,r,q,s in open_): b.set(a,y+1,c,"diorite_wall" if (a+c)%4 else "polished_diorite")
platform(-61,-37,-47,-32,yA+5,"spruce_planks","waxed_oxidized_cut_copper",((-49,-32,-47,-32),))
for x in (-60,-54,-48): b.box(x,yA+1,-36,x,yA+4,-36,"stripped_dark_oak_log"); b.box(x,yA+1,-33,x,yA+4,-33,"stripped_dark_oak_log")
for k in range(5):                                             # stair up to it, south-east side
    for x in (-49,-48,-47):
        b.set(x,yA+5-k,-31+k,"smooth_quartz_stairs|facing=north"); 
        for y in range(yA+1,yA+5-k): b.set(x,y,-31+k,"polished_diorite")
b.fill(sphere((-54,yA+13,-35),2.6),{"waxed_cut_copper":3,"gold_block":1}); b.box(-54,yA+6,-35,-54,yA+10,-35,"waxed_cut_copper") if False else None
b.box(-54,yA+6,-35,-54,yA+10,-35,"polished_deepslate_wall"); b.fill(torus((-54,yA+13,-35),5,.55,"y").rotate("x",28,(-54,yA+13,-35)),"waxed_cut_copper"); b.fill(torus((-54,yA+13,-35),7,.55,"y").rotate("z",35,(-54,yA+13,-35)),"gold_block")
_gold=[p for p in ((x,y,z) for x in range(-63,-45) for y in range(yA+7,yA+20) for z in range(-44,-27)) if b.get(*p)=="gold_block" and abs(p[1]-yA-13)>1]
for q,m in ((.1,"blue_ice"),(.45,"purpur_block"),(.8,"red_terracotta")): b.fill(sphere(_gold[int(q*len(_gold))],1.3),m)
for a in ((-45,-14,3,1,2),(-58,-22,2,3,2),(-37,-24,2,2,3),(-41,-19,2,1,1),(-52,-17,1,3,1),(-34,-34,2,2,2),(-42,-31,3,1,2)): crate(*a[:5],kind="polished_diorite" if a[0]%2 else "chiseled_quartz_block")
# site B: cargo dock with containers and a crane
for a in ((33,-30,35,-25,"red"),(53,-24,59,-22,"cyan"),(44,-14,49,-12,"orange"),(38,-34,44,-32,"blue"),(55,-15,57,-10,"yellow")): container(*a)
container(53,-24,57,-22,"yellow",3)
for a in range(39,44):
    for c in range(-34,-31):
        for k in range(4,7): b.set(a,-3+k,c,"white_concrete" if (a%2 or (k==6 and c==-33)) else "white_terracotta")
yB=-3; b.box(53,yB+4,-24,57,yB+6,-22,"green_terracotta"); 
for a in ((39,-22,2,2,1),(47,-25,2,2,2),(34,-12,2,2,2),(51,-32,2,2,2),(59,-31,2,2,2),(40,-11,2,2,2)): crate(*a)
b.box(59,yB+1,-29,60,yB+16,-28,"waxed_weathered_cut_copper"); b.box(40,yB+16,-29,63,yB+17,-28,"waxed_weathered_cut_copper")
for x in range(41,60,3): b.set(x,yB+16,-29,"waxed_cut_copper"); b.set(x,yB+16,-28,"waxed_cut_copper")
for y in range(yB+11,yB+16): b.set(44,y,-28,"iron_chain")
b.box(42,yB+8,-30,46,yB+10,-27,"spruce_planks"); b.box(42,yB+8,-30,46,yB+8,-27,"dark_oak_planks"); b.box(42,yB+10,-30,46,yB+10,-27,"dark_oak_planks")
platform(29,-36,37,-34,yB+5,"spruce_planks","waxed_oxidized_cut_copper",((29,-34,31,-34),)) if False else None
# B high ground: gantry along the west wall, stairs from the defence link
platform(29,-23,32,-10,yB+5,"spruce_planks","waxed_oxidized_cut_copper",((32,-19,32,-17),))
for x,z in ((32,-22),(32,-11)): b.box(x,yB+1,z,x,yB+4,z,"stripped_dark_oak_log")
for k in range(5):
    for z in (-19,-18,-17):
        b.set(33+k,yB+5-k,z,"stone_brick_stairs|facing=west")
        for y in range(yB+1,yB+5-k): b.set(33+k,y,z,"stone_bricks")
# mid: beacon tower with wind sails breaks the long line
M=gm(STONE_LIGHT,0,30,61,blob=2.4)
b.fill(cylinder(0,1,1,24,4.4,3.2),M); b.fill(cylinder(0,1,1,1,5.2),"polished_andesite"); 
for y in (6,13,20): b.fill(cylinder(0,1,y,y,5.0-.05*y),"waxed_cut_copper")
b.fill(cylinder(0,1,25,25,5),"polished_andesite"); b.fill(cylinder(0,1,26,26,5)-cylinder(0,1,26,26,4.1),"diorite_wall")
b.fill(cylinder(0,1,26,29,2.2),"light_blue_stained_glass"); b.fill(cylinder(0,1,26,29,1),"sea_lantern")
for k in range(4): b.box([3,-3,0,0][k],26,1+[0,0,3,-3][k],[3,-3,0,0][k],29,1+[0,0,3,-3][k],"waxed_cut_copper")
b.fill(lathe(0,1,[(4.6,29.6),(3.4,31.5),(1.5,34),(.3,37)]),gm(FULL("copper"),29,37,62),smooth=True); b.set(0,38,1,"lightning_rod")
for f,(dx,dz) in HZ.items():
    for y in (9,10,16,17): b.set(dx*4 if y<12 else dx*4,y,1+dz*4,"light_blue_stained_glass")
for s in range(4):
    a=math.pi/4+s*math.pi/2
    for r_ in np.arange(1,10,.5):
        b.set(round(r_*math.cos(a)),round(17+r_*math.sin(a)),7,"stripped_spruce_log")
        if r_>2.5:
            for q in (1,2): b.set(round(r_*math.cos(a)-q*math.sin(a)),round(17+r_*math.sin(a)+q*math.cos(a)),7,"white_wool" if int(r_)%3 else "orange_wool")
b.box(0,17,4,0,17,7,"stripped_dark_oak_log|axis=z")
for a in ((-9,12,2,2,2),(7,9,2,2,2),(-7,-9,2,2,2),(7,-11,2,2,1),(3,14,3,1,1)): crate(*a)
# cover along the lanes
for a in ((-42,38,2,2,2),(-34,33,2,2,2),(-46,25,2,2,2),(-54,6,2,2,2),(-26,-1,2,2,1),(-24,-8,2,1,2),(44,36,2,2,2),(34,32,2,2,2),(44,24,2,2,2),(54,2,2,2,2),(31,19,2,2,1),(21,-7,2,2,2),(-2,40,2,2,2),(12,28,2,2,1),(34,11,2,2,3),(-24,-52,2,2,2),(26,-52,2,2,2),(-7,-28,2,2,2),(-19,-30,2,1,2),(21,-34,2,1,2)):
    if all(walk[ix(a[0]+u,a[1]+v)] for u in range(a[2]) for v in range(a[3])): crate(*a)
    else: print("cover off path",a)
# B tunnel roof: the one indoor lane
for x in range(26,44):
    for z in range(5,25):
        if walk[ix(x,z)] or mass[ix(x,z)]:
            if walk[ix(x,z)]: b.set(x,6,z,"dark_oak_planks" if z%4 else "dark_oak_log|axis=x"); b.set(x,7,z,"waxed_oxidized_cut_copper"); 
            if walk[ix(x,z)] and (x,z) in((30,21),(30,15),(36,10),(39,6)): b.set(x,5,z,"lantern|hanging=true")
# spawn gates, so nobody is seen before they leave
def gate(cx,cz,w,axis,col,y):
    for k in range(-w,w+1):
        for t in (0,1):
            x,z=(cx+k,cz+t) if axis=="x" else (cx+t,cz+k)
            for q in range(5,8): b.set(x,y+q,z,"waxed_cut_copper" if q==5 and col=="orange" else "waxed_oxidized_cut_copper" if q==5 else "stripped_dark_oak_log" if abs(k)==w else ("calcite" if (k%3) else f"{col}_wool"))
            b.set(x,y+8,z,"dark_oak_slab")
gate(0,47,4,"x","orange",0); gate(-17,54,4,"z","orange",0); gate(17,54,4,"z","orange",0); gate(2,-44,4,"x","cyan",1); gate(-16,-52,4,"z","cyan",1); gate(16,-52,4,"z","cyan",0)
# railings against the sky
for i,j in zip(*np.nonzero(walk)):
    x,z=i-R,j-R
    if any(not land[i+dx,j+dz] for dx,dz in HZ.values()):
        y=g(x,z); k=(x if z in(61,-60) else z)
        if (abs(x)==61 and k%9<4): continue                    # gaps at the sites: a good shove sends people overboard
        b.set(x,y+1,z,"polished_andesite" if k%5==0 else "stone_brick_wall")
        if k%5==0: b.set(x,y+2,z,"lantern")
# ---- airships
def airship(cz,sgn,c1,c2,deck):
    n=np.array
    for k in range(3): pass
    cy=deck+19
    f=ellipsoid((0,cy,cz),(9.5,8.5,24))
    def cloth(x,y,z):
        a=math.atan2(y-cy,x); return c1+"_wool" if int((a+math.pi)*6/math.pi)%3==0 else ("white_wool" if abs(z-cz)<19 else c1+"_wool")
    b.fill(f-ellipsoid((0,cy,cz),(8.3,7.3,22.6)),cloth)
    for dz in (-13,0,13):
        r=math.sqrt(1-(dz/24)**2); b.fill((ellipsoid((0,cy,cz),(10.1,9.1,24.5))-f)&box(-11,cy-10,cz+dz,11,cy+10,cz+dz),c2)
    e=cz+sgn*22
    for d_ in range(0,9):                                      # tail fins
        for u in range(2,8-d_//2):
            for q in ((u,0),(-u,0),(0,u),(0,-u)): b.set(q[0],cy+q[1],e+sgn*(d_-5),c1+"_wool" if (d_+u)%4 else "white_wool")
    # hull
    for z in range(-17,18):
        w=5.2*math.sqrt(max(0,1-(abs(z)/18.)**2.6)); 
        for y in range(-4,2):
            ww=w*(1-.13*(1-y)**1.15) if y<1 else w+.4
            for x in range(-7,8):
                if abs(x)<=ww: b.set(x,deck+y,cz+z,("dark_oak_planks" if y in(1,-1) else "spruce_planks") if abs(x)>ww-1 or y==-4 else ("spruce_planks" if y==0 else "stripped_spruce_wood" if y<0 else "air"))
        if z%6==0 and w>2:
            for s in (-1,1): b.line((s*int(w),deck+1,cz+z),(s*int(w),deck+12,cz+z),"iron_chain")
    b.box(-2,deck+1,cz-3,2,deck+3,cz+3,"stripped_dark_oak_wood"); b.box(-3,deck+4,cz-4,3,deck+4,cz+4,c2); b.set(0,deck+2,cz-4*0-3,"glass_pane"); b.set(-2,deck+2,cz,"glass_pane"); b.set(2,deck+2,cz,"glass_pane")
    for s in (-1,1):
        b.box(s*2,deck-1,cz+sgn*8,s*8,deck-1,cz+sgn*8,"dark_oak_log|axis=x"); 
        for a in range(8):
            t=a*math.pi/4
            for r_ in (1,2,3): 
                if a%2==0: b.set(s*8,round(deck-1+r_*math.sin(t)),round(cz+sgn*8+r_*math.cos(t)),"waxed_cut_copper" if r_<3 else "spruce_slab")
    b.box(0,deck-1,cz,0,deck-1,cz,"lantern") if False else None
airship(84,1,"orange","waxed_cut_copper",0); airship(-83,-1,"cyan","waxed_oxidized_cut_copper",1)
for z,y,s in ((62,0,1),(-61,1,-1)):
    for k in range(6):
        for x in (-1,0,1): 
            if not b.solid(x,y,z+s*k): b.set(x,y,z+s*k,"spruce_planks")
    # the gangway gate stays shut: ships are scenery, so nobody shoots from the deck
# hanging lamps and chains under the rock
UR=random.Random(4)
for _ in range(60):
    x,z=UR.randint(-60,60),UR.randint(-56,56)
    if not land[ix(x,z)]: continue
    y=-42
    while y<0 and not b.solid(x,y,z): y+=1
    n=UR.randint(2,7)
    for k in range(1,n): b.set(x,y-k,z,"iron_chain")
    b.set(x,y-n,z,"lantern|hanging=true")
