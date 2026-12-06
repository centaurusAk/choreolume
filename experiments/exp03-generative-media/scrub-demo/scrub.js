(() => {
  const track = document.querySelector('#track');
  const video = document.querySelector('#clip');
  const telemetry = document.querySelector('#telemetry');
  const caption = document.querySelector('#beat-caption');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (n) => Math.max(0, Math.min(1, n));

  const params = new URLSearchParams(location.search);
  const customClip = params.get('clip');
  if (customClip) {
    video.src = customClip;
  }

  let active = false;
  let rafId = 0;
  let lastP = -1;
  let maxScroll = 1;
  let seeking = false;
  let pendingTime = null;
  let ready = false;
  let visible = true;

  function applyProgress(p) {
    const dur = Number.isFinite(video.duration) && video.duration > 0 ? video.duration : 0;
    const targetTime = p * dur;
    telemetry.textContent = `p=${p.toFixed(3)} · t=${targetTime.toFixed(3)}s / ${dur.toFixed(2)}s`;
    if (p < 0.34) caption.textContent = 'Beat 01 — Threshold Entry (Foreground Occlusion)';
    else if (p < 0.72) caption.textContent = 'Beat 02 — Mid-Track Parallax & Light Sweep';
    else caption.textContent = 'Beat 03 — Settled Focal Reveal';

    if (!dur) return;
    if (seeking) {
      pendingTime = targetTime;
      return;
    }
    if (Math.abs(video.currentTime - targetTime) > 0.008) {
      seeking = true;
      video.currentTime = targetTime;
    }
  }

  function render() {
    rafId = 0;
    if (!active || document.hidden || !visible) return;
    const p = clamp(window.scrollY / maxScroll);
    if (p === lastP) return;
    lastP = p;
    applyProgress(p);
  }

  function queue() {
    if (active && visible && !document.hidden && !rafId) {
      rafId = requestAnimationFrame(render);
    }
  }

  function measure() {
    const stageH = track.querySelector('.sticky-stage').offsetHeight;
    maxScroll = Math.max(1, track.offsetHeight - stageH - 52);
    lastP = -1;
    queue();
  }

  function syncMode() {
    active = !reduced.matches;
    document.documentElement.classList.toggle('directed', active);
    if (!active) {
      cancelAnimationFrame(rafId);
      rafId = 0;
      telemetry.textContent = 'reduced-motion static mode';
    } else {
      measure();
      render();
    }
  }

  video.addEventListener('loadedmetadata', () => {
    ready = true;
    lastP = -1;
    if (active) render();
  });

  video.addEventListener('seeked', () => {
    seeking = false;
    if (pendingTime !== null) {
      const t = pendingTime;
      pendingTime = null;
      if (Math.abs(video.currentTime - t) > 0.008) {
        seeking = true;
        video.currentTime = t;
      }
    }
  });

  const ac = new AbortController();
  const { signal } = ac;
  window.addEventListener('scroll', queue, { passive: true, signal });
  window.addEventListener('resize', measure, { signal });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) queue(); }, { signal });
  reduced.addEventListener('change', syncMode, { signal });

  const io = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) queue();
  });
  io.observe(track);

  window.addEventListener('pagehide', (e) => {
    if (!e.persisted) {
      io.disconnect();
      ac.abort();
      cancelAnimationFrame(rafId);
    }
  }, { signal });

  window.__exp03Scrub = {
    isReady: () =>
      ready &&
      video.readyState >= 2 &&
      Number.isFinite(video.duration) &&
      video.duration > 0 &&
      video.seekable.length > 0 &&
      video.seekable.end(0) >= video.duration * 0.9,
    setProgress: (p) => {
      window.scrollTo({ top: Math.round(clamp(p) * maxScroll), behavior: 'instant' });
      lastP = -1;
      applyProgress(clamp(p));
    },
    state: () => ({
      ready,
      duration: video.duration,
      currentTime: video.currentTime,
      paused: video.paused,
      videoWidth: video.videoWidth,
      videoHeight: video.videoHeight,
      p: clamp(window.scrollY / maxScroll),
    }),
  };

  syncMode();
})();
