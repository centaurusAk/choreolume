# Threshold-Dolly Cinematic Production Recipe (`S01` & `S01_roomB`)

**Capability Classification:** **Promising and demonstrated in two examples (`S01_v1` and `S01_roomB_v1`), not universally reliable.**  
Do not assume universal transfer across arbitrary spatial layouts or camera axes without running a fresh 1-take verification on the new room's start frame and checking desktop (`16:9`) and portrait (`9:16`) crops before committing batch budget.

---

## 1. Reference-Frame (`1280×720`, `16:9`) Requirements

Construct or select a rectilinear (`26–35mm` equivalent) opening still from just outside an interior doorway looking level along the centerline, containing all four anchors:

1. **Foreground Threshold Gate:** Near left and right **doorjambs** (plus door thickness/reveal cues) and a visible **threshold sill** spanning the lower frame edge (`~0–14%` from bottom).
2. **Centered Hero Subject Beyond Threshold:** An unobstructed **hero object** resting on a grounded horizontal support surface (`workbench` / `table`), aligned near the horizontal centerline (`x` well within the central `31.6%` width = `405 px` of `1280 px`) so a centered `9:16` portrait slice retains the entire object silhouette and supporting surface.
3. **Rear Wall Landmark:** One unmistakable architectural element (`timber shelving`, `arched plaster niche`, framed art/alkove) behind or slightly offset from the hero object so relative scale change reads clearly during the dolly.
4. **Visible Directional Daylight Source:** One physical window inside the room (`multi-pane window` / `steel studio window`) clearly visible within the doorway opening to motivate shadow direction, highlight wrap, and exposure separation between shaded outer vestibule and lit interior.

---

## 2. Foreground / Background Parallax, Camera & Lighting Constraints

- **Camera Path (Fixed Focal Length, Not Zoom):** Stand outside the room at `t = 0.00s` with jambs and sill visibly framing the table; travel straight ahead at a **fixed focal length** (`zoom_in` telephoto scaling is rejected because foreground jambs tighten slowly rather than wiping cleanly out of frame).
- **Parallax Separation Milestones:**
  - *Threshold Crossing:* The sill exits the bottom edge (`2.25s–3.50s` observed) while near jambs/doors wipe off the left and right edges (`3.50s–4.83s` observed).
  - *Approach & Scale Gain:* Hero object grows substantially (`~18% → ~72%` frame height in `S01_roomB_v1`) while the rear wall landmark enlarges modestly behind/beside it and remains recognizable at `7.88s`.
  - *Structural Rigidity:* Hero object, supporting table, doorway frame, and walls stay rigid without bending, breathing, or rubber-banding; ease smoothly to a stop on the hero subject.
- **Illumination Continuity:** Name the physical window explicitly and constrain light constancy (`"Daylight from the visible window keeps the same direction and colour throughout"`).
- **End-Frame Rule (Start-Only Default):** Use **Start frame only** (`End` empty) unless an End keyframe matches exact lighting temperature, exposure, and spatial layout. Introducing a warm/golden End frame under a neutral daylight Start frame caused color drift (`S03_v1`); omitting the End frame restored neutral continuity (`S03_v2`, `S01_roomB_v1`).

---

## 3. Preserved Prompt Structure & Verified Examples

### Parameterized Prompt Template
```text
Slow, steady architectural dolly forward through the doorway toward the <hero_object> on the <support_surface>. Begin outside the room with the jambs and sill framing the table. Travel straight ahead at a fixed focal length. As the camera crosses the threshold, the sill leaves the bottom of the frame and the near jambs pass beyond the sides. Continue toward the <hero_object_short> until its <defining_surface_details> are clearly visible, with the <rear_landmark> still recognizable behind it. Keep the <hero_object_short>, <support_surface_short>, and <wall_masonry_materials> rigid. Daylight from the visible window keeps the same direction and colour throughout. Ease to a stop on the <hero_object_short>.
```

### Verified Prompts (Google Flow `Veo 3.1 - Lite`, `720p · 16:9 · 8s · x1 · Start-only`, `10` credits/take)
- **`S01_v1` (Dark Stone Vestibule → Vintage Bellows Camera):**  
  > Slow, steady architectural dolly-in forward through the dark stone and oxblood doorway toward the oak worktable and vintage brass-and-mahogany bellows camera. Gentle diagonal morning light beams drift with tiny airborne dust motes. Doors and stone masonry remain structurally rigid; zero text, zero camera shake, natural optical depth of field settling onto the brass lens.
- **`S01_roomB_v1` (Ceramics Studio → Celadon Glazed Vessel):**  
  > Slow, steady architectural dolly forward through the doorway toward the glazed vessel on the workbench. Begin outside the room with the jambs and sill framing the table. Travel straight ahead at a fixed focal length. As the camera crosses the threshold, the sill leaves the bottom of the frame and the near jambs pass beyond the sides. Continue toward the vessel until its rim and glaze texture are clearly visible, with the rear wall niche still recognizable behind it. Keep the glazed vessel, oak workbench, and plaster walls rigid. Daylight from the visible window keeps the same direction and colour throughout. Ease to a stop on the vessel.

---

## 4. Blender-to-Veo Hybrid Production Workflow (Preserved Technique)

Verified end-to-end in `S01_roomB_v1` (`experiments/exp03-generative-media/`):

1. **Author Architectural Start Still in Local Blender `5.3.0` (`Cycles OPTIX`, `AgX`):**
   - Build exact architectural doorway geometry (`sill`, `doorjambs`, `open door leaf`), `26–30mm` rectilinear camera outside the room, centered hero subject on a grounded bench, offset rear landmark (`arched niche`), and side daylight window (disable shadow casting on exterior backdrop walls so sunbeams enter cleanly).
   - Render `1280×720` PNG (`~9.5s` @ `192` samples on RTX 4070 Laptop GPU). Run `python creative-pack/scripts/image_sanity_check.py <png>` and inspect pixels via `read_file`.
2. **Generate Cloud Dolly in Google Flow (`Veo 3.1 - Lite`):**
   - Upload verified Start PNG manually in the Flow asset picker (`setInputFiles` is sandbox-blocked on protected Flow auth pages), leave **End empty**, verify quote `<= 10` credits, set `Video → Frames · Veo 3.1 - Lite · 720p · 16:9 · 8s · x1`, generate once, download `720p Original size` MP4.
   - Retain Blender `.blend` + EEVEE/Cycles path (`render_deterministic_dolly.py`) whenever exact Three.js camera spline parity or zero-hallucination deterministic depth plates are needed.

---

## 5. Observed Output Evidence & Responsive Delivery Notes

| Evidence Item | Measured Facts & Timestamps | Location |
| --- | --- | --- |
| `S01_v1.mp4` *(local archive)* | `3,135,616` B, `1280×720`, `24 fps`, `190` frames (`7.9167s`). Sill exits bottom **`3.50s` (`f084`)**; jambs exit sides by **`4.83s` (`f116`)**; closes onto brass/mahogany bellows camera at `7.88s` (`f189`). | `experiments/exp03-generative-media/outputs/flow_cloud/S01_v1.mp4` (frames verified in `S01_vs_roomB_pairs.png`) |
| `S01_roomB_v1.mp4` *(local archive)* | `1,925,444` B, `1280×720`, `24 fps`, `190` frames (`7.9167s`), verdict **`usable hero`**. Sill exits bottom **`2.25s` (`f054`)**; jambs exit sides by **`3.50s` (`f084`)**; closes onto celadon vessel rim/glaze + rear arched niche at `7.88s` (`f189`). | `experiments/exp03-generative-media/outputs/flow_cloud/S01_roomB_v1.mp4` (frames verified in [S01_roomB_f189_final_16x9.png](../../experiments/exp03-generative-media/outputs/flow_cloud/frames_S01_roomB_v1/S01_roomB_f189_final_16x9.png)) |
| Side-by-Side Comparison | Opening (`0.00s`), threshold crossing (`4.33s` vs `3.00s`), final (`7.88s`) frames compared (`image_sanity_check`: `ok: true`). | [S01_vs_roomB_pairs.png](../../experiments/exp03-generative-media/outputs/flow_cloud/S01_vs_roomB_pairs.png) |
| Desktop vs Portrait Crops | `16:9` (`1280×720`) vs centered `9:16` (`405×720`, `x ∈ [437, 842]`) both preserve full vessel, glaze/rim texture, and rear niche landmark, and `9:16` clears the `"Veo"` bottom-right watermark. | [S01_roomB_crops.png](../../experiments/exp03-generative-media/outputs/flow_cloud/S01_roomB_crops.png) |
| Scroll Scrub Probe | All-Intra `S01_v1_scrub.mp4` (`7.32 MiB`, `gop=1`) passed `verify_scrub.py` at `1440×900` and `390×844` (`0` errors, `diff: 0.0` at `0.7/0.35`). For web delivery, trim approved beats to `3–4s` or test lightweight short-GOP encodes (`~7.32 MiB` @ `8s` is heavy for mobile networks), add poster/reduced-motion stillness, and avoid placing essential subject matter near the bottom-right `"Veo"` corner watermark. | [scrub_validation.json](../../experiments/exp03-generative-media/scrub-demo/evidence/scrub_validation.json) |

---

## 6. Observed Limitations Recorded Equally (`S02`, `S03`, `WanGP`)

1. **`S02_v1` (Google Flow — Cyanotype Studio Atmosphere):**
   - Architecture (mantelpiece, bellows camera, shelving) stays steady, but the suspended white center drape billows/dissolves early and intended rightward camera parallax is barely perceptible (`~1–4s` subtle atmospheric insert only; unsuitable as a structural camera move).
2. **`S03_v1` & `S03_v2` (Google Flow — Fluted-Glass Lateral Portrait Reveal):**
   - **`S03_v1` (`Start + End`, rejected full take):** Pane edge moved `~130 px` left while head landmarks shifted `~25 px` and background architecture shifted only a few pixels (reads visually as a sliding glass door rather than a camera track). Also introduced a milky foreground specular blur (`~66%`) and shifted light from neutral ivory to golden glow matching `S03_end_optical_portrait_clear.png`. Only the first `4.5s` is an edit candidate; earlier `pass_strong` log label was superseded by directorial review.
   - **`S03_v2` (Start-only revised prompt, preferred edit candidate):** Held neutral daylight (`wall R-B delta 0.123 → 0.129`) and cleared the subject's far eye cleanly at `3.58s` (`f086`) with `1.50s–7.00s` usable range (`f036–f168`). However, both the End-frame omission and prompt rewrite changed simultaneously, so isolated causality remains unseparated and final site-crop sign-off is pending.
3. **`WanGP` Local `Wan2.1 Fun Control-Camera 1.3B INT8` (`RTX 4070 Laptop 8 GB`, `--profile 4 --attention sdpa`):**
   - **No End-Frame Anchoring:** Accepts Start frame only (`image_prompt_types_allowed = "TS"`).
   - **Preset Mismatch & Occlusion Failure Modes:** Named presets do not guarantee physical dolly behavior — `S01 zoom_in` (`848×480`, `65f`, `4.06s`, `344.6s` warm) kept the doorway in frame and zoomed slowly rather than crossing the threshold; `S02 arc_left_45` (`strength=85`, `86.0s`) swept the left curtain across the entire frame (`edge_density 0.043 → 0.014`); `S03 pan_right` (`strength=85`, `99.9s`) pulled fluted glass ribs over the face and smeared background detail (`edge_density 0.059 → 0.019`).
   - **Role:** Useful for low/zero-cost architectural composition and timing studies (`zoom_in`), not final `720p+` lateral-occlusion hero reveals without switching models or upgrading local weights.
