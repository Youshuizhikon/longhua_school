"""Nonpersistent visibility test on the current layer, via the M01 MCP runner."""
import bpy
from site_common import OUT,json
layer=bpy.context.view_layer
assert bpy.context.scene.get('M01')=='B | SAT01_single'
def descend(parent):
    for child in parent.children:
        yield child
        yield from descend(child)
def visible():
    layer.update()
    return {o.name for o in layer.objects if o.type=='MESH' and o.visible_get(view_layer=layer)}
start=visible()
result={}
for c in list(descend(layer.layer_collection)):
    if not (c.name.startswith('SITE_') or c.name=='00_SITE_ESTIMATED'): continue
    old=c.hide_viewport
    names={o.name for o in c.collection.all_objects}
    assert not old and start & names,c.name
    try:
        c.hide_viewport=True
        remain=visible()
        assert remain==start-names,(c.name,remain^(start-names))
        for k in remain:
            o=layer.objects[k]
            assert o.data and all(m.material for m in o.material_slots),k
            assert not o.parent or o.parent.name not in names,k
            assert not o.modifiers and not o.constraints,k
        result[c.name]=dict(hidden=sorted(start-remain),remaining=len(remain))
    finally:
        c.hide_viewport=old
        assert start==visible()
assert len(result)==9
(OUT/'single/blender/zones.json').write_text(json.dumps(result,indent=2),'utf8')
print(len(result),'collections restored',len(start),'visible mesh objects')