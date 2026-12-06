# Google Flow Agent — Turnkey Batch Production Guide

**Status:** Browser check (`8c692f68`) verified `https://flow.google.com/about` loads cleanly and redirects to `accounts.google.com` when signed out. Live credit balance must be checked by the user after signing in.

## 1. Proposed Initial Credit Budget (Strict 150-Credit Ceiling)
- **Model:** `Veo 3.1 Lite` (`16:9`, `720p`, `4s`–`6s`) — documented non-Ultra rate: **10 credits per generated video output**.
- **Initial Progressive Batch (Phase 1 — 1 variation per shot = 3 outputs = `30 credits`):**
  - Run `S01_v1`, `S02_v1`, and `S03_v1` first (`3 × 10 credits = 30 credits`), inspect actual generated frames, and expand ONLY shots showing strong quality toward up to 3 variations (`90 credits` total) + `60 credits` reserve (`<=150 credits` max cap).
  - *Note:* `S03` now includes an identity-preserved **End Frame** (`references/S03_end_optical_portrait_clear.png`) generated via reference editing so Flow Veo 3.1 Lite can interpolate smoothly from partial glass refraction into warm golden daylight clarity!
- **Targeted Refinement Reserve:** `60 credits` (up to `6` follow-up takes on winning shots, or `15` `Omni Flash 1.2` `360p` 4s drafts at `4 cr/output` if testing variations).
- **Maximum Authorized Cap:** **`150 credits`** (well inside documented AI Pro `1,000 monthly` + `50 daily` schedule once entitlement is confirmed in Flow UI). Keep **Flow Agent confirmation prompts ON** before running each batch.

## 2. Step-by-Step Flow Execution
1. Open [https://labs.google/fx/tools/flow](https://labs.google/fx/tools/flow), sign in to your Google AI Pro account, and record your visible credit balance & live Veo 3.1 Lite rate in `flow_batch/balance_log.txt`.
2. Verify all three approved non-private PNG start frames before uploading (zero private client likenesses):
   - `experiments/exp03-generative-media/references/S01_start_stillroom_threshold.png`
   - `experiments/exp03-generative-media/references/S02_start_studio_daylight.png`
   - `experiments/exp03-generative-media/references/S03_start_optical_portrait.png`
3. Paste the **Persistent Flow Agent Project Instructions** below into Flow Agent, attach the matching `S01`/`S02`/`S03` start frame as start image, and request **3 variations per shot** using `Veo 3.1 Lite · 16:9 · 720p`.

## 3. Persistent Flow Agent Instructions (Copy-Paste)
> Stay strictly anchored to the supplied start frame's architectural geometry, wardrobe, face structure, and colour palette (deep oxblood, ivory stone, cyanotype blue, matte wool, brushed brass). Execute slow, controlled, tripod/dolly-stabilised cinematography with zero handheld jitter, zero morphing text or logos, zero hallucinated bystanders, and smooth motion continuity suitable for scroll-scrubbed web playback.

## 4. Per-Shot Prompts & Controlled Variations

### Shot `S01` — Stillroom Threshold Dolly (`4s`, `16:9`, `720p`, 3 variants = 30 cr)
- **Start Image:** `S01_start_stillroom_threshold.png`
- **Base Prompt:** *Slow, steady architectural dolly-in forward through the dark stone and oxblood doorway toward the oak worktable and vintage brass-and-mahogany bellows camera. Gentle diagonal morning light beams drift with tiny airborne dust motes. Doors and stone masonry remain structurally rigid; zero text, zero camera shake, natural optical depth of field settling onto the brass lens.*
- **3 Controlled Variants:**
  - `S01_v1`: Exact base prompt (pure straight axial dolly-in).
  - `S01_v2`: Same move, slightly warmer golden morning light shaft sweeping rightward across the wooden camera bellows.
  - `S01_v3`: Same move starting a half-step closer to the oxblood doorframe so the foreground wood edge wipes left cleanly as focus locks onto the brass lens.

### Shot `S02` — Cyanotype Workroom Daylight Breath (`6s`, `16:9`, `720p`, 3 variants = 30 cr)
- **Start Image:** `S02_start_studio_daylight.png`
- **Base Prompt:** *Preserving the authentic Prussian-blue cyanotype print tone and grain, execute a very slow, subtle rightward parallax drift as gentle daylight filters through the sloping white studio skylight curtain, softly swaying the sheer fabric edge while illuminating faint dust particles above the empty draped chair and wooden bellows camera. Keep architectural mantelpiece, chair, and camera geometry faithful without adding people or text.*
- **3 Controlled Variants:**
  - `S02_v1`: Exact base prompt (subtle parallax drift + gentle skylight curtain breath).
  - `S02_v2`: Virtually locked-off tripod camera with only soft shifting skylight rays & subtle floating dust across the empty chair.
  - `S02_v3`: Slow subtle push-in diagonally toward the draped chair and brick mantelpiece while keeping the right-side bellows camera in frame.

### Shot `S03` — Optical Glass Occlusion Reveal (`6s`, `16:9`, `720p`, 3 variants = 30 cr)
- **Start Image:** `S03_start_optical_portrait.png`
- **Base Prompt:** *Slow, poised lateral camera truck rightward accompanied by a gentle rack focus past the foreground fluted glass panel and brass trim, revealing the poised silver-haired woman in a dark tailored coat cleanly from behind the refractive ribs in natural ivory daylight gallery light. Preserve facial identity, calm neutral expression, coat wool texture, and warm architectural stillness; zero sudden warping, zero text.*
- **3 Controlled Variants:**
  - `S03_v1`: Exact base prompt (slow lateral truck right + gentle rack focus onto her eyes).
  - `S03_v2`: Keep camera nearly locked while smoothly shifting focus from the fluted glass edge onto her face as warm ambient bounce softens across the cheek.
  - `S03_v3`: Very gentle push-in rightward past the glass edge ending in a calm medium close-up framing with generous left ivory gallery space for editorial typography.

## 5. Saving & Reject Criteria
- Download accepted MP4s to `experiments/exp03-generative-media/outputs/flow_cloud/` named `S01_v1.mp4` .. `S03_v3.mp4` alongside a small JSON/note recording model, seed (if visible), and credit spend.
- **Reject immediately if:** facial features drift or warp across glass ribs (`S03`), doors/mantelpiece bend or melt (`S01`/`S02`), artificial white text/signatures appear, heavy temporal flicker occurs, or cyanotype colour degrades into neon teal.
