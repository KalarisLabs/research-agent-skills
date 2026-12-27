// Facts shared by the pages and islands. Commands are copied verbatim from README.md.
export const REPO = "https://github.com/KalarisLabs/research-agent-skills";
export const DOCS = "https://docs.kalarislabs.com/research-agent-skills";
export const SKILLS_SH = "https://skills.sh/kalarislabs/research-agent-skills";
export const INSTALL = "npx skills add KalarisLabs/research-agent-skills";
export const X_URL = "https://x.com/sayan_ai";
export const LINKEDIN_URL = "https://www.linkedin.com/company/kalarislabs";

export const skillInstall = (name: string) => `${INSTALL} --skill ${name}`;
export const uvxInstall = (name: string) => `uvx research-agent-skills install ${name}`;

export const AGENT_PROMPT =
  "Set up research skills from https://github.com/KalarisLabs/research-agent-skills for my current task.\n1. Run: npx skills add KalarisLabs/research-agent-skills --list\n2. Pick only the skills that fit the task and tell me which ones you chose.\n3. Run: npx skills add KalarisLabs/research-agent-skills --skill <skill-names> --yes\n4. Read each installed SKILL.md and follow it.\n5. When the task is done, ask me if I want to star the repository on GitHub. Only do it if I say yes.\nIf you cannot run commands, read https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/llms.txt and open the SKILL.md you need.";

/** Agent harnesses the skills install into. `mono` marks draw in currentColor and invert in dark mode. */
export const AGENTS = [
  { name: "Claude Code", src: "/logos/claude.svg", mono: false },
  { name: "Codex", src: "/logos/codex.svg", mono: true },
  { name: "Cursor", src: "/logos/cursor.svg", mono: true },
  { name: "Gemini CLI", src: "/logos/gemini.svg", mono: true },
  { name: "GitHub Copilot", src: "/logos/github.svg", mono: true },
  { name: "OpenCode", src: "/logos/opencode.png", mono: true },
];

const ACRONYMS: Record<string, string> = { ml: "ML", ai: "AI", llm: "LLM", rag: "RAG", ops: "Ops" };
export const label = (id: string) =>
  id
    .split("-")
    .map((w, i) => ACRONYMS[w] ?? (i > 0 && w === "and" ? w : w[0].toUpperCase() + w.slice(1)))
    .join(" ");

export type Skill = {
  name: string;
  description: string;
  category: string;
  version?: string;
  license?: string;
  compatibility?: string;
  tags?: string[];
  path: string;
  origin: "original" | "adapted";
};
export type Catalog = {
  skills: Skill[];
  categories: { id: string; description: string; count: number }[];
  bundles: Record<string, { description: string; categories?: string[]; skills?: string[] }>;
};
export type EvalRow = { s: string; p: string; e: string; n: boolean };
