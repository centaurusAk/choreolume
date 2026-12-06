# Repeatability Test Review — `S01_roomB_v1`

- **Benchmark:** [S01_v1.mp4](../outputs/flow_cloud/S01_v1.mp4) (dark stone vestibule → bellows camera)
- **Test Clip:** [S01_roomB_v1.mp4](../outputs/flow_cloud/S01_roomB_v1.mp4) (`1,925,444` bytes, `1280×720`, `24 fps`, `190` frames, `7.916667s` video + `7.930s` AAC)
- **Start Reference:** [S01_roomB_start.png](../references/S01_roomB_start.png) (`1280×720` PNG, local Blender 5.3.0 Cycles OPTIX `192` samples, `AgX`, `26mm` rectilinear lens; `image_sanity_check`: `ok: true`, `sanity_issues: []`). Chosen because none of the prior `exp03` references depict a new doorway room with sill, jambs, daylight window, and rear landmark.
- **Flow Settings:** `Video → Frames` · `Veo 3.1 - Lite` · `720p` · `16:9` · `8s` · `x1` (`1` output) · **Start frame only** (`End` empty)
- **Credit Spend:** `10` credits (`1,010 → 1,000` credits remaining on PRO account, project `Dec 06 - 12:04`)
- **Flow Asset Title:** `Camera moving toward vessel` (`Camera_moving_toward_vessel_4e2825db.mp4`)

## Prompt Submitted

> Slow, steady architectural dolly forward through the doorway toward the glazed vessel on the workbench. Begin outside the room with the jambs and sill framing the table. Travel straight ahead at a fixed focal length. As the camera crosses the threshold, the sill leaves the bottom of the frame and the near jambs pass beyond the sides. Continue toward the vessel until its rim and glaze texture are clearly visible, with the rear wall niche still recognizable behind it. Keep the glazed vessel, oak workbench, and plaster walls rigid. Daylight from the visible window keeps the same direction and colour throughout. Ease to a stop on the vessel.

## Side-by-Side Comparison (`S01_v1` vs `S01_roomB_v1`)

Evidence sheet: [S01_vs_roomB_pairs.png](../outputs/flow_cloud/S01_vs_roomB_pairs.png)

| Key Instant | `S01_v1.mp4` | `S01_roomB_v1.mp4` | Observation |
| --- | --- | --- | --- |
| **1. Opening (`0.00s`)** | `f000` (`0.00s`) | `f000` (`0.00s`) | Both begin cleanly outside the doorway with jambs, threshold sill, workbench, hero object, rear landmark, and window daylight source clearly legible. |
| **2. Threshold Crossing** | Sill clears bottom at `f084` (`3.50s`); stone jambs clear sides completely at `f116` (`4.83s`); mid-crossing shown at `f104` (`4.33s`). | Sill clears bottom at `f054` (`2.25s`); oak doorjambs/door clear sides completely at `f084` (`3.50s`); mid-crossing shown at `f072` (`3.00s`). | Both cross the threshold cleanly with zero wall rubber-banding or jamb popping; `S01_roomB_v1` crosses slightly sooner (`~1.25s` earlier), leaving a calm interior glide. |
| **3. Final Hero (`7.88s`)** | `f189` (`7.88s`) | `f189` (`7.88s`) | `S01_roomB_v1` eases onto a crisp close-medium study of the reactive celadon stoneware vessel; stoneware clay foot, pooled drip line, pinhole/orange-peel glaze texture, rolled rim, and slate bat remain solid, while the arched plaster niche and terracotta amphora remain clearly recognizable behind the vessel's right shoulder. |

## Crop Check (`16:9` Desktop vs `9:16` Portrait)

Evidence sheet: [S01_roomB_crops.png](../outputs/flow_cloud/S01_roomB_crops.png)

- **Desktop (`16:9`, `1280×720`):** [S01_roomB_f189_final_16x9.png](../outputs/flow_cloud/frames_S01_roomB_v1/S01_roomB_f189_final_16x9.png) (`image_sanity_check`: `ok: true`, `mean_brightness: 0.670`, `contrast: 0.184`). Full steel-mullioned studio window on left, workbench props framing left/right, arched niche behind right shoulder, subtle `"Veo"` mark in bottom-right corner.
- **Centered Portrait (`9:16`, `405×720`, `x ∈ [437, 842]`):** [S01_roomB_f189_portrait_9x16.png](../outputs/flow_cloud/frames_S01_roomB_v1/S01_roomB_f189_portrait_9x16.png) (`image_sanity_check`: `ok: true`, `mean_brightness: 0.656`, `contrast: 0.173`). Retains the entire glazed vessel (rolled rim, iron-flecked neck, celadon glaze gradient, clay foot, and slate throwing bat) plus the rear arched niche and terracotta amphora with no vessel clipping, and falls clear of the `"Veo"` corner mark.

## Acceptance Criteria Check & Verdict

1. **Do doorway jambs and sill pass cleanly out of view?** Yes — limestone sill exits the bottom edge around `2.25s` (`f054`) and oak doorjambs/door exit the sides by `3.50s` (`f084`).
2. **Does the hero object grow visibly relative to the rear wall landmark?** Yes — the glazed vessel grows from ~18% frame height at `0.00s` to ~72% at `7.88s` while the arched rear plaster niche and terracotta vessels behind it remain recognizable and steady.
3. **Does defining detail survive both crops?** Yes — wheel-thrown glaze pinholes, drip boundary, rim lip, and window reflection read sharply in both `16:9` desktop (`1280×720`) and centered `9:16` portrait (`405×720`).

**Verdict:** **`usable hero`** — The axial threshold-dolly prompt repeats reliably in a bright, warm plaster-and-oak ceramics studio with different lighting polarity and hero geometry; no retake needed.
