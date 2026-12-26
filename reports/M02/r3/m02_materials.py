"""P2 mineral paints, runoff, brushed metal, sky, weathered paving."""
import bpy,math
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
class Graph:
    def __init__(self,nt):
        self.nt=nt;self.x=-1150;self.y=360
    def node(self,typ,**kw):
        v=self.nt.nodes.new('ShaderNode'+typ);v.location=(self.x,self.y)
        self.y-=340
        if self.y< -1250:self.x+=230;self.y=360
        for k,p in kw.items():setattr(v,k,p)
        return v
    def set(self,inp,v):
        if hasattr(v,'node'):self.nt.links.new(v,inp)
        else:inp.default_value=v
    def noise(self,vec,scale,detail=4):
        n=self.node('TexNoise')
        self.set(n.inputs[0],vec);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        return n.outputs[0]
    def ramp(self,f,low,high,a=.22,b=.79):
        r=self.node('ValToRGB');self.set(r.inputs[0],f)
        for k,(col,pos) in enumerate([(low,a),(high,b)]):
            e=r.color_ramp.elements[k];e.position=pos;e.color=rgb(col) if isinstance(col,str) else col
        return r.outputs[0]
    def mix(self,x,y,fac,op='MIX'):
        v=self.node('MixRGB',blend_type=op)
        for i,z in enumerate([fac,x,y]):self.set(v.inputs[i],z)
        return v.outputs[0]
    def clouds(self,direction):
        sep=self.node('SeparateXYZ');self.set(sep.inputs[0],direction)
        col=self.ramp(sep.outputs[2],'e4e9ee','2372b8',0,.39)
        n=self.noise(self.stretch(direction,(4.7,4.7,10.2)),1.5,6)
        mask=self.ramp(n,'040405','ffffff',.493,.663)
        return self.mix(col,rgb('fff9f0'),mask)
    def stretch(self,p,scale):
        u=self.node('VectorMath',operation='MULTIPLY');self.set(u.inputs[0],p);self.set(u.inputs[1],scale)
        return u.outputs[0]
def palette():
    out={}
    def mat(k,h,r=.7,metal=0,alt=None,s=1,style='',emit=0):
        m=bpy.data.materials.new('M02_'+k);m.use_fake_user=True;m.use_nodes=True
        m.diffuse_color=rgb(h);m.roughness=r;m.metallic=metal
        out[k]=m;g=Graph(m.node_tree);b=m.node_tree.nodes.get('Principled BSDF')
        b.location=(680,180);m.node_tree.nodes.get("Material Output").location=(1060,180)
        b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=r
        c=rgb(h)
        if alt:
            p=g.node('NewGeometry').outputs['Position']
            if style=='glass':
                # Angle-dependent environment reflections over muted varied glazing.
                c=g.ramp(g.node('ObjectInfo').outputs['Random'],h,alt,0,1)
                b.inputs['Coat Weight'].default_value=.42;b.inputs['Coat Roughness'].default_value=.09
                b.inputs['IOR'].default_value=1.54
                stripe=g.noise(g.stretch(p,(13,13,.6)),1)
                g.set(b.inputs['Roughness'],g.ramp(stripe,'464646','737373'))
                # World-oriented cloud layer reflected in each pane, with a subtle blind behind it.
                v=g.node('TexCoord').outputs['Reflection']
                reflected=g.clouds(v)
                z=g.node('SeparateXYZ');g.set(z.inputs[0],v)
                angle=g.ramp(z.outputs[2],'080c10','f3f5ff',.04,.37)
                cloudshade=g.mix(reflected,angle,1,'MULTIPLY')
                g.set(b.inputs['Emission Color'],cloudshade)
                b.inputs['Emission Strength'].default_value={'Glass':.36,'Transom':.26,'Shade':.11,'Curtain':.17}[k]
                if k=='Curtain':
                    c=g.ramp(g.noise(g.stretch(p,(15,15,.25)),1.5,1),'294e56','97aaae',.24,.78)
            else:
                noise=g.noise(p,s)
                c=g.ramp(noise,alt,h,.28,.69)
                grain=g.noise(p,38,2)
                if style in ('wall','tower','dust','rail'):
                    streak=g.noise(g.stretch(p,(5.2,5.2,.58)),1)
                    stain=g.ramp(streak,'99907f','ffffff',.22,.49)
                    c=g.mix(c,stain,.14 if style=='wall' else .19,'MULTIPLY')
                    if style=='tower':
                        patina=g.ramp(g.noise(p,1.35,6),'ffffffff'[:6],'f5d0be',.59,.66)
                        c=g.mix(c,patina,.45,'MULTIPLY')
                    if style=='dust':
                        z=g.node('SeparateXYZ');g.set(z.inputs[0],p)
                        c=g.mix(c,g.ramp(z.outputs[2],'675646','ffffff',0,.29),.76,'MULTIPLY')
                if style=='pavers':
                    u=g.node('TexBrick');u.offset=.5;u.offset_frequency=2
                    g.set(u.inputs[0],p)
                    for key,value in [('Scale',1.),('Mortar Size',.004),('Mortar Smooth',.8),('Brick Width',1.16),('Row Height',.49),('Color1',rgb('e0ded4')),('Color2',rgb('bebbb5')),('Mortar',rgb('69685f'))]:
                        g.set(u.inputs[key],value)
                    c=g.mix(c,u.outputs[0],.84,'MULTIPLY')
                    grain=g.mix(grain,u.outputs[1],.72,'SUBTRACT')
                bump=g.node('Bump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.008
                g.set(bump.inputs['Height'],grain);g.set(b.inputs['Normal'],bump.outputs[0])
        if k in ('Pier','Stone','Lime','Apricot','Soffit','Pavement','RoundPier','Coral','BaseCoral','Bed','Path','Moss'):
            ao=g.node('AmbientOcclusion');ao.inputs['Distance'].default_value=1.35
            c=g.mix(c,ao.outputs['Color'],.62,'MULTIPLY')
        if emit:
            b.inputs['Emission Color'].default_value=rgb(h);b.inputs['Emission Strength'].default_value=emit
        g.set(b.inputs['Base Color'],c)
    mat('Lime','f2f0e7',.79,0,'d4d1c7',.73,'wall')
    mat('Coral','e6af9e',.77,0,'d89e8d',.57,'tower')
    mat('BaseCoral','e3ab96',.79,0,'cf9381',1,'dust')
    mat('Apricot','edba89',.72,0,'cd9966',1.33,'wall')
    mat('Pier','737578',.72,0,'5c6063',1.2,'dust')
    mat('RoundPier','c6c3b8',.7,0,'a29f99',1,'dust')
    mat('Seal','8a8279',.78)
    mat('Frame','3e474f',.36,.45)
    mat('Sill','747878',.43,.3,'505458',2,'rail')
    mat('Rain','a39a8e',.85,0,'d1c7b5',4,'wall')
    mat('Frost','a9afb0',.38,.57,'777b75',5,'rail')
    mat('Dark','273339',.58,.08)
    mat('Curtain','5d8b9b',.19,.28,'447280',1,'glass')
    mat('Glass','24455a',.12,.42,'547580',1,'glass')
    mat('Transom','294354',.09,.5,'718f96',1,'glass')
    mat('Shade','182729',.4,.15,'2e4046',1,'glass')
    mat('Olive','848d2d',.34,.17,'aeac3b',.9)
    mat('Soffit','ece5d9',.76,0,'dedbd5',1.1)
    mat('Tube','fff2d5',.38,.2,emit=.32)
    mat('Stone','c5beb2',.69,0,'aba79d',1.3)
    mat('Bed','826747',.98,0,'48432a',1.2)
    mat('Moss','8b9951',.92,0,'565e2c',1.34)
    mat('Path','eee4cf',.84,0,'cdbda5',1.0)
    mat('Pavement','d4cec0',.74,0,'bfbcb7',1.3,'pavers')
    mat('Steel','a8a5a0',.3,.75)
    mat('Cloth','ac1933',.92)
    mat('Clay','bc6348',.75,0,'924d3c',3.2)
    for name,c in [('LeafA','577531'),('LeafB','84943a'),('LeafC','34562d'),('PetalA','d7196b'),('PetalB','f04687'),('PetalC','9d245a'),('Dry','ab7d38'),('Wood','604a36'),('Chalk','f2e5ca'),('Yellow','f1bb38')]:
        mat(name,c,.66,emit=.08 if name.startswith('Petal') else 0)
    m=out['Cloth']
    g=Graph(m.node_tree)
    from site_common import ROOT
    plate=bpy.data.images.load(str(ROOT/'assets/textures/teaching/Motto.png'))
    plate.name='M02_Motto';plate['owner']='M02'
    plate.filepath=bpy.path.relpath(str(ROOT/'assets/textures/teaching/Motto.png'))
    plate.use_fake_user=True;plate.pack()
    t=g.node('TexImage');t.image=plate;t.extension='EXTEND'
    sides=g.node('NewGeometry')
    c=g.mix(t.outputs[0],rgb('ac1933'),sides.outputs['Backfacing'])
    bs=m.node_tree.nodes.get('Principled BSDF')
    g.set(bs.inputs['Base Color'],c)
    g.set(bs.inputs['Emission Color'],c)
    bs.inputs['Emission Strength'].default_value=.19
    return out
def sky(base):
    w=base.copy();w.name='M02_Daylight';w.use_fake_user=True
    g=Graph(w.node_tree);bg=w.node_tree.nodes.get('Background')
    tex=g.node('TexCoord').outputs['Generated']
    col=g.clouds(tex)
    g.set(bg.inputs[0],col)
    ray=g.node('LightPath')
    direct=g.mix((.73,.73,.73,1),(1.48,1.48,1.48,1),ray.outputs['Is Camera Ray'])
    g.set(bg.inputs['Strength'],direct)
    return w
