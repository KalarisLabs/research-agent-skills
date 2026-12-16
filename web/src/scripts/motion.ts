// Smooth scrolling with Lenis.
// Off under reduced motion and on touch-only devices (native scrolling is better there).
// Scrollable overlays and horizontal rows opt out with `data-lenis-prevent`.
// The instance lives on window so React islands (separate bundles) can stop/start it.
import Lenis from "lenis";

declare global {
  interface Window { __lenis?: Lenis | null }
}

const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const touchOnly = window.matchMedia("(hover: none) and (pointer: coarse)").matches;

if (!reduced && !touchOnly && !window.__lenis) {
  window.__lenis = new Lenis({
    autoRaf: true,
    lerp: 0.12,
    // In-page links (#install, /#catalog on the home page) glide, clearing the sticky header.
    anchors: { offset: -76 },
  });
}
