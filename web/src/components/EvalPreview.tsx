// A few real prompts from the corpus (web/public/evals.json), not invented examples.
import { useEffect, useState } from "react";
import type { EvalRow } from "@/lib/site";

const FEATURED = ["citation-verification", "unslop-academic-writing", "abstract-and-title"];

export default function EvalPreview() {
  const [rows, setRows] = useState<EvalRow[] | null>(null);

  useEffect(() => {
    fetch("/evals.json")
      .then((r) => r.json())
      .then((d: { evals: EvalRow[] }) => {
        const pick = FEATURED.map((s) => d.evals.find((x) => x.s === s && !x.n)).filter(Boolean) as EvalRow[];
        const miss = d.evals.find((x) => x.s === "abstract-and-title" && x.n) ?? d.evals.find((x) => x.n);
        setRows(miss ? [...pick, miss] : pick);
      })
      .catch(() => setRows([]));
  }, []);

  if (!rows) return <div className="h-[420px] rounded-2xl bg-frame" aria-hidden="true" />;

  return (
    <ol className="divide-y overflow-hidden rounded-2xl bg-frame ring-1 ring-border">
      {rows.map((r) => (
        <li key={r.s + r.p} className="p-5 sm:p-6">
          <div className="flex flex-wrap items-center gap-2 font-mono text-[11.5px] text-muted-foreground">
            <span className={r.n ? "rounded-full px-2 py-0.5 ring-1 ring-input" : "rounded-full bg-foreground px-2 py-0.5 text-background"}>
              {r.n ? "near miss" : "should trigger"}
            </span>
            <a href={`/evals#${encodeURIComponent(r.s)}`} className="underline decoration-input underline-offset-4 [@media(hover:hover)]:hover:text-foreground">{r.s}</a>
          </div>
          <p className="mt-3 text-[15.5px] leading-relaxed">“{r.p}”</p>
          <p className="mt-2 text-[13px] leading-relaxed text-muted-foreground"><span className="font-mono text-foreground/70">expects</span> {r.e}</p>
        </li>
      ))}
    </ol>
  );
}
