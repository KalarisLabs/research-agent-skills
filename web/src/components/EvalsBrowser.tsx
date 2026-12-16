// The evals corpus browser: every prompt in web/public/evals.json, searchable and filterable.
import { useEffect, useMemo, useRef, useState } from "react";
import { SearchIcon } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import type { EvalRow } from "@/lib/site";
import { cn } from "@/lib/utils";

const PAGE = 40;
type Kind = "all" | "hit" | "miss";

export default function EvalsBrowser({ initialRows }: { initialRows?: EvalRow[] }) {
  const [rows, setRows] = useState<EvalRow[] | null>(initialRows ?? null);
  const [failed, setFailed] = useState(false);
  const [q, setQ] = useState("");
  const [kind, setKind] = useState<Kind>("all");
  const [shown, setShown] = useState(PAGE);
  const search = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!rows) {
      fetch("/evals.json")
        .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
        .then((d: { evals: EvalRow[] }) => {
          setRows(d.evals);
          let h = "";
          try { h = decodeURIComponent(location.hash.slice(1)); } catch {}
          if (h && d.evals.some((x) => x.s === h)) setQ(h);
        })
        .catch(() => setFailed(true));
    } else {
      let h = "";
      try { h = decodeURIComponent(location.hash.slice(1)); } catch {}
      if (h && rows.some((x) => x.s === h)) setQ(h);
    }
    const onKey = (e: KeyboardEvent) => {
      const t = document.activeElement?.tagName;
      if (e.key === "/" && t !== "INPUT" && t !== "TEXTAREA") { e.preventDefault(); search.current?.focus(); search.current?.select(); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const list = useMemo(() => {
    if (!rows) return [];
    const t = q.trim().toLowerCase();
    const words = t ? t.split(/\s+/) : [];
    return rows.filter((x) => {
      if (kind === "hit" && x.n) return false;
      if (kind === "miss" && !x.n) return false;
      if (!words.length) return true;
      const hay = `${x.s} ${x.p} ${x.e}`.toLowerCase();
      return words.every((w) => hay.includes(w));
    });
  }, [rows, q, kind]);

  const fmt = (n: number) => n.toLocaleString("en-US");

  return (
    <div>
      <div className="sticky top-16 z-20 -mx-4 flex flex-wrap items-center gap-3 border-y bg-background/90 px-4 py-3 backdrop-blur-md sm:mx-0 sm:px-0">
        <label className="relative w-full sm:max-w-[440px] sm:flex-1">
          <span className="sr-only">Search prompts</span>
          <SearchIcon className="pointer-events-none absolute top-1/2 left-3.5 size-3.5 -translate-y-1/2 text-faint" />
          <Input
            ref={search}
            type="search"
            value={q}
            onChange={(e) => { setQ(e.target.value); setShown(PAGE); }}
            placeholder="Search prompts or skill names"
            autoComplete="off"
            spellCheck={false}
            className="h-9 rounded-full border-transparent bg-muted pr-10 pl-9 font-mono text-[13px] shadow-none focus-visible:border-foreground focus-visible:bg-background focus-visible:ring-0"
          />
          <kbd className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 rounded-[5px] border border-input bg-background px-1.5 font-mono text-[11px] leading-[18px] text-faint">/</kbd>
        </label>
        <div role="group" aria-label="Prompt type" className="flex rounded-full bg-muted p-1">
          {([["all", "All"], ["hit", "Should trigger"], ["miss", "Near misses"]] as const).map(([k, t]) => (
            <button
              key={k}
              type="button"
              aria-pressed={kind === k}
              onClick={() => { setKind(k); setShown(PAGE); }}
              className={cn(
                "h-7 rounded-full px-3 font-mono text-[12px] transition-[color,background-color,scale] duration-150 ease-out-strong active:scale-[0.97]",
                kind === k ? "bg-background text-foreground shadow-sm" : "text-muted-foreground [@media(hover:hover)]:hover:text-foreground",
              )}
            >
              {t}
            </button>
          ))}
        </div>
        <span className="tabular ml-auto font-mono text-[12px] text-muted-foreground" aria-live="polite">
          {rows ? `${fmt(list.length)} of ${fmt(rows.length)}` : "Loading…"}
        </span>
      </div>

      {failed && <p className="py-16 text-center text-sm text-muted-foreground">The corpus could not load. Read <a className="underline" href="/evals.json">evals.json</a> directly.</p>}
      {rows && list.length === 0 && (
        <div className="py-16 text-center">
          <p className="font-mono text-[15px]">No prompts match “{q}”.</p>
          <p className="mt-1 text-sm text-muted-foreground">Try a skill name, or a word from the task.</p>
        </div>
      )}
      <ol className="divide-y">
        {list.slice(0, shown).map((x, i) => (
          <li key={x.s + i + x.p} className="grid gap-x-10 gap-y-3 py-6 md:grid-cols-[240px_1fr]">
            <div className="flex flex-wrap items-center gap-2 font-mono text-[12px] md:flex-col md:items-start">
              <span className={x.n ? "rounded-full px-2 py-0.5 text-muted-foreground ring-1 ring-input" : "rounded-full bg-foreground px-2 py-0.5 text-background"}>
                {x.n ? "near miss" : "should trigger"}
              </span>
              <a href={`/skills/${encodeURIComponent(x.s)}`} className="underline decoration-input underline-offset-4 [overflow-wrap:anywhere] [@media(hover:hover)]:hover:decoration-foreground">{x.s}</a>
            </div>
            <div className="min-w-0">
              <p className="max-w-[72ch] text-[16px] leading-relaxed">“{x.p}”</p>
              <p className="mt-2 max-w-[72ch] text-[13.5px] leading-relaxed text-muted-foreground"><span className="font-mono text-foreground/70">expects</span> {x.e}</p>
            </div>
          </li>
        ))}
      </ol>
      {list.length > shown && (
        <div className="flex justify-center border-t py-6">
          <Button variant="secondary" className="h-9 rounded-full px-4 font-mono text-[13px]" onClick={() => setShown((n) => n + PAGE)}>
            Show more <span className="tabular text-muted-foreground">{fmt(list.length - shown)} left</span>
          </Button>
        </div>
      )}
    </div>
  );
}
