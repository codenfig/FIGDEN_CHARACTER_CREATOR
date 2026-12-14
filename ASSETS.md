# Garment authoring

## Reuse a style

In Clothing or Hair, choose the item in Edit and adjust its color, size or position. Save asset writes a version 1 JSON record. Import asset replaces the corresponding slot and enables it. Update selected rebuilds the outfit. Character presets include all slot settings, including embedded custom geometry.

## Fit an external mesh

1. Create a character, apply Rest, choose Read selected settings and work in Object Mode. The default character faces negative Y with Z up.
2. Import a garment with Blender's import menu or model a separate mesh around the body. Match the silhouette and leave a small gap. Apply any modifiers you want captured on a working copy. Use a single material and avoid internal faces.
3. Select the FIGDEN rig. In Clothing choose the separate object under Garment mesh. Choose a Target slot and click Bind aligned mesh to slot. Save asset to keep this binding. Hide the original mesh to avoid doubled surfaces.
4. Update selected. Change height or proportions and update again. Inspect seams and try Wave. To replace the custom slot, repeat the binding or import another custom JSON. Disable the slot to remove it from the generated character.

Binding samples the four closest points on a fixed 16-segment skin, stores inverse-square weights and a displacement, then evaluates those points on the new body. Each vertex inherits the nearest sample's bone. Watch the underarms, inner thighs and loose skirts where the closest body part can be wrong. Positions, polygon indices and the active UV layer are copied. Textures, existing weights, shape keys and modifiers are omitted. Four custom slots are supported. Keep the original file. Use trusted JSON files and modest polygon counts because binding data is stored in scene settings and rig presets.

## Add a native template

Add a unique name and category to ASSETS in model.py. Yield (label, material key, surface data) in geometry when enabled. Use the asset name as material key. Use surface with ascending rows of (x, y, z, X radius, Y radius, bone name). Coordinates are reference metres at height 1.775. Use shared anatomy rows with positive clearance and the same joint bindings as the corresponding body. Close solid parts and leave sleeves open. Add a default color in init if needed. Regenerate previews with Python and Pillow, adjust the expected test count, run Blender tests and rebuild the installer. Include provenance and compatible license terms for contributions.

## Outfit and fabric definitions

OUTFITS in figden/model.py maps each outfit name to the clothing slots it enables. Keep accessories and hair outside these sets. FABRICS in figden/build.py defines Principled shader roughness, sheen, bump strength and noise scale. Register new fabric names in FigItem.fabric as well. Asset JSON includes the fabric name. Records without this field restore Default shading. Applying an outfit preserves custom asset data even when its slot is disabled.

## Hair templates

Add scalp styles to ASSETS with category Hair and to STYLES in figden/model.py. The picker uses STYLES to distinguish scalp hair from independent facial details. Generate additional head-weighted surfaces in hair_detail and keep the item name as the material key. The thumbnail generator uses the default volume and texture. Regenerate previews and check saved asset compatibility and head deformation in test.py.

## UV layout

FIGDEN_UV is a per-mesh map. Ring surfaces use a rear seam, individual cap islands and a dedicated face region on the trunk island. Ribbons use rectangular coordinates. Different materials can reuse the same UV space. This is a procedural starting point, with stretching possible at joints, extremities and poles. Keep resolution and topology unchanged after painting. New native templates should follow surface or ribbon ordering, or add a chart definition in figden/uv.py.

Custom binding stores the active UV layer as one pair per polygon corner in face order. Existing coordinates, including tiling outside zero to one, are preserved. Older custom assets without UV data receive a separate island per face. For coherent fabric patterns unwrap the source before binding.

## Building a local library

Save character or asset JSON in a folder or one level below it. For example, place Top.json and its optional square Top.png together under Summer. Choose the parent folder in Library and refresh. Summer becomes a searchable category. The bundled examples use 192 × 192 PNGs and can be regenerated with `blender -b --factory-startup -P make_gallery.py` from the repository root.

Pick Custom, Custom 2, Custom 3 or Custom 4 before binding or importing a custom asset. Save asset writes the item selected in Edit. Importing it replaces the target binding. Built-in styles keep their original item names. Older characters use the first slot. Disable a garment and update to remove it from the character while retaining its binding.

Adjust Layer clearance to move the garment along its mesh normals by up to 35 mm at reference scale. Check normal direction and test poses. Clearance cannot resolve every intersection or simulate cloth.

## Checking a fitted asset

Use consistent outward normals. Check the garment in rest and bent poses. Suggest layer clearance samples increases of 1, 2, 4, 6, 9, 13, 18, 25 and 35 mm, stopping at the 35 mm total limit or zero intersecting face pairs. Trials use current normals, so rebuilding from a previously offset garment may differ. Dense meshes can slow these tests. Adjust the source mesh and rebind if offsets distort the silhouette.

## Bundled clothing profiles

The eight 0.17.0 garments are original procedural designs. In figden/collection.py, STYLES supplies each fabric and linear RGB color, LOOKS groups garments into outfits and FILTERS controls category visibility. Add new names at the end to preserve saved enum indices. The garments generator receives the current anatomical profiles and worn items. It yields ring meshes with per-vertex bone assignments. Keep the winding and ring order used by model.surface so UV charts can be generated. Rebuild thumbnails with `python3 previews.py` using Pillow and run collection_test.py in Blender.
