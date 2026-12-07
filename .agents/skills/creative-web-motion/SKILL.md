---
name: creative-web-motion
description: >-
  Build hybrid semantic DOM + Three.js/WebGL2 scroll-driven experiences with GSAP ScrollTrigger, normalized timeline choreography, dynamic DPR, GPU resource disposal, and WCAG 2.2 reduced-motion fallbacks. Use for scroll-linked 3D, shaders, postprocessing, or performance hardening.
license: MIT
---

# Creative Web & Motion Engineering

Orchestrate semantic HTML/CSS, GPU canvas rendering, and scroll timelines around one normalized progress variable $p = \mathrm{clamp}((s - s_0)/(s_1 - s_0), 0, 1)$. Every motion choice must serve the approved narrative pacing and performance budget.

## Core Architecture Rules

1. **Hybrid accessibility first:** Keep identity, headings, copy, and navigation in real semantic HTML above/alongside the pinned WebGL canvas. Never trap primary text inside WebGL textures.
2. **WebGL2 baseline:** Target `THREE.WebGLRenderer` with ACES/AgX-aligned tone mapping and `SRGBColorSpace` output as the reliability baseline; treat `WebGPURenderer`/TSL as optional progressive enhancement behind capability checks.
3. **One scroll authority:** Drive DOM beats and Three.js camera/shader state from a single `ScrollTrigger` (or native CSS `scroll()`/`view()` for lightweight reveals). Never hijack wheel physics by default; keep native, reversible scrolling.
4. **GPU & frame-time discipline:** Target $\le 16.7\text{ ms}$ frame time (`renderer.info.render.calls` in the tens, dynamic DPR capped $\le 2$, `frameloop`/render-on-change when idle), expand `fovY` / adapt framing on portrait viewports (`aspect < 1`) so narrow screens do not crop hero subjects, and explicitly `.dispose()` geometries, materials, textures, and `ScrollTrigger` instances on teardown.
5. **First-draw synchronization before capture:** Automated WebGL screenshot harnesses must wait for `ready === true`, `renderer.info.render.calls > 0`, and two `requestAnimationFrame` ticks after scroll updates so headless captures never photograph a blank pre-swap canvas.
6. **Designed `prefers-reduced-motion` path:** Replace continuous camera scrubs with crisp static composed states and immediate content legibility; never leave sections hidden at `opacity: 0`.
7. **License awareness:** `gsap` uses GSAP's Standard `"no charge"` license (separate from MIT); verify commercial client terms before choosing GSAP vs pure CSS/WAAPI/Three.js timelines.

## Reusable References (Resolve via `choreolume_ctl.py check-refs`)

Optional upstream sources (fetch selectively with `fetch-upstream --sources gsap-skills,threejs-skills,impeccable,3d-web-pack`, or set `$CHOREOLUME_UPSTREAM_DIR`):
- **Modern web platform baseline:** Use project/runtime web-guidance tools when enabled for DOM/CSS/accessibility checks.
- **GSAP ScrollTrigger & perf (`greensock/gsap-skills`, MIT skills):** [gsap-scrolltrigger](../../../upstream/gsap-skills/skills/gsap-scrolltrigger/SKILL.md), [gsap-timeline](../../../upstream/gsap-skills/skills/gsap-timeline/SKILL.md), [gsap-performance](../../../upstream/gsap-skills/skills/gsap-performance/SKILL.md).
- **Three.js shaders, post & perf (`threejs-skills`, MIT):** [threejs-shaders](../../../upstream/threejs-skills/skills/threejs-shaders/SKILL.md), [threejs-postprocessing](../../../upstream/threejs-skills/skills/threejs-postprocessing/SKILL.md), [threejs-performance](../../../upstream/threejs-skills/skills/threejs-performance/SKILL.md).
- **Motion craft & overdrive (`impeccable`, Apache-2.0):** [animate.md](../../../upstream/impeccable/.agents/skills/impeccable/reference/animate.md) and [overdrive.md](../../../upstream/impeccable/.agents/skills/impeccable/reference/overdrive.md).
- **Scroll-3D integration (`3d-web-pack`, MIT):** [scroll-3d-scene](../../../upstream/3d-web-pack/skills/scroll-3d-scene/SKILL.md) (use `lenis`, not deprecated `@studio-freight/lenis`, if smoothing is added).
