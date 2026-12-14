# FIGDEN Character Creator

A procedural, stylized human builder for Blender. Version 0.1.0 is an experimental release. All geometry is generated locally. No external models, MPFB installation or downloads are required.

## Installation

1. Download FIGDEN-0.1.0.zip or run `python package.py` from the extracted repository. The GitHub source archive itself is not the installer.
2. In Blender, open Edit → Preferences → Add-ons → menu → Install from Disk. Select the installer ZIP and enable FIGDEN Character Creator. It uses Blender's legacy add-on layout.
3. In Object Mode, press N in the 3D Viewport and choose FIGDEN. New character creates a rig at the 3D cursor. Frame the selection with keypad period. Use Material Preview to see shading.

## Editing

Settings are shared by the scene. When switching characters, select the desired rig or a generated part and click Read selected settings. Change the controls and click Update selected to rebuild. New character creates another independent rig. **Updating replaces generated meshes and their material assignments**. Duplicate or save your scene before manual sculpting, UV work or weight painting. Do not update linked duplicates sharing armature data.

| Tab | Workflow |
| --- | --- |
| Character | Choose a starting form and radial resolution. Randomize changes body, face and skin. Reset restores defaults. Save and Load use JSON. Apply loaded settings with Update selected. |
| Body | Set height in metres, build, shoulder and hip width and relative leg length. |
| Face | Adjust eye size and spacing, brow, jaw, nose and mouth. Select Neutral, Smile, Blink or Frown. |
| Skin | Select a color. Adult age increases procedural pore bump strength only. |
| Clothing | Search or filter, toggle garments and accessories, and choose Edit for color, scale and offset. Increase clearance for tight fits. Untick to remove on the next update. |
| Hair | Choose one of Crop, Bob or Bun, then add brows, lashes or beard. Clear the shared search field to see all items. |
| Rigging | Apply Rest, Wave or T Pose to the selected character. Pose Mode permits manual keyframing. Rest resets upper and lower arm rotations only. |
| Export | Select a generated part or rig, choose a format and export. Include the correct suffix. Export uses the last built character. |

The default outfit is a shirt, trousers and shoes. Try a dress with Bob and earrings, or layer a jacket over a shirt. Accessories attach to the head. Size scales a complete asset around its center, including paired parts. Offset uses reference-body metres scaled with height.

## Animation and delivery

The built-in 16-bone rig uses rigid weights by profile ring. To try Rigify, enable Blender's Rigify add-on and create the fitted metarig. Adjust joints and use Rigify's Generate Rig. The generated control rig is independent. Bind a copy of your meshes manually before animating that rig. FIGDEN export targets the built-in rig.

Use 8–12 segments for lighter meshes. FBX and glTF require Blender's respective exporters. OBJ saves static geometry. Separate glTF requires its companion binary. Procedural bump and subsurface effects may require baking for other engines. Keep the .blend as the editable master.

## Scope

The base consists of overlapping mesh parts with simplified anatomy and hands. There is no continuous sculpt topology, skin texture atlas, age morphing, cloth simulation, collision solver, facial animation rig or automatic LOD generation. Extreme proportions, overlapping hair, bends and skirt poses may clip or separate. Inspect garments in motion before use. See [asset authoring](ASSETS.md) and [test coverage](TESTING.md).

## Development

- figden/model.py defines profiles, accessories and bone endpoints.
- figden/build.py assembles meshes by material, sets up shading, armature and poses.
- figden/garment.py binds and refits custom geometry.
- figden/__init__.py handles registration, sidebar, presets and exports.
- previews.py regenerates figden/thumbs.py with Pillow. Blender requires no extra libraries.
- Run `blender -b --factory-startup --python-exit-code 1 -P test.py` from the repository root.

Original code and bundled procedural assets released under GPL-3.0-or-later. See LICENSE. No MPFB code or assets are included.
