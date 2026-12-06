# Cinematic production notes for future websites

Experiment 3 · 6 December 2026

## What the director would use

| Take | Evidence from the sequence | Production decision |
| --- | --- | --- |
| Flow S01, stillroom | At 3.38 s the doorway still frames the table. By 5.62 s the sill has cleared. At 7.88 s the bellows and brass lens fill the shot. The near and far objects move differently, and the left window motivates the light throughout. | Keep as the reference for a hero push-in. Repeat the move in a different room before relying on it across sites. |
| Flow S02, cyanotype | The shelves and camera hold position while the near curtain billows. The intended rightward camera drift is hard to see. | Use approximately 1–4 s as an atmospheric insert. Record this as an example of animating a still photograph. |
| Flow S03, portrait | The pane edge shifts roughly 130 px left across the take, head landmarks about 25 px, and the distant architecture only a few pixels. The director reads a moving pane. The face is clear around 4.5 s. A milky foreground blur and a change to gold dominate the finish. | The director found the portrait unconvincing. Hold the full take out of the hero selection. The first 4.5 s is an edit candidate. The historical run log scored the clip `pass_strong`. |
| Local S01, 480p | The 848 × 480, 16 fps take retains the doorway and small tabletop camera through its final frame at 4.0 s. Flow is already closer at the same time. | Use this configuration for composition and timing studies. Increasing pixel count alone cannot deliver the missing threshold crossing. |

## Where the cinematics research reached generation

The masterclass and project camera guide distinguish a physical dolly from a zoom, use foreground occlusion to convey depth, and call for testing scroll seeking. The shot manifest translates these ideas into framing, movement, lighting and continuity instructions. Flow's phase-one run log records the actual prompts and reference images. The local queue, job records and evaluation show how the briefs were translated into camera presets. These records establish specific uses of the research. They do not establish that either generator read the research documents directly.

- **Flow S03.** The text requests a lateral camera move in ivory daylight. The supplied end frame visibly contains golden window light and the provenance file describes the subject stepping clear. Matching that end frame rewards a different action and lighting state. Its influence on the clip is plausible. Isolating its effect takes another run.
- **Local.** S01 asks for a dolly through a doorway and uses `zoom_in`. S02 asks for slight rightward drift and uses `arc_left_45`. S03 asks for sideways translation and uses `pan_right`. The local evaluation records the curtain wiping across S02 and glass covering the portrait in S03. Record the actual preset beside the intended move on every take. The parameter name alone cannot establish the movement achieved.
- **Browser delivery.** The Flow S01 all-intra H.264 version weighed 7.32 MiB versus about 2.99 MiB for the source. The browser returned matching forward and reverse captures at 35% and 70% scroll at both tested viewport sizes (1440 × 900 and 390 × 844). This establishes seek accuracy at those positions. Real-phone playback under load, download time and the lightest acceptable encode remain open.

## How to use this on the next website

1. **Before generating**, describe what the viewer should see at the start, reveal and finish. Identify one foreground edge, one subject landmark and one background landmark. Compare the supplied references side by side for light direction, colour, pose and occlusion. Record which element is supposed to move.
2. **When generating**, save the exact prompt, actual reference files, provider/model, local preset and strength or cloud settings, seed if available, and cost or elapsed time. Record deviations between the brief and the controls. A named preset is a hypothesis until the frames confirm it.
3. **When reviewing**, show those three moments and watch the transition in both directions. Record where the motion reads correctly, any shifts in light or geometry, the director's verdict, and the usable in/out times. Keep technical success and editorial approval as separate fields.
4. **When delivering**, trim the approved beat first. Compare its bytes and seek behaviour at identical scroll positions across candidate encodes. Check the actual site's portrait crop, poster/reduced-motion view and a real phone. Keep the smallest version that meets that site's playback and visual needs.
5. **Before treating a technique as repeatable**, try it on a fresh composition for another brief. Record usable takes / attempted takes and total credits or minutes per usable take. A single excellent take is a reference. A second scene starts to tell us how well the result transfers.

## Portrait retake completed

The completed `S03_v2` used the original start frame and omitted the warm end frame. The submitted prompt also changed. It specified a fixed pane, a level camera track, shoulder movement relative to the wall art, and constant neutral daylight. The executed take supersedes the near-locked focus shift originally planned under this ID. The balance log records another 10 credits, bringing the four outputs to 40 credits total and the recorded balance to 1,010.

Use v2 as the preferred portrait edit candidate. The neutral light holds through the finish, the glass clears the portrait more fully, and the far-left background figure becomes visible. Review 1.50–7.00 s in the page crop before artistic sign-off. The changed prompt and changed end-frame input establish a useful combination while leaving each change's individual contribution unresolved. Evidence resides in `flow_batch/balance_log.txt` and `outputs/flow_cloud/S03_v1_vs_v2_pairs.png`.

## Next repeatability test

Repeat the S01 threshold-to-object dolly in a second room. Keep the Flow model, duration and overall move comparable. Use a new reference with a near doorway, a distinct hero object, a distant landmark and a visible daylight source. Judge whether the frame clears the threshold, the subject gains more scale than the rear wall, and the final details read at the site's intended desktop and portrait crops. Record the cost and verdict even if the shot fails. For the local path, the next meaningful variable remains the camera control or path with the same reference and comparable duration.

## Evidence in the creative-development-lab workspace

- Research and operating guidance — `3dxPortfolio/Masterclass in Cinematic Scroll-Driven Web Experiences.md` and `.agents/skills/cinematography-camera/SKILL.md`.
- Within `experiments/exp03-generative-media/` — `shots/shot_manifest.json`, `shots/wangp_queue_fun_camera_1.3B.json`, `flow_batch/flow_shots.json`, `flow_batch/phase1_run_log.json`, `references/provenance.json`, `references/S03_end_optical_portrait_clear.png`, `evaluation.md`, `outputs/wangp_local/mcp_s01_480p_result.json` and `scrub-demo/evidence/scrub_validation.json`.
