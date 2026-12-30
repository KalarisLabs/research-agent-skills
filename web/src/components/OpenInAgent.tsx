// The agent list as buttons. A click opens the agent on the visitor's computer with the prompt
// typed in, or copies what is needed to start it. Nothing is ever sent without the visitor.
// Links are real hrefs, so they also work before this island loads.
import type { MouseEvent } from "react";
import { toast } from "sonner";
import { ArrowUpRightIcon, CopyIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import { AGENTS, OPEN_PROMPT, type Agent } from "@/lib/site";

// `navigator.clipboard` is missing in some browsers, which throws instead of rejecting.
async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}

async function start(event: MouseEvent, agent: Agent, prompt: string) {
  const get = { label: `Get ${agent.name}`, onClick: () => window.open(agent.get, "_blank", "noopener") };
  const failed = () => toast.error("Copy failed. Use the commands on this page instead.");
  // Phones and tablets have no desktop agents: an app link there only shows a browser error.
  if (window.matchMedia("(pointer: coarse)").matches) {
    event.preventDefault();
    if (!(await copy(prompt))) return failed();
    toast("Prompt copied", { description: `${agent.name} runs on a computer. Paste this prompt there.` });
    return;
  }
  if (!agent.link) {
    if (!(await copy(agent.command?.(prompt) ?? prompt))) return failed();
    toast(agent.command ? "Command copied" : "Prompt copied", {
      description: agent.id === "gemini-cli"
        ? "Gemini CLI requires a supported API key or eligible organization account. Personal Google logins use Antigravity."
        : agent.command
          ? `Paste it in a terminal, in your project folder, to start ${agent.name}.`
          : `Start ${agent.start} in your project folder and paste it.`,
      action: agent.id === "gemini-cli"
        ? { label: "Open help", onClick: () => window.open("/open/gemini-cli", "_blank", "noopener") }
        : get,
      duration: 9000,
    });
    return;
  }
  const copied = await copy(prompt);
  toast(`Opening ${agent.name}`, {
    description: `The prompt is typed in, not sent.${copied ? " If nothing opens, it is on your clipboard too." : ""}`,
    action: get,
    duration: 9000,
  });
}

/** Takes the agent's id, not the agent: an Astro island cannot receive functions as props. */
export function AgentButton({ id, prompt = OPEN_PROMPT, label, className }: { id: string; prompt?: string; label?: string; className?: string }) {
  const agent = AGENTS.find((a) => a.id === id);
  if (!agent) return null;
  const style = cn(
    "flex h-9 cursor-pointer items-center gap-2 rounded-full bg-muted pr-3 pl-2.5 font-mono text-[12.5px] transition-[background-color,scale] duration-150 ease-out-strong active:scale-[0.97] [@media(hover:hover)]:hover:bg-accent",
    className,
  );
  const body = (
    <>
      <img src={agent.src} alt="" width={16} height={16} className={cn("size-4", agent.mono && "logo-mono")} />
      {label ?? agent.name}
      {agent.link ? <ArrowUpRightIcon aria-hidden="true" className="size-3 text-muted-foreground" /> : <CopyIcon aria-hidden="true" className="size-3 text-muted-foreground" />}
    </>
  );
  if (!agent.link) {
    const what = agent.command ? "Copy the command that starts" : "Copy the prompt for";
    return <button type="button" className={style} title={`${what} ${agent.name}`} aria-label={`${agent.name}: ${what.toLowerCase()} ${agent.name}`} onClick={(e) => start(e, agent, prompt)}>{body}</button>;
  }
  const href = agent.link(prompt);
  const web = href.startsWith("https:");
  return (
    <a className={style} href={href} target={web ? "_blank" : undefined} rel="noopener nofollow" title={`Open ${agent.name} with the install prompt`} aria-label={`${agent.name}: open with the install prompt`} onClick={(e) => start(e, agent, prompt)}>
      {body}
    </a>
  );
}

export default function OpenInAgent({ prompt = OPEN_PROMPT, className }: { prompt?: string; className?: string }) {
  return (
    <ul className={cn("flex flex-wrap gap-2", className)} aria-label="Open in an agent">
      {AGENTS.map((agent) => <li key={agent.id}><AgentButton id={agent.id} prompt={prompt} /></li>)}
    </ul>
  );
}
