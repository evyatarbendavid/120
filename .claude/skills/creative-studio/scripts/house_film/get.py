import json,os,sys,urllib.request,concurrent.futures as cf
D=sys.argv[1]; UA={'User-Agent':'asset-fetch/1.0'}
MODELS='''sofa_02 sofa_03 modern_arm_chair_01 mid_century_lounge_chair Ottoman_01 modern_coffee_table_01 modern_coffee_table_02 coffee_table_round_01 dining_table dining_chair_02 bar_chair_round_01
modern_ceiling_lamp_01 modern_wooden_cabinet wooden_display_shelves_01 side_table_01 potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 calathea_orbifolia_01 planter_box_01 planter_box_02
island_tree_01 island_tree_02 tree_small_02 fern_02 grass_medium_01 decorative_book_set_01 book_encyclopedia_set_01 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 throw_pillows_01 hanging_picture_frame_01 food_apple_01 lemon
carved_wooden_plate brass_vase_01 outdoor_table_chair_set_01 desk_lamp_arm_01 rock_moss_set_01 periwinkle_plant electric_stove'''.split()
TEX='''oak_veneer_01 white_oak_veneer laminate_floor_02 natural_walnut_veneer brushed_concrete concrete_floor_02 marble_01 clean_asphalt concrete_pavers_02 leafy_grass wool_boucle rough_linen wood_floor_deck beige_wall_001 white_plaster_02 painted_plaster_wall gravel_floor_02 terrazzo_tiles'''.split()
HDR=['kloofendal_43d_clear_puresky','kloofendal_48d_partly_cloudy_puresky','qwantani_dusk_2_puresky','belfast_sunset_puresky']
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
jobs=[]
def info(k,kind):
    try: f=json.loads(get('https://api.polyhaven.com/files/'+k))
    except Exception as e: return [(k,'ERR',str(e)[:60])]
    out=[]
    if kind=='m':
        if 'gltf' not in f: return [(k,'ERR','keys '+' '.join(list(f)[:9]))]
        g=f['gltf'].get('1k') or f['gltf'][sorted(f['gltf'])[0]]; g=g['gltf']; out.append((k,f'm/{k}/{k}.gltf',g['url']))
        for p,v in g['include'].items(): out.append((k,f'm/{k}/{p}',v['url']))
    elif kind=='t':
        for a,n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('AO','ao'),('Displacement','disp')):
            if a in f and '2k' in f[a]: out.append((k,f't/{k}/{n}.jpg',f[a]['2k']['jpg']['url']))
    else:
        r='4k'; out.append((k,f'h/{k}.hdr',f['hdri'][r]['hdr']['url']))
    return out
with cf.ThreadPoolExecutor(12) as ex:
    r=[ex.submit(info,k,x) for x,l in (('m',MODELS),('t',TEX),('h',HDR)) for k in l]
    for q in r: jobs+=q.result()
bad=[j for j in jobs if j[1]=='ERR']; jobs=[j for j in jobs if j[1]!='ERR']
def dl(j):
    p=os.path.normpath(os.path.join(D,j[1])); assert p.startswith(D)
    if os.path.exists(p): return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    try: b=get(j[2])
    except Exception as e: return (j[0],j[1],str(e)[:60])
    open(p,'wb').write(b); return len(b)
with cf.ThreadPoolExecutor(12) as ex: res=list(ex.map(dl,jobs))
print('files',len(jobs),'MB',sum(r for r in res if isinstance(r,int))//2**20,'bad',bad,[r for r in res if not isinstance(r,int)])
