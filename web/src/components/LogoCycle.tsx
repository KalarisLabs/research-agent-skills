// The agent tile in the hero headline: cycles through the harnesses the skills install
// into, one logo at a time, each rising in while the last one leaves upward.
// Every logo is in the markup (the first is visible without JavaScript); this island only
// moves data-state. It does not cycle under reduced motion, in a hidden tab, or off-screen.
import { useEffect, useRef, useState } from "react";
import { AGENTS } from "@/lib/site";

const HOLD_MS = 1900;
const START_MS = 1600;

export default function LogoCycle() {
  const [active, setActive] = useState(0);
  const [leaving, setLeaving] = useState(-1);
  const root = useRef<HTMLSpanElement>(null);
  const name = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let timer = 0;
    let visible = true;
    const step = () => {
      if (!document.hidden && visible) {
        setActive((cur) => {
          setLeaving(cur);
          return (cur + 1) % AGENTS.length;
        });
      }
      timer = window.setTimeout(step, HOLD_MS);
    };
    timer = window.setTimeout(step, START_MS);
    const io = new IntersectionObserver(([e]) => (visible = e.isIntersecting));
    if (root.current) io.observe(root.current);
    return () => {
      window.clearTimeout(timer);
      io.disconnect();
    };
  }, []);

  return (
    <span className="logo-cycle" ref={root}>
      {AGENTS.map((a, i) => (
        <span key={a.name} className="logo-cycle__item" data-state={i === active ? "active" : i === leaving ? "leaving" : "idle"}>
          <img src={a.src} alt="" width={40} height={40} draggable={false} data-mono={a.mono ? "" : undefined} />
        </span>
      ))}
      <span ref={name} className="sr-only">{AGENTS[active].name}</span>
    </span>
  );
}
