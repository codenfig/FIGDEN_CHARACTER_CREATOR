# FIGDEN Character Studio

A procedural, stylized human builder for Blender. Version 0.19.0 is an experimental release. All geometry is generated locally. No external models, MPFB installation or downloads are required.

## Installation

Running `python3 package.py` verifies and replaces the current installer, then removes older versioned FIGDEN installer ZIPs in the repository root. Move any old releases you want to archive outside that directory before building.

1. Download figden_character_studio_v0.19.0.zip or run `python package.py` from the extracted repository. The GitHub source archive itself is not the installer.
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
| Body | Set height, build, shoulder, chest, waist and hip proportions, relative leg length, finger spread, finger curl and foot length. |
| Face | Set iris color. Adjust eye size and spacing, brow, jaw, nose and mouth. Select Neutral, Smile, Blink or Frown. |
| Skin | Select a color and adjust procedural skin variation in Material Preview. Adult age increases procedural pore bump strength only. |
| Clothing | Search or filter, toggle garments and accessories, and choose Edit for color, scale and offset. Increase clearance for tight fits. Untick to remove on the next update. |
| Hair | Choose Crop, Bob, Bun, Afro, Twin Puffs or Locs, then add brows, lashes or beard. Clear the shared search field to see all items. |
| Rigging | Apply Rest, Wave or T Pose to the selected character. Pose Mode permits manual keyframing. Rest resets upper and lower arm rotations only. |
| Export | Select a generated part or rig, choose a format and export. Include the correct suffix. Export uses the last built character. |

The default outfit is a shirt, trousers and shoes. Try a dress with Bob and earrings, or layer a jacket over a shirt. Accessories attach to the head. Size scales a complete asset around its center, including paired parts. Offset uses reference-body metres scaled with height.

## Animation and delivery

The built-in 57-bone rig blends weights across elbows, wrists, knees and ankles. For a control rig, enable Rigify and select the original in Object Mode. In Rigging choose **Create bound Rigify copy**. An independent mesh copy appears 1.5 scene units along world X for unparented characters. Select the new rig in Pose Mode and animate its controls. The copy starts from rest and does not inherit animation or future edits. Repeating this command creates another copy in the same position. The separate metarig button is for advanced manual fitting only.

Return to Object Mode and select the control rig or one of its bound meshes to export the copy. The original is still editable using Update selected. Materials are shared until the original is rebuilt. Finish fitting before animating. Blended weights reduce joint discontinuities but do not prevent intersections. Custom bones or modified group names are unsupported.

Use 8–12 segments for lighter meshes. FBX and glTF require Blender's respective exporters. OBJ saves static geometry. Separate glTF requires its companion binary. Procedural bump and subsurface effects may require baking for other engines. Keep the .blend as the editable master.

## Scope

The base consists of overlapping mesh parts with simplified anatomy and hands. The torso, neck and head share one surface. Limbs, ears, eyes and lips remain separate. There is no continuous full-body animation topology, age morphing, cloth simulation, collision solver, skeletal jaw rig or automatic LOD generation. Extreme proportions, overlapping hair, bends and skirt poses may clip or separate. Inspect garments in motion before use. See [asset authoring](ASSETS.md) and [test coverage](TESTING.md).

## Development

- figden/model.py defines profiles, accessories and bone endpoints.
- figden/build.py assembles meshes by material, sets up shading, armature and poses.
- figden/garment.py binds and refits custom geometry.
- figden/__init__.py handles registration, sidebar, presets and exports.
- previews.py regenerates figden/thumbs.py with Pillow. Blender requires no extra libraries.
- Run `blender -b --factory-startup --python-exit-code 1 -P test.py` from the repository root.

Original code and bundled procedural assets released under GPL-3.0-or-later. See LICENSE. No MPFB code or assets are included.

## Version 0.4.0

A continuous torso, neck and head surface carries cheek contours, eye sockets and a shaped nose. Curved brows, eyelash strips and lip surfaces follow facial settings. The wardrobe now has folded hems, raised necklines and tapered sleeve tops. The skin shader combines procedural pigment variation with fine bump. Base color exports can differ from Blender's procedural shading.

After upgrading, select an original rig, read its settings and update to regenerate the new geometry. Save a backup before updating. Old garment bindings retain their reference positions but may need clearance adjustments around the new head. Older JSON presets receive brown irises and default skin variation. Recreate Rigify copies to pick up geometry changes.

For a reproducible portrait, run the following command in the repository root. Use a fresh background session because the script clears its scene.

    blender -b --factory-startup -P portrait.py -- studio

This writes studio.png with Cycles and the default character.

## Version 0.5.0

The arm continues through the wrist to the palm, and the leg continues through the ankle to the foot. Each side has four fingers, a thumb and five toes. Use Body or Live body and face preview to adjust Finger Spread, Finger Curl and Foot Length. Foot length changes the bundled shoes too. Untick Shoes in Clothing and update to see the toes. Older presets start at zero for the three new controls.

Finger curl is a modeling adjustment. Toes follow the foot bone. Digits are separate intersecting surfaces. The original reference geometry is retained for garment binding. Inspect custom gloves and footwear manually after editing the extremities.

## Version 0.6.0 • Finger animation

Select the original rig or a FIGDEN animation copy in Object Mode. Open Rigging → Hand poses. Choose Left, Right or Both, then Rest, Relaxed, Grip, Point, Victory or Custom. Custom sets the amount of bend for each digit. Apply hand pose changes the current pose without adding keys. Apply and key hand pose records rotation keys on all finger joints of the chosen hand or hands at the current frame. Existing finger rotation keys on that frame may be replaced.

For a simple grip animation, key Rest at frame 1 and Grip at frame 12. Scrub between frames. Hand Rest clears finger rotations only. The Body tab's Finger Curl slider adjusts the underlying mesh and rest shape. Extreme values combined with a grip can cause clipping.

The original armature has 28 finger bones in addition to its 21 main bones, four non-deforming IK targets and four poles. Each thumb has two joints and each other finger has three. In Pose Mode, edit individual bones such as finger_index.02.L. The bound Rigify copy adds a FIGDEN Fingers collection with DEF- prefixed forward kinematics bones. Regenerating the Rigify rig separately can remove these additions.

For old files, save a backup, select the original, choose Read selected settings and Update selected. Recreate the animation copy to add finger bones. This does not transfer animation from old copies. Custom gloves still use the older garment reference and may need manual finger weights.

## Version 0.7.0 • Wardrobe

Open Clothing, choose an outfit and click Select outfit. Click Update selected to rebuild the original, or New character to create another character. Outfit selection replaces clothing toggles, including Custom, while keeping stored geometry, colors, material choices, hair and accessories. Re-enable Custom to wear it again. Choose an item under Edit and select a fabric. Inspect the result in Material Preview.

| Outfit | Pieces |
| --- | --- |
| Everyday | Shirt, trousers, shoes |
| Weekend | Hoodie, shorts, shoes |
| Campus | Shirt, pleated skirt, boots |
| Trail | Jacket, trousers, boots |
| Evening | Dress, shoes |

The folded hood, drawstrings, raised zipper seam and pocket are decorative. The skirt follows the pelvis and can intersect legs during strides. Use the clearance slider to adjust fit. Cotton, Denim, Satin and Leather change roughness, sheen and procedural surface grain. Exporters may omit procedural detail. The material controls do not simulate cloth.

Run `blender -b --factory-startup -P wardrobe.py` from this repository for a Cycles preview of Weekend, Campus and Trail. Use a fresh background session because this script clears its scene.

## Version 0.8.0 • Hair

Select the original character in Object Mode. Click Read selected settings, then open Hair. Click a style name below its thumbnail. This selects the style for editing and replaces other scalp styles while keeping brows, lashes, beard, clothing and accessories. Remove hairstyle clears only the scalp. Press Update selected to rebuild, or New character to create another character.

Volume adjusts the crown, puff size or hanging lock length. Texture adjusts the material roughness and bump and also alters surface relief on Afro and Twin Puffs and the shape of Locs. Use Material Preview for shading. Save asset and Import asset transfer these values and the color, size and position. Older records default to 0.5 volume and 0.6 texture.

Hair is stylized mesh geometry bound to the head. Locks do not simulate gravity or collide with shoulders. Bulky hair can intersect hats, particularly at high volume. Reduce the volume or remove the hat. Recreate older Rigify copies after changing hairstyles.

Run `blender -b --factory-startup -P hairstyles.py` from the project root to render the new styles in Cycles. Run this in a fresh background session since the script clears the scene.

## Version 0.9.0 • UVs and skin painting

1. Select the original rig in Object Mode and read its settings. For a character from an earlier release, back up manual edits and click Update selected to generate UVs.
2. In Skin, set the color and variation. Choose 1024 or 2048, click Generate packed skin image, then Update selected. This makes a new packed image in Blender. Save the .blend to retain it. Each generation creates a separate image to preserve previous paint work.
3. In Texture Paint or the Image Editor, edit the chosen image. Export skin UV guide writes a 2048 × 2048 transparent SVG template for the current skin. Keep its guide lines on a separate layer and hide them before saving your color map.
4. To use another map, open it in the Image Editor, choose it under Skin → Image and click Update selected. Use procedural color clears the selection. Apply with Update selected. Image color overrides procedural color and variation. Age still contributes pore bump. Roughness controls surface reflections.
5. Export GLB to include the active base color image. The procedural bump and subsurface effect may look different outside Blender.

Presets reference the Blender image by name. They do not embed image pixels in JSON. In another file load a matching image or clear the field before rebuilding. Use a FIGDEN-specific layout. Unrelated human texture atlases will not align.

Run `blender -b --factory-startup -P skincheck.py` in a fresh process to generate skin.png, skin.svg and a Cycles portrait (skincheck.png). This clears the startup scene and replaces these sample outputs in the current directory.

## Version 0.10.0 • Facial animation

1. Finish modeling and dressing the character. To upgrade a pre-0.10 character, back up your file, read its settings and use Update selected. Generate a fresh Rigify copy if needed.
2. Select the original rig, a bound copy or a generated mesh in Object Mode. Open FIGDEN → Face → Facial animation. The separate Expression setting above the animation box sets the initial face when building.
3. At frame 1 choose Neutral and click Apply and key expression. At frame 12 key Blink, then key Neutral at frame 15. Scrub through the timeline. Apply expression alone changes the current pose without inserting keys.
4. Use Custom to blend left and right blinks, shared gaze, brow lift, mouth opening, smile, frown, pucker and stretch. AA, EE, OH, OO and MBP are approximate mouth poses for manual speech timing. They do not analyze audio.
5. Save animation in the .blend file. Character JSON saves modeling settings only. Each keyed pose writes every available facial channel and can replace keys at the current frame. Rebuilds are blocked on originals with shape key animation, drivers or NLA tracks. Use New character for a separate model. A new Rigify copy has independent shape keys and does not inherit facial animation curves.

The face uses surface morphs. Version 0.11 adds visible teeth and tongue surfaces. There is no fully modeled oral cavity. The blink is a stylized eye closure. Brow and eyelash controls depend on those assets being enabled. Extreme combinations can overlap. GLB animation clips can be split by mesh depending on the exporter and playback application.

To recreate the examples, run these commands from the repository root in fresh background processes. Both scripts clear their startup scene and write to the current directory.

    blender -b --factory-startup -P expressions.py
    blender -b --factory-startup -P face_demo.py

Open FIGDEN_Face_Demo.blend and press Space to play the 96-frame example. The included Blender mesh animation plays without installing the add-on.

## Version 0.11.0 • Anatomy and sculpting

- Body → Chest and Waist change the underlying torso profiles used for skin and fitted clothing. Update selected to apply your changes.
- Face → Iris size and Pupil size adjust the eyes. The iris has a dark outer border and paired highlights. The facial morphs now move upper and lower tooth surfaces and a tongue. Try EE and AA under Facial animation. The mouth is designed for frontal views. The teeth and tongue are stylized surface patches with no internal jaw, gums or individual tongue controls.
- Character → Create sculpt copy creates a separate, unrigged skin from the selected original at rest. The result appears 1.5 scene units to the right on world X. Select it and enter Sculpt Mode. Repeated copies share that offset, so move each copy aside before making another.

Sculpting uses Blender voxel remeshing. Start at 350 voxels along the character height. Lower values run faster and can fuse fingers and toes or soften facial features. Higher values require more memory. The operator checks for a single connected surface with two faces per edge and rejects failed copies. It leaves the source character intact. The copy includes only the skin mesh. It has no eyes, hair, clothing, separate mouth surfaces, rig, materials, UVs, animation or live parameter controls. Retopologize and bind separately for animation. This tool does not replace the editable character.

To reproduce the facial comparison in a new background session, run `blender -b --factory-startup -P anatomy.py`. The script clears its startup scene and writes anatomy.png.

## Version 0.12.0 • Local library

Open FIGDEN → Library, leave the folder blank and click **Refresh library**. Choose Amani, Baraka, Juma or Neema, then use **New character** or **Update selected** in Character. Loading a character replaces the current panel settings. Save any edits first.

Select your own folder and refresh to browse local JSON presets. Search matches filenames and category folders. Filter by type and use the page control for more than eight results. Refresh after changing files. A matching PNG supplies the preview. See ASSETS.md for garment slots and fitting.

## Version 0.13.0 • Checking clothing fit

Select the original FIGDEN character and open Clothing. Click **Check outfit intersections** to count intersecting polygon pairs between skin and garments and between garments in the current pose. The last report is a snapshot. Run it again after moving the character or changing frames.

Choose a garment under **Edit** and click **Suggest layer clearance**. First use **Read selected settings** to discard pending edits or **Update selected** to apply them. The tool tests increased clearances on a temporary copy and sets the slider only if a trial reduces the total pair count for that garment. Review the slider, click **Update selected**, then check again. Use this before creating a Rigify copy.

A lower count can still leave visible clipping. Look at the silhouette and seams before accepting a large gap. The test counts surface crossings, so touching faces can count and fully enclosed geometry can go undetected. Accessories, hair and self-intersections are excluded. It does not simulate fabric.

## Version 0.14.0 • Full-body posing

1. Save a backup before changing an older rig. In Object Mode select an original character, **Read selected settings**, then **Update selected** to add new bones. For animated characters create a separate new character to avoid changing the rest skeleton. Recreate older Rigify copies separately.
2. Choose **Rigging → Pose full rig**. The armature displays in front of the character. Use R to rotate the pelvis, spine, chest, neck, head, shoulders, limbs, fingers and toe bones. Use G on the pelvis to move the hips.
3. Each hand and foot has an independent inverse kinematics (IK) slider. Start at rest. Set the desired influence to 1, select the matching target bone such as target_hand.L and press G to move it. Rotate the hand or foot separately for orientation. Targets stay in armature space and chains do not stretch. Set influence to 0 for direct joint rotation or arm presets. Moving the slider directly does not snap targets. Use Match IK to preserve an existing bend.
4. Use **Key body and IK** to record all native bone transforms, including fingers and IK influences, on the current frame. Move to another frame and repeat. **Reset body and IK** resets transforms and influence without deleting keys. Facial expressions use separate shape keys. Apply and key them in the same sidebar. Save the .blend for animation.
5. Choose **Return to Object Mode** before rebuilding or exporting. For advanced foot controls use **Create bound Rigify copy** with Rigify enabled. Use Rigify’s own body keying tools on that copy. The FIGDEN pose panel also supports its finger and expression presets. Avoid regenerating the copy from its metarig as that can remove the added fingers.

Toe bones bend the forefoot and footwear together. This version also refines the waist, palm, arch, chin and lip contours while preserving garment anchor counts. Skin uses adjusted subsurface scattering, eyes have a glossy coat and hair has anisotropic highlights. The procedural character remains stylized.

## Version 0.15.0 • Native elbow and knee controls

Select a newly generated FIGDEN character and open **Rigging → Pose full rig**. Each limb has two matching buttons beneath its target slider.

1. Pose the arm or leg by rotating its bones with IK influence at zero. Leave a small bend so Blender can determine the bend direction.
2. Click **Match IK** for that limb. FIGDEN places the target at the wrist or ankle, aligns the pole to the bend and enables IK. Select the target and press G to move the extremity. Move elbow_pole.L or elbow_pole.R to direct the elbows. Move knee_pole.L or knee_pole.R to direct the knees.
3. Click **Match FK** to transfer the evaluated pose to the two joint rotations and turn off IK. Rotate the bones directly again.
4. Use **Key body and IK** to record the switch, including pole transforms. The matching buttons alone do not insert keys. Check the interpolation between frames.

Matching operates on the current frame of the original rig. Extreme twists, nonuniform scaling or extra constraints can change the result. Keep older animated rigs backed up before updating because adding pole constraints can change existing IK animation. For an older unanimated original use Read selected settings followed by Update selected.

## Version 0.16.0 • High-poly characters and foot posing

**Character → Body mesh** controls the generated skin, including the head, hands and feet. New characters and all four starter presets use High. Choose the level before clicking New character or Update selected. For a previously saved original, first read its settings, choose High and update. Older JSON presets load at Standard to preserve their original topology. Recreate any Rigify copy after changing density. Save a backup before updating edited meshes.

| Body mesh | Default skin faces | Use |
| --- | ---: | --- |
| Standard | 9,774 | Fast modeling and animation tests |
| Medium | 39,536 | General posing |
| High | 158,144 | Close shots and detailed sculpting |

Counts use 16 ring segments. High bakes two Catmull-Clark subdivision levels into the body before armature deformation. Edit Mode and exports contain the dense mesh. The modal preview uses the lighter base geometry. Separate facial animation meshes, clothes and hair keep their own resolution. Subdivision smooths the existing forms and does not add anatomical features. Recheck clothing at seams and joints after changing density. Dense meshes take more memory and make fitting, rig generation and export slower.

### Native foot controls

Choose Rigging → Pose full rig → Foot posing. Pick a side, move and step angle. **Apply angle to current pose** adds the angle each time and engages leg IK. Heel lift pivots at the ball of the foot with the toes held in place. Toe lift rocks back on the heel. Toe pivot turns about the toe tip. Bank rolls across a side of the sole, mirrored for the right foot. These are geometric pivots without floor or shoe collision detection. If the leg cannot reach the new position, the previous pose is restored. Use **Key body and IK** to record the result.

## Version 0.17.0 • Eight new garments

Open Clothing. If an older scene shows **Refresh wardrobe**, use it to add missing items without resetting existing settings. Choose an outfit, click **Select outfit**, then **Update selected** on the original character or **New character**. To mix pieces, filter by Tops, Outerwear, Bottoms, Dresses and skirts or Footwear and toggle individual thumbnails. The scarf is under Outerwear. All and Clothing also show the custom slots.

| Outfit | Pieces |
| --- | --- |
| Autumn | Turtleneck, Flared Jeans, Shoes |
| Expedition | Puffer Vest, Shirt, Cargo Pants, Boots |
| Promenade | Trench Coat, Scarf, Trousers, Boots |
| Garden | Tunic, Flared Jeans, Shoes |
| Gallery | Turtleneck, Maxi Skirt, Shoes |

Cargo cuffs tuck into Boots automatically. Edit lets you change the color, fabric, size, offset and clearance for each piece. Inspect shoulders, waist, cuffs and footwear in your intended poses with Check outfit intersections. The long skirt and lower coat follow the pelvis and can intersect the legs during strides. The scarf follows the chest. These are weighted mesh garments without cloth dynamics.

Render the five looks in order with `blender -b --factory-startup --python-exit-code 1 -P collection_demo.py` from the repository root. Use a fresh background session because the script clears its scene.

## Version 0.18.0 • Portrait detail

The head now uses a curved profile through the chin, jaw and cranium. The face adds shaped upper and lower lids, curved irises and pupils, inset ear folds, tapered brows and a contoured lip seam. The Crop style uses 84 swept hair locks. Basic shirt, jacket and hoodie sleeves have rounded shoulder caps. Choose Character → Body mesh → High, then create a character. Use Material Preview or Rendered mode to see the shading.

To reproduce the studio portrait, run `blender -b --factory-startup --python-exit-code 1 -P studio_demo.py` from the repository root in a fresh process. This demo clears the starting scene and writes FIGDEN_Realism_Study.blend and FIGDEN_Study.png in the working directory. Back up previous demo files first. The saved scene opens in portrait camera view. Press Numpad 0 to leave the camera and Shift Alt Z to toggle overlays if needed.

Existing .blend characters retain their old geometry until rebuilt. Save a separate copy first, especially if you have custom textures, animation or hand-edited geometry. Create a new character from your saved settings to compare. Regenerate the UV guide and check any painted skin textures because the eyelids and ear patches change the UV layout. The face uses separate overlapping surfaces. Check close shots at extreme gaze, mouth and blink settings. Hair is stylized mesh geometry.

## Version 0.19.0 • Expression and surface detail

- **Body** has added contours at the clavicles, sternum, upper back, upper arms, wrists, elbows, kneecaps and calves. These refinements preserve the existing rig and garment anchors. Check fitted sleeves and tight trousers after rebuilding.
- **Face** has Bridge, Cheekbones and Chin sliders. Use Update selected to rebuild an unanimated original. Under Facial animation, choose Custom and try Cheek Puff. Smile, Frown, JawOpen, BrowUp and CheekPuff now deform the skin itself. Key expressions separately from body poses. Dense skin morphs increase memory use and animated export size.
- **Skin** offers packed 1024 and 2048 color images. Generate one on a newly built character, then click Update selected. Pigment detail includes cheek warmth, eye shading and freckling controlled by Skin variation. Save the .blend to retain images. For older scenes generate a fresh character from the saved settings first to get the correct UV bounds.
- **Hair** includes 420 tapered mesh strands on the Crop hairstyle. Its texture and volume controls affect the sweep and surface detail. Strands follow the head and have no independent dynamics.

The studio example uses a custom face, packed 2K skin and a partial smile. Use the camera view for the portrait. To inspect the rig, leave camera view and enable overlays. These are original stylized meshes. Individual skin patches, hair and facial details can intersect, particularly with extreme morph combinations. The mesh is not a scanned human or a continuous anatomical retopology.
