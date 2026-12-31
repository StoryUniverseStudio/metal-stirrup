# Metal stirrup: notes for AI agents

An adjustable forged stirrup. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Metal stirrup.blend` | The adjustable model. The node group is called `Metal stirrup` |
| `asset.json` | The version, and what it's built from: [Metal bar](https://github.com/StoryUniverseStudio/metal-bar) and [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet). [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Metal stirrup.blend", link=False) as (src, dst):
    dst.node_groups = ["Metal stirrup"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Metal stirrup", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Width": 0.12, "Shoulder": 0.6, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** in the middle of the footplate's underside. The stirrup stands along Z, and its arms are spread along X.
- **The strap goes through the eye along Y,** with its width along X. For the default sizes, the top bar of the eye is at Z = 0.1503.
- **Overlapping closed pieces** in one mesh: the arch, the eye and the footplate.
- **Background** has no slot in the footplate.
- **Materials:** one slot, set through the **Metal** socket.
- **Attributes:** `wear` and `cavity`, on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.
- **The parts inside are linked, not copied.** `Metal stirrup.blend` links to [Metal bar](https://github.com/StoryUniverseStudio/metal-bar) and [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet), so keep their folders beside this one. A file that appends it gets the same links.

## Change it

The script is `metal-stirrup/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
