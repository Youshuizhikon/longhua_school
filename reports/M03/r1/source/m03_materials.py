"""M03. Mineral wash, granite, arcaded glass and bamboo. Coordinates in metres."""
import bpy
from m02_materials import Graph,rgb
def palette(tag):
    result={}
    def paint(k,col,rough=.68,metal=0,second=None,scale=1,amp=.001,glow=0):
        ma=tag(bpy.data.materials.new('M03_'+k));result[k]=ma
        ma.use_nodes=True;ma.use_fake_user=True;ma.diffuse_color=rgb(col)
        ma.roughness=rough;ma.metallic=metal
        g=Graph(ma.node_tree)
        b=ma.node_tree.nodes['Principled BSDF'];b.location=(970,270)
        ma.node_tree.nodes['Material Output'].location=(1300,270)
        b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
        geom=g.node('NewGeometry');p=geom.outputs['Position']
        tint=rgb(col)
        if second:
            f=g.noise(p,scale,5)
            tint=g.ramp(f,col,second,.28,.72)
            if k in ('Fascia','Pier','BedWall','BedCap','Seal'):
                stain=g.noise(g.stretch(p,(9,9,.55)),1.7,3)
                tint=g.mix(tint,g.ramp(stain,'96836a','ffffff',.27,.49),.27,'MULTIPLY')
                if k in ('Pier','BedWall'):
                    z=g.node('SeparateXYZ');g.set(z.inputs[0],p)
                    tint=g.mix(tint,g.ramp(z.outputs[2],'746956','ffffff',0,.25),.46,'MULTIPLY')
            if k=='Gravel':
                v=g.node('TexVoronoi',voronoi_dimensions='3D',feature='F1')
                g.set(v.inputs['Vector'],g.stretch(p,(1,1.13,1)));v.inputs['Scale'].default_value=25
                f=g.ramp(v.outputs['Distance'],'eeeeee','242526',.29,.66)
                gray=g.node('RGBToBW');g.set(gray.inputs[0],v.outputs['Color'])
                tint=g.ramp(gray.outputs[0],'46433d','eae7da',.12,.86)
                tint=g.mix(tint,f,.86,'MULTIPLY')
            elif k in ('Rock0','Rock1'):
                granite=g.noise(p,42,5)
                tint=g.mix(tint,g.ramp(granite,'332f29','f7f4da',.33,.67),.55,'MULTIPLY')
                f=g.mix(f,granite,.3)
            elif k=='Paving':
                coarse=g.noise(p,2.4,5)
                tint=g.mix(tint,g.ramp(coarse,'af9986','ffffff',.27,.61),.36,'MULTIPLY')
                f=g.noise(p,95,2)
                g.set(b.inputs['Roughness'],g.ramp(coarse,'9f9f9f','e8e8e8',.28,.65))
            elif k.startswith('Leaf'):
                tint=g.mix(tint,rgb('c5d882'),.17)
                b.inputs['Subsurface Weight'].default_value=0
            if amp:
                bump=g.node('Bump');g.set(bump.inputs['Height'],f)
                bump.inputs['Strength'].default_value=.62;bump.inputs['Distance'].default_value=amp
                g.set(b.inputs['Normal'],bump.outputs[0])
        if k=='Glass':
            b.inputs['Coat Weight'].default_value=.45;b.inputs['Coat Roughness'].default_value=.095
            b.inputs['IOR'].default_value=1.49
            tex=g.node('TexCoord').outputs['Reflection']
            sky=g.clouds(tex)
            tint=g.ramp(g.node('ObjectInfo').outputs['Random'],'233739','455456',0,1)
            sheen=g.noise(g.stretch(p,(6,6,.37)),4,3)
            g.set(b.inputs['Roughness'],g.ramp(sheen,'393939','797979',.32,.73))
            g.set(b.inputs['Emission Color'],g.mix(tint,sky,.22))
            b.inputs['Emission Strength'].default_value=.16
        if glow:
            g.set(b.inputs['Emission Color'],tint)
            b.inputs['Emission Strength'].default_value=glow
        g.set(b.inputs['Base Color'],tint)
    paint('Glass','364e50',.092,.82)
    paint('Fascia','ede9de',.75,0,'fffcf2',1.45,.002)
    paint('Pier','938f86',.72,0,'babbb6',1.5,.003)
    paint('Soffit','cfcabf',.78,0,'e3e1d4',3,.0006)
    paint('Seal','5f5a52',.7,0,'948e80',15,.002)
    paint('Frame','32373c',.31,.55,'555b5b',8,.00025)
    paint('Steel','272a2a',.43,.48)
    paint('Al','a8acaa',.26,.78,'8a908e',18,.0001)
    paint('Gutter','6a6961',.49,.36,'969486',7,.0006)
    paint('Mortar','46423a',.78)
    paint('Paving','a39e93',.61,0,'d8d5ca',.47,.0013)
    paint('BedWall','878783',.73,0,'bdbdb5',4,.002)
    paint('BedCap','c1bfb4',.7,0,'e9e6dc',4,.0016)
    paint('Gravel','98958d',.8,0,'78786e',16,.017)
    for i,c in enumerate(('696862','9c988d','dddacf')):paint('Pebble%d'%i,c,.77,0,'aaa9a5',57,.0012)
    paint('Rock0','746f65',.85,0,'e1dfd2',4,.043)
    paint('Rock1','827e73',.76,0,'f7f1de',5,.036)
    paint('Lamp','edeada',.43,0,glow=.27)
    paint('Light','fff5da',.4,0,glow=1.6)
    paint('Dry','a0733c',.78,0,'c1a461',9,0)
    paint('Culm','697333',.54,0,'b4b362',3.5,.0004)
    paint('Node','b8ae71',.66)
    paint('Twig','6c752b',.59)
    for i,c in enumerate(('344e22','5b7729','859e32','afbf4e')):
        paint('Leaf%d'%i,c,.62,0,('526327','839634','a9b73b','c3dc61')[i],2.5,0,.095+i*.044)
    paint('Violet','775478',.48,.23,'594263',3,.0005)
    paint('Frit','c6c9be',.45,.15)
    return result