# FIGDEN Character Studio

A procedural, stylized human builder for Blender. Version 0.5.0 is an experimental release. All geometry is generated locally. No external models, MPFB installation or downloads are required.

## Installation

Running `python3 package.py` verifies and replaces the current installer, then removes older versioned FIGDEN installer ZIPs in the repository root. Move any old releases you want to archive outside that directory before building.

1. Download figden_character_studio_v0.5.0.zip or run `python package.py` from the extracted repository. The GitHub source archive itself is not the installer.
2. In Blender, open Edit → Preferences → Add-ons → menu → Install from Disk. Select the installer ZIP and enable FIGDEN Character Studio. It uses Blender's legacy add-on layout.
3. In Object Mode, press N in the 3D Viewport and choose FIGDEN. New character creates a rig at the 3D cursor. Frame the selection with keypad period. Use Material Preview to see shading.

## Editing

### Live body and face preview

Select an original character or one of its meshes in Object Mode. Choose **Live body and face preview** in the FIGDEN sidebar. The dialog starts from the selected rig’s saved settings. Apply pending wardrobe changes first with Update selected. Adjust height, physique, face and expression. Temporary geometry shows the rest pose while editing. Escape cancels. OK rebuilds the original and restores its current pose. Save manual mesh edits separately before confirming. The animation copy remains independent. Large custom garments may slow down preview refresh.

### Sidebar controls

Settings are shared by the scene. When switching characters, select the desired rig or a generated part and click Read selected settings. Change the controls and click Update selected to rebuild. New character creates another independent rig. **Updating replaces generated meshes and their material assignments**. Duplicate or save your scene before manual sculpting, UV work or weight painting. Do not update linked duplicates sharing armature data.

| Tab | Workflow |
| --- | --- |
| Character | Choose a starting form and radial resolution. Randomize changes body, face and skin. Reset restores defaults. Save and Load use JSON. Apply loaded settings with Update selected. |
| Body | Set height, build, shoulder and hip width, relative leg length, finger spread, finger curl and foot length. |
| Face | Set iris color. Adjust eye size and spacing, brow, jaw, nose and mouth. Select Neutral, Smile, Blink or Frown. |
| Skin | Select a color and adjust procedural skin variation in Material Preview. Adult age increases procedural pore bump strength only. |
| Clothing | Search or filter, toggle garments and accessories, and choose Edit for color, scale and offset. Increase clearance for tight fits. Untick to remove on the next update. |
| Hair | Choose one of Crop, Bob or Bun, then add brows, lashes or beard. Clear the shared search field to see all items. |
| Rigging | Apply Rest, Wave or T Pose to the selected character. Pose Mode permits manual keyframing. Rest resets upper and lower arm rotations only. |
| Export | Select a generated part or rig, choose a format and export. Include the correct suffix. Export uses the last built character. |

The default outfit is a shirt, trousers and shoes. Try a dress with Bob and earrings, or layer a jacket over a shirt. Accessories attach to the head. Size scales a complete asset around its center, including paired parts. Offset uses reference-body metres scaled with height.

## Animation and delivery

The built-in 16-bone rig blends weights across elbows, wrists, knees and ankles. For a control rig, enable Rigify and select the original in Object Mode. In Rigging choose **Create bound Rigify copy**. An independent mesh copy appears 1.5 scene units along world X for unparented characters. Select the new rig in Pose Mode and animate its controls. The copy starts from rest and does not inherit animation or future edits. Repeating this command creates another copy in the same position. The separate metarig button is for advanced manual fitting only.

Return to Object Mode and select the control rig or one of its bound meshes to export the copy. The original is still editable using Update selected. Materials are shared until the original is rebuilt. Finish fitting before animating. Blended weights reduce joint discontinuities but do not prevent intersections. Custom bones or modified group names are unsupported.

Use 8–12 segments for lighter meshes. FBX and glTF require Blender's respective exporters. OBJ saves static geometry. Separate glTF requires its companion binary. Procedural bump and subsurface effects may require baking for other engines. Keep the .blend as the editable master.

## Scope

The base consists of overlapping mesh parts with simplified anatomy and hands. The torso, neck and head share one surface. Limbs, ears, eyes and lips remain separate. There is no complete full-body sculpt topology, skin texture atlas, age morphing, cloth simulation, collision solver, facial animation rig or automatic LOD generation. Extreme proportions, overlapping hair, bends and skirt poses may clip or separate. Inspect garments in motion before use. See [asset authoring](ASSETS.md) and [test coverage](TESTING.md).

## Development

- figden/model.py defines profiles, accessories and bone endpoints.
- figden/build.py assembles meshes by material, sets up shading, armature and poses.
- figden/garment.py binds and refits custom geometry.
- figden/__init__.py handles registration, sidebar, presets and exports.
- previews.py regenerates figden/thumbs.py with Pillow. Blender requires no extra libraries.
- Run `blender -b --factory-startup --python-exit-code 1 -P test.py` from the repository root.

Original code and bundled procedural assets released under GPL-3.0-or-later. See LICENSE. No MPFB code or assets are included.

## Version 0.5.0

A continuous torso, neck and head surface carries cheek contours, eye sockets and a shaped nose. Curved brows, eyelash strips and lip surfaces follow facial settings. The wardrobe now has folded hems, raised necklines and tapered sleeve tops. The skin shader combines procedural pigment variation with fine bump. Base color exports can differ from Blender's procedural shading.

After upgrading, select an original rig, read its settings and update to regenerate the new geometry. Save a backup before updating. Old garment bindings retain their reference positions but may need clearance adjustments around the new head. Older JSON presets receive brown irises and default skin variation. Recreate Rigify copies to pick up geometry changes.

For a reproducible portrait, run the following command in the repository root. Use a fresh background session because the script clears its scene.

    blender -b --factory-startup -P portrait.py -- studio

This writes studio.png with Cycles and the default character.

## Version 0.5.0

The arm continues through the wrist to the palm, and the leg continues through the ankle to the foot. Each side has four fingers, a thumb and five toes. Use Body or Live body and face preview to adjust Finger Spread, Finger Curl and Foot Length. Foot length changes the bundled shoes too. Untick Shoes in Clothing and update to see the toes. Older presets start at zero for the three new controls.

Finger curl is a modeling adjustment. The fingers move together with the hand bone, and toes follow the foot bone. Digits are separate intersecting surfaces. The original reference geometry is retained for garment binding. Inspect custom gloves and footwear manually after editing the extremities.
