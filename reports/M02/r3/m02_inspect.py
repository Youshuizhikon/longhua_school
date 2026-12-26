import bpy
s=bpy.context.scene
print(bpy.app.version,bpy.data.filepath,bpy.data.is_dirty,len(bpy.data.objects),s.get('M01'),s.get('M02'),[a.name for a in bpy.data.scenes],[(c.name,len(c.all_objects)) for c in s.collection.children],s.render.engine,bpy.context.mode)
print('scene camera',s.camera.name,'view layers',list(s.view_layers.keys()),'world',[(n.name,n.type) for n in s.world.node_tree.nodes])
print('status',s.frame_current,s.render.resolution_x,s.render.resolution_y,[(o.name,tuple(round(t,2) for t in o.location),len(o.data.vertices) if o.type=='MESH' else 0) for o in s.objects if not 'Pool' in o.name])
