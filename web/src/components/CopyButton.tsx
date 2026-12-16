import { useState } from "react";
import { toast } from "sonner";
import { CheckIcon, CopyIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export async function copyText(text: string) {
  try {
    await navigator.clipboard.writeText(text);
    toast("Copied to clipboard", { description: text.length > 72 ? text.slice(0, 72) + "…" : text });
    return true;
  } catch {
    toast.error("Copy failed. Select the text and copy it instead.");
    return false;
  }
}

/** Icon button that copies `text`; the icon swaps to a check for a moment (no toast spam on repeat). */
export default function CopyButton({ text, label = "Copy command", className }: { text: string; label?: string; className?: string }) {
  const [done, setDone] = useState(false);
  return (
    <button
      type="button"
      aria-label={label}
      onClick={async (e) => {
        e.stopPropagation();
        if (await copyText(text)) {
          setDone(true);
          window.setTimeout(() => setDone(false), 1400);
        }
      }}
      className={cn(
        "grid size-7 shrink-0 place-items-center rounded-full text-muted-foreground transition-[color,background-color,scale] duration-150 ease-out-strong active:scale-[0.92] [@media(hover:hover)]:hover:bg-accent [@media(hover:hover)]:hover:text-foreground",
        done && "text-foreground",
        className,
      )}
    >
      {done ? <CheckIcon className="size-3.5" strokeWidth={2.4} /> : <CopyIcon className="size-3.5" />}
    </button>
  );
}

/** A command on one line with its copy button. */
export function CommandLine({ text, className, tone = "soft" }: { text: string; className?: string; tone?: "soft" | "ink" }) {
  return (
    <div
      className={cn(
        "flex h-10 min-w-0 items-center gap-2 rounded-full pr-1.5 pl-4 font-mono text-[12.5px]",
        tone === "soft" ? "bg-muted text-foreground/80" : "bg-[#0a0a0a] text-[#ededed] ring-1 ring-white/10",
        className,
      )}
    >
      <span aria-hidden="true" className={tone === "soft" ? "text-faint" : "text-white/40"}>$</span>
      <code className="min-w-0 flex-1 truncate">{text}</code>
      <CopyButton text={text} className={tone === "ink" ? "text-white/70 [@media(hover:hover)]:hover:bg-white/10 [@media(hover:hover)]:hover:text-white" : undefined} />
    </div>
  );
}
