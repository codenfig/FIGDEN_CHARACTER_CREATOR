# Compatibility and verification

Blender 4.3.2, Linux, factory startup, background mode. The minimum declared version is 4.2. Blender 4.2 LTS, later releases, macOS and Windows have not been tested.

Automated test.py passed on 4.3.2 with Rigify available.

- Register, create default female, bind the shirt as a custom mesh, change to male at 2 m, smile and rebuild with every asset enabled.
- Validate all 19 mesh objects, bone group coverage and armature modifier targets. Compare evaluated shirt vertices before and after Wave to verify sleeve displacement.
- Save, reset and reload character JSON. Save and import a shirt style.
- Write nonempty OBJ, FBX, GLB and separate glTF files. Blender reported unavailable optional Draco compression. The test uses uncompressed output and does not verify engine round trips.
- Create a fitted metarig and run Rigify Generate Rig. Unregister the add-on.

The tests check data and execution. They do not establish anatomical realism, visual quality of every outfit, animation quality, interactive usability or production readiness. Front projection checks were used during development. Before distribution, test installation, thumbnail display, undo, save/reopen, multiple characters, extreme sliders, poses and reimport into the intended engine on every supported platform.

The installer was also installed into an isolated scripts directory with install.py on Blender 4.3.2. Enabling the installed add-on and creating a character passed.

## 0.2.0 regression coverage

Generated the control rig and automatically bound 19 parts. Verified deform bone targets, unit weight sums, and armature modifiers. Moving hand_ik.R changed skin, shirt, jacket and custom garment vertex positions while leaving shoes stationary. Parsed the resulting GLB and confirmed 19 skinned mesh nodes. Rebuilt the original and checked the animation copy retained its rig assignments. The other three export formats were tested on the original rig only. Animation playback in external engines was not tested.

## 0.2.1 branding

The installation test checks that the enabled add-on and sidebar panel both display FIGDEN Character Studio. The package stays figden for compatibility.

## 0.3.0 live preview

Blender 4.3.2 Linux background tests exercise rest-pose mesh refresh with a custom garment, changing height and switching expressions, cleanup, selection restoration, applying edits to one of two characters and isolated installation. Run the separate undo snapshot check with:

    blender -b --factory-startup --python-exit-code 1 -P undo_test.py

Background tests call the preview methods and execute the operator directly. They do not exercise mouse dragging, dialog placement, keyboard cancellation or automatic UI undo grouping. Check these interactively on macOS. The reported macOS Blender 4.5.16 LTS pass covered 0.2.0 only.

## 0.4.0 geometry and shading

Blender 4.3.2 Linux. The all-assets test now expects 20 skinned meshes including Iris. It checks the iris material, skin variation in the saved preset, defaults for older presets and the garment reference count. A separate comparison with the 0.3.0 installer found all 1,728 reference coordinates unchanged for both default body forms. The default character was rendered with Cycles for visual inspection. Coverage excludes exhaustive combinations of proportions, manual sculpt workflows and macOS testing for this release.

## 0.5.0 hands and feet

The regression suite checks for exactly one of each named digit on both sides, hand and foot group assignments, shoe tip clearance and length changes at minimum, neutral and maximum settings. It also checks neutral defaults for older presets. Shoe tip checks compare longitudinal extent only and cannot rule out side clipping or intersections in motion. Default bare hands and feet were visually inspected using Cycles in Blender 4.3.2 on Linux.

## 0.6.0 finger animation

Blender 4.3.2 Linux. The suite exercises ten independent digit bends on each of the original and bound Rigify armatures. Evaluated vertex changes must be nonempty and confined to the selected digit. It checks return to rest, all 28 finger joints in the exported Rigify GLB skin, and left-hand Rest and Grip rotation keys at frames 1 and 12. Point, Victory and Grip were rendered with Cycles for visual inspection. No external animation player or macOS run was performed for this release.

## 0.7.0 wardrobe

The all-assets scene now contains 24 bound mesh objects. Regression checks cover five outfit combinations, valid generated meshes, thumbnail registration, preservation of glasses and hair, individual asset imports, satin shader roughness and restoration of pre-fabric presets. Weekend, Campus and Trail were rendered in Cycles at rest. The tests do not measure garment collisions in motion or fabric appearance in external renderers.

## 0.8.0 hair

Blender 4.3.2 on Linux. Tests cover six individual scalp choices, generated thumbnail registration, mesh validation, head rotation, removal, import and export of hair settings and defaults for earlier assets. The all-assets stress scene intentionally enables all styles at once and checks 27 bound mesh objects. The normal style picker enables one at a time. Afro, Twin Puffs and Locs were rendered in Cycles. Thumbnail placement in the interactive sidebar, macOS behavior and intersection-free fitting with hats were not verified.

## 0.9.0 UV and image checks

Blender 4.3.2 Linux. The all-assets test checks finite UV coordinates in range and nonzero polygon UV areas on the generated meshes, compares a rebound shirt's UVs with its source, checks TEXCOORD_0 on every Rigify GLB primitive, parses the skin guide SVG and verifies the original rig GLB includes the packed base color image and selected roughness. The separate uv_detail.py script checks native chart corner counts and bounds at 8, 15 and 32 segments. These checks do not measure texel density, artistic distortion, import into external engines or macOS operation.

## 0.10.0 facial animation

Blender 4.3.2, Linux. The suite tests one-sided blinks on both armatures, signed gaze values, return to neutral, independent shape key data, keyed mouth and eye playback, and protection against accidental rebuilds. It parses a Rigify GLB for named morph targets and weight animation channels. The four-second sample was reopened without registering the add-on and evaluated at frames 36 and 56. External engine playback and Blender 4.5 on macOS were not tested for this version.

## 0.11.0 anatomy

Blender 4.3.2, Linux. Run `blender -b --factory-startup --python-exit-code 1 -P sculpt_test.py` for the sculpting regression checks. Both default forms passed at 200, 350 and 550 voxels along height. The 350 samples had 105,038 and 104,074 vertices respectively. Checks cover connectivity, edge manifoldness, mesh validation, independent data and preservation of source UVs and armature modifiers. They do not detect all self-intersections, fused digits or loss of landmarks.

The all-assets stress scene now contains 29 bound meshes. The main suite checks tooth and tongue displacement in AA on the original and Rigify copy and compares shirt clearance at two torso levels across the chest and waist ranges. Neutral, EE and AA were rendered in Cycles. macOS and other Blender versions remain unverified for this release.

## 0.12.0

Blender 4.3.2 on Linux passed test.py and catalog_test.py. Run each with `blender -b --factory-startup --python-exit-code 1 -P catalog_test.py` substituting the script name. Coverage includes four gallery presets, repeat scanning, PNG registration, malformed JSON skipping, category search, four simultaneous bindings, UVs, armature modifiers, clearance, targeted import and legacy single-slot restoration. Run `python3 -m unittest test_package` and `python3 package.py` before install.py. Interactive sidebar layout and macOS Blender 4.5.16 remain unverified for this release.

## 0.13.0

Run `blender -b --factory-startup --python-exit-code 1 -P fit_test.py`. On Blender 4.3.2 Linux a shirt scaled to 95% went from 551 intersecting face pairs to 210 after applying a 35 mm clearance. The regression requires a decrease, verifies that temporary objects and meshes are released, checks the upper limit and runs the check again in Wave at frame 7. This sample measures intersections only. Visual fit, interactive controls and macOS 4.5.16 remain unverified.

## 0.14.0

Blender 4.3.2 Linux passed test.py and rig_test.py. Run `blender -b --factory-startup --python-exit-code 1 -P rig_test.py` from the repository root. It verifies 53 bones after rebuilding, all four target positions, skin and shirt or trouser movement, reset, shoe deformation on both sides, pose-mode hand and facial keying, body action creation and return to Object Mode. The main regression checks bound Rigify copies, normalized weights, hand movement, facial animation, garment anchors and export. Interactive control picking, external animation playback, Blender 4.2 and macOS 4.5.16 remain unverified for this release.

## 0.15.0

On Blender 4.3.2 Linux, run `blender -b --factory-startup --python-exit-code 1 -P switch_test.py`. This test poses all four limbs with direct rotations, matches IK, offsets each target and pole, then matches FK. It checks joint and endpoint drift below 0.0001 Blender units and absolute hand or foot quaternion dot products above 0.99999. Both switch directions passed for both sides. rig_test.py also passed with the 57-bone armature. These checks cover individual poses. Animation interpolation, extreme twist, GUI interaction and macOS 4.5.16 are unverified.

## 0.16.0

Use Blender 4.3.2 Linux with `blender -b --factory-startup --python-exit-code 1 -P density_test.py`. At 16 segments the three skin meshes measured 7,790, 31,600 and 126,400 polygons. The high mesh had 126,454 vertices. Tests passed for UV presence, mesh validity, normalized native weights, 1,728 garment anchors, legacy density fallback, restoration of Simplify settings and exported glTF skin indices and weights.

Run foot_test.py the same way. Both sides passed all four foot moves with skin and shoe deformation, independent opposite feet, toe position checks, rollback of an unreachable ankle and keyed shoe playback at frames 1 and 12. These checks do not evaluate floor contact, GUI usability or visual realism. macOS 4.5.16 and Blender 4.2 remain unverified for this version.

## 0.17.0

On Blender 4.3.2 Linux, `blender -b --factory-startup --python-exit-code 1 -P collection_test.py` passed for eight new garment records, category membership, refreshing an older wardrobe, thumbnail registration, saved fabric settings, high-poly characters in five outfits, UV layers, mesh validity, armature targets and normalized weights. The five Cycles previews were inspected together. Surface checks reported intersecting faces in every outfit on the test shapes. Check the final pose and adjust clearance or the source geometry as needed. No guarantee of collision-free animation. Interactive macOS 4.5.16 remains unverified.

## 0.18.0

Blender 4.3.2 Linux measured 9,774, 39,536 and 158,144 skin faces at the default segment count. density_test.py passed for weights, UVs and exported geometry. Native pose, sculpt-copy and clearance tests passed. The revised sleeve shape made a 9 mm trial preferable in the undersized shirt example. The clearance test now explicitly sets 35 mm when testing the upper limit. The preview generator stages the complete thumbnail module before replacing it, so concurrent imports cannot read a partial file.

Run studio_demo.py in a fresh background session to generate, save, reopen and render a 57-bone example. The portrait was inspected against the prior version with the same view. Close-up visual quality is subjective. Recheck custom skin maps and layered clothing. macOS Blender 4.5.16 and interactive sidebar use are unverified for this version.

## 0.19.0

Run `blender -b --factory-startup --python-exit-code 1 -P portrait_test.py` from the repository root. Blender 4.3.2 Linux passed the new portrait test for legacy setting defaults, facial proportions, core UV bounds, 2048 × 2048 image packing and shader assignment. Five skin expression keys moved facial vertices and returned to neutral independently on native and Rigify characters. The checks exclude interactive macOS use, cinematic realism, hair simulation and arbitrary combinations of extreme poses.
