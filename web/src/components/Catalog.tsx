// The live skills catalog, framed like an app window (the reference's product panel,
// made real). Filtering and typing are instant: nothing animates on keystrokes, `/` or Esc.
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ArrowUpRightIcon, SearchIcon } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogTitle } from "@/components/ui/dialog";
import CopyButton, { CommandLine } from "@/components/CopyButton";
import { REPO, label, skillInstall, uvxInstall, type Catalog as CatalogData, type Skill } from "@/lib/site";
import { cn } from "@/lib/utils";

const PAGE = 18;
type Group = "cat" | "bundle" | "origin";
type Filters = Record<Group, string>;
const ALL: Filters = { cat: "all", bundle: "all", origin: "all" };

function inBundle(data: CatalogData, id: string) {
  const b = data.bundles[id];
  if (!b) return () => true;
  const cats = new Set(b.categories ?? []);
  const names = new Set(b.skills ?? []);
  return (s: Skill) => cats.has(s.category) || names.has(s.name);
}

export default function Catalog({ initialData }: { initialData?: CatalogData }) {
  const [data, setData] = useState<CatalogData | null>(initialData ?? null);
  const [failed, setFailed] = useState(false);
  const [q, setQ] = useState("");
  const [f, setF] = useState<Filters>(ALL);
  const [sort, setSort] = useState<"az" | "field">("az");
  const [shown, setShown] = useState(PAGE);
  const [open, setOpen] = useState<Skill | null>(null);
  const search = useRef<HTMLInputElement>(null);
  // Focus lands on the top of the dialog, not the first copy button (which would scroll a tall dialog on phones).
  const dialogTop = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!data) {
      fetch("/skills.json")
        .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
        .then(setData)
        .catch(() => setFailed(true));
    }
  }, [data]);

  // The island hydrates when the browser is idle, so a visitor can type into the server-rendered
  // search box first. Pick that text up instead of dropping it.
  useEffect(() => {
    const typed = search.current?.value;
    if (typed) setQ(typed);
  }, []);

  // `/` focuses search (no animation: it is used constantly).
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = document.activeElement?.tagName;
      if (e.key === "/" && t !== "INPUT" && t !== "TEXTAREA" && !open) {
        e.preventDefault();
        search.current?.focus();
        search.current?.select();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  // Deep links: /#<skill-name> opens that skill.
  const fromHash = useCallback(() => {
    if (!data) return;
    let h = "";
    try { h = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const s = data.skills.find((x) => x.name === h);
    if (s) setOpen(s);
  }, [data]);
  useEffect(() => {
    fromHash();
    window.addEventListener("hashchange", fromHash);
    return () => window.removeEventListener("hashchange", fromHash);
  }, [fromHash]);

  // Smooth scroll pauses while the dialog owns the page.
  useEffect(() => {
    const l = window.__lenis;
    if (!l) return;
    open ? l.stop() : l.start();
  }, [open]);

  const list = useMemo(() => {
    if (!data) return [];
    let out = data.skills;
    if (f.bundle !== "all") out = out.filter(inBundle(data, f.bundle));
    if (f.cat !== "all") out = out.filter((s) => s.category === f.cat);
    if (f.origin !== "all") out = out.filter((s) => s.origin === f.origin);
    const t = q.trim().toLowerCase();
    if (t) {
      const words = t.split(/\s+/);
      out = out.filter((s) => {
        const hay = `${s.name} ${s.category} ${s.description} ${(s.tags ?? []).join(" ")}`.toLowerCase();
        return words.every((w) => hay.includes(w));
      });
    }
    return [...out].sort((a, b) => {
      if (t) {
        const an = a.name.includes(t) ? 0 : 1;
        const bn = b.name.includes(t) ? 0 : 1;
        if (an !== bn) return an - bn;
      }
      if (sort === "field" && a.category !== b.category) return a.category.localeCompare(b.category);
      return a.name.localeCompare(b.name);
    });
  }, [data, f, q, sort]);

  const pick = (g: Group, v: string) => {
    setF((cur) => ({ ...cur, [g]: v }));
    setShown(PAGE);
  };
  const filtered = q !== "" || f.cat !== "all" || f.bundle !== "all" || f.origin !== "all";

  const openSkill = (s: Skill) => {
    setOpen(s);
    history.replaceState(null, "", "#" + encodeURIComponent(s.name));
  };
  const closeSkill = (o: boolean) => {
    if (o) return;
    setOpen(null);
    if (location.hash) history.replaceState(null, "", location.pathname + "#catalog");
  };

  const total = data?.skills.length ?? 0;
  const cats = data?.categories ?? [];
  const half = Math.ceil((cats.length + 1) / 2);
  const original = data?.skills.filter((s) => s.origin === "original").length ?? 0;

  return (
    <div className="overflow-hidden rounded-2xl bg-background shadow-[0_1px_2px_rgba(0,0,0,.05),0_28px_70px_-30px_rgba(0,0,0,.28)] ring-1 ring-border">
      {/* Window bar */}
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3.5 sm:px-6">
        <img src="/brand/kalaris-mark-26.webp" srcSet="/brand/kalaris-mark-26.webp 1x, /brand/kalaris-mark-52.webp 2x" alt="" width={26} height={26} className="size-[26px]" />
        <div className="flex gap-4 font-mono text-[13px]">
          <span className="text-foreground">Skills</span>
          <a href="/evals" className="text-muted-foreground transition-colors duration-150 [@media(hover:hover)]:hover:text-foreground">Evals</a>
        </div>
        <label className="relative order-3 w-full sm:order-none sm:mx-auto sm:w-auto sm:max-w-[420px] sm:flex-1">
          <span className="sr-only">Search skills</span>
          <SearchIcon className="pointer-events-none absolute top-1/2 left-3.5 size-3.5 -translate-y-1/2 text-faint" />
          <Input
            ref={search}
            type="search"
            value={q}
            onChange={(e) => { setQ(e.target.value); setShown(PAGE); }}
            placeholder="Search skills, tags, fields"
            autoComplete="off"
            spellCheck={false}
            className="h-9 rounded-full border-transparent bg-muted pr-10 pl-9 font-mono text-[13px] shadow-none focus-visible:border-foreground focus-visible:bg-background focus-visible:ring-0"
          />
          <kbd className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 rounded-[5px] border border-input bg-background px-1.5 font-mono text-[11px] leading-[18px] text-faint">/</kbd>
        </label>
        <a href="/skills.json" className="ml-auto font-mono text-[12px] text-muted-foreground sm:ml-0 [@media(hover:hover)]:hover:text-foreground">skills.json</a>
      </div>

      {/* Filter menu: the reference's four-column category board */}
      <div className="grid grid-cols-1 gap-5 border-t px-4 pt-5 pb-6 sm:px-6 md:grid-cols-4 md:gap-7 md:px-8 md:pt-6 md:pb-8">
        <MenuGroup title="Fields" items={[["all", "All fields", total], ...cats.slice(0, half - 1).map((c) => [c.id, label(c.id), c.count] as const)]} group="cat" value={f.cat} onPick={pick} />
        <MenuGroup title="" items={cats.slice(half - 1).map((c) => [c.id, label(c.id), c.count] as const)} group="cat" value={f.cat} onPick={pick} hideTitleMobile />
        <MenuGroup title="Bundles" items={[["all", "Everything", total], ...Object.keys(data?.bundles ?? {}).map((b) => [b, label(b), data!.skills.filter(inBundle(data!, b)).length] as const)]} group="bundle" value={f.bundle} onPick={pick} />
        <MenuGroup title="Origin" items={[["all", "All skills", total], ["original", "Original", original], ["adapted", "Adapted", total - original]]} group="origin" value={f.origin} onPick={pick} />
      </div>

      {/* Results bar */}
      <div className="flex items-center gap-5 border-t px-4 py-3 font-mono text-[12px] text-muted-foreground sm:px-6 md:px-8">
        {(["az", "field"] as const).map((k) => (
          <button
            key={k}
            type="button"
            aria-pressed={sort === k}
            onClick={() => setSort(k)}
            className={cn("border-b pb-0.5", sort === k ? "border-foreground text-foreground" : "border-transparent [@media(hover:hover)]:hover:text-foreground")}
          >
            {k === "az" ? "A to Z" : "By field"}
          </button>
        ))}
        {filtered && (
          <button type="button" onClick={() => { setQ(""); setF(ALL); setShown(PAGE); }} className="text-foreground underline underline-offset-4">
            Clear
          </button>
        )}
        <span className="tabular ml-auto" aria-live="polite">{data ? `${list.length} of ${total}` : "Loading…"}</span>
      </div>

      {/* Skills */}
      <ul className="grid grid-cols-1 border-t sm:grid-cols-2 lg:grid-cols-3">
        {failed && <li className="col-span-full px-6 py-16 text-center text-sm text-muted-foreground">The catalog could not load. Read <a className="underline" href="/skills.json">skills.json</a> directly.</li>}
        {!data && !failed && Array.from({ length: 6 }, (_, i) => (
          <li key={i} className="h-[188px] border-b p-6 sm:border-r"><div className="h-3 w-24 rounded bg-muted" /><div className="mt-4 h-4 w-40 rounded bg-muted" /><div className="mt-4 h-10 rounded bg-muted/70" /></li>
        ))}
        {data && list.length === 0 && (
          <li className="col-span-full px-6 py-16 text-center">
            <p className="font-mono text-[15px]">No skills match “{q}”.</p>
            <p className="mt-1 text-sm text-muted-foreground">Try a broader word, or clear the filters.</p>
          </li>
        )}
        {list.slice(0, shown).map((s) => (
          <li key={s.name} className="group relative flex min-w-0 flex-col gap-2.5 border-b p-5 transition-colors duration-150 sm:border-r sm:p-6 sm:[&:nth-child(2n)]:border-r-0 lg:[&:nth-child(2n)]:border-r lg:[&:nth-child(3n)]:border-r-0 [@media(hover:hover)]:hover:bg-frame">
            <span className="font-mono text-[11px] text-muted-foreground">{label(s.category)}</span>
            <a
              href={`/skills/${encodeURIComponent(s.name)}`}
              onClick={(e) => {
                if (!e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey && e.button === 0) {
                  e.preventDefault();
                  openSkill(s);
                }
              }}
              className="text-left font-mono text-[15px] leading-snug font-medium tracking-[-0.01em] after:absolute after:inset-0 after:content-[''] focus:outline-none hover:underline"
            >
              {s.name}
            </a>
            <p className="line-clamp-3 text-[13.5px] leading-relaxed text-muted-foreground">{s.description}</p>
            <div className="relative z-10 mt-auto flex h-8 items-center gap-2 rounded-full bg-muted pr-1 pl-3 font-mono text-[11px] text-foreground/75">
              <code className="min-w-0 flex-1 truncate">{skillInstall(s.name)}</code>
              <CopyButton text={skillInstall(s.name)} label={`Copy install command for ${s.name}`} className="size-6" />
            </div>
          </li>
        ))}
      </ul>
      {list.length > shown && (
        <div className="flex justify-center p-5">
          <Button variant="secondary" className="h-9 rounded-full px-4 font-mono text-[13px]" onClick={() => setShown((n) => n + PAGE)}>
            Show more <span className="tabular text-muted-foreground">{list.length - shown} left</span>
          </Button>
        </div>
      )}

      <Dialog open={!!open} onOpenChange={closeSkill}>
        <DialogContent initialFocus={dialogTop} className="max-h-[86vh] gap-0 overflow-y-auto rounded-2xl p-0 sm:max-w-[620px]">
          {open && (
            <div ref={dialogTop} tabIndex={-1} className="p-6 outline-none sm:p-8">
              <DialogTitle className="pr-10 font-mono text-2xl font-semibold tracking-[-0.03em] [overflow-wrap:anywhere]">{open.name}</DialogTitle>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {[label(open.category), `v${open.version ?? "1.0"}`, open.origin === "original" ? "Original" : "Adapted", open.license ?? "MIT"].map((t) => (
                  <Badge key={t} variant="secondary" className="h-6 rounded-full px-2.5 font-mono text-[11px] font-normal">{t}</Badge>
                ))}
              </div>
              <DialogDescription className="mt-5 text-[15px] leading-relaxed text-foreground/80">{open.description}</DialogDescription>
              <dl className="mt-5 grid grid-cols-[96px_1fr] gap-x-4 gap-y-2 text-[13px]">
                <dt className="font-mono text-muted-foreground">Tags</dt>
                <dd className="[overflow-wrap:anywhere]">{open.tags?.length ? open.tags.join(", ") : "None"}</dd>
                <dt className="font-mono text-muted-foreground">Needs</dt>
                <dd className="text-foreground/80 [overflow-wrap:anywhere]">{open.compatibility ?? "Any agent that supports the Agent Skills format."}</dd>
              </dl>
              <h3 className="mt-7 mb-2.5 font-mono text-[12px] font-normal text-muted-foreground">Install</h3>
              <div className="grid gap-2">
                <CommandLine tone="ink" text={skillInstall(open.name)} />
                <CommandLine tone="ink" text={uvxInstall(open.name)} />
              </div>
              <div className="mt-6 flex flex-wrap gap-2">
                <Button nativeButton={false} className="h-9 rounded-full px-4 font-mono text-[13px]" render={<a href={`/skills/${encodeURIComponent(open.name)}`} />}>
                  Skill page <ArrowUpRightIcon />
                </Button>
                <Button nativeButton={false} variant="secondary" className="h-9 rounded-full px-4 font-mono text-[13px]" render={<a href={`${REPO}/blob/main/${open.path}/SKILL.md`} rel="noopener" target="_blank" />}>
                  Read SKILL.md
                </Button>
                <Button nativeButton={false} variant="secondary" className="h-9 rounded-full px-4 font-mono text-[13px]" render={<a href={`/evals#${encodeURIComponent(open.name)}`} />}>
                  See its evals
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}

function MenuGroup({
  title, items, group, value, onPick, hideTitleMobile,
}: {
  title: string;
  items: (readonly [string, string, number])[];
  group: Group;
  value: string;
  onPick: (g: Group, v: string) => void;
  hideTitleMobile?: boolean;
}) {
  return (
    <div className={cn("min-w-0", hideTitleMobile && "-mt-3 md:mt-0")}>
      {title ? (
        <h2 className="mb-2.5 h-4 font-mono text-[11px] font-normal text-muted-foreground">{title}</h2>
      ) : (
        <div aria-hidden="true" className="mb-2.5 hidden h-4 md:block" />
      )}
      <ul data-lenis-prevent className="-mx-4 flex gap-1.5 overflow-x-auto px-4 pb-1 [scrollbar-width:none] md:mx-0 md:block md:overflow-visible md:p-0">
        {items.map(([v, text, n]) => {
          const on = value === v;
          return (
            <li key={v} className="shrink-0">
              <button
                type="button"
                aria-pressed={on}
                onClick={() => onPick(group, v)}
                className={cn(
                  "inline-flex items-baseline gap-2 rounded-full px-3 py-1.5 text-left text-[13px] font-medium tracking-[-0.01em] whitespace-nowrap transition-colors duration-150 md:rounded-none md:px-0 md:py-[3px] md:text-[15px]",
                  on ? "bg-foreground text-background md:bg-transparent md:text-foreground" : "bg-muted text-muted-foreground md:bg-transparent [@media(hover:hover)]:hover:text-foreground",
                )}
              >
                {text}
                <span className={cn("tabular font-mono text-[11px] font-normal", on ? "opacity-70 md:text-muted-foreground md:opacity-100" : "text-faint")}>{n}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
