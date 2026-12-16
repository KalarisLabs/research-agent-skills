// Install methods in a shadcn Tabs control, each shown as a terminal you can copy from.
// Switching tabs is instant (frequent, low-stakes): no panel animation.
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { copyText } from "@/components/CopyButton";
import { AGENT_PROMPT, INSTALL } from "@/lib/site";

type Line = { kind: "cmd" | "note" | "text"; text: string };
const METHODS: { id: string; tab: string; label: string; note: string; copy: string; lines: Line[] }[] = [
  {
    id: "sh", tab: "skills.sh", label: "Node.js 18+", note: "Opens a picker for skills and agents. No account.",
    copy: INSTALL, lines: [{ kind: "cmd", text: INSTALL }],
  },
  {
    id: "py", tab: "Python", label: "uv or pip", note: "No Node.js needed.",
    copy: "uvx research-agent-skills install citation-verification",
    lines: [
      { kind: "cmd", text: "uvx research-agent-skills install citation-verification" },
      { kind: "note", text: "or install into your Python environment" },
      { kind: "cmd", text: "pip install research-agent-skills" },
      { kind: "cmd", text: "research-agent-skills install --bundle research-essentials" },
    ],
  },
  {
    id: "cc", tab: "Claude Code", label: "Plugin marketplace", note: "Field bundles install as plugins.",
    copy: "/plugin marketplace add KalarisLabs/research-agent-skills",
    lines: [
      { kind: "text", text: "/plugin marketplace add KalarisLabs/research-agent-skills" },
      { kind: "text", text: "/plugin install biology-research@research-agent-skills" },
    ],
  },
  {
    id: "ask", tab: "Ask your agent", label: "Any agent", note: "Paste this into your agent and let it install.",
    copy: AGENT_PROMPT, lines: [{ kind: "text", text: AGENT_PROMPT }],
  },
];

export default function InstallTabs() {
  return (
    <Tabs defaultValue="sh" className="gap-3">
      <TabsList className="h-10 w-full justify-start overflow-x-auto rounded-full bg-muted p-1 sm:w-fit" data-lenis-prevent>
        {METHODS.map((m) => (
          <TabsTrigger key={m.id} value={m.id} className="h-8 flex-none rounded-full px-3.5 font-mono text-[12.5px] data-active:bg-background">
            {m.tab}
          </TabsTrigger>
        ))}
      </TabsList>
      {METHODS.map((m) => (
        <TabsContent key={m.id} value={m.id} keepMounted className="data-[hidden]:hidden">
          <div className="rounded-2xl bg-[#0a0a0a] p-5 text-[#ededed] ring-1 ring-white/10 sm:p-6">
            <div className="mb-5 flex items-center gap-1.5">
              <i className="size-2.5 rounded-full bg-white/15" /><i className="size-2.5 rounded-full bg-white/15" /><i className="size-2.5 rounded-full bg-white/15" />
              <span className="ml-auto font-mono text-[11px] text-white/45">{m.label}</span>
            </div>
            <pre className="font-mono text-[13px] leading-7 break-words whitespace-pre-wrap">
              {m.lines.map((l, i) => (
                <span key={i} className="block">
                  {l.kind === "cmd" && <span className="text-white/35 select-none">$ </span>}
                  {l.kind === "note" ? <span className="text-white/40"># {l.text}</span> : l.text}
                </span>
              ))}
            </pre>
            <div className="mt-6 flex items-center gap-3 border-t border-white/10 pt-4">
              <span className="text-[13px] text-white/55">{m.note}</span>
              <Button size="sm" className="ml-auto h-8 rounded-full bg-white px-3.5 font-mono text-[12px] text-black [@media(hover:hover)]:hover:bg-white/85" onClick={() => copyText(m.copy)}>
                Copy
              </Button>
            </div>
          </div>
        </TabsContent>
      ))}
    </Tabs>
  );
}
