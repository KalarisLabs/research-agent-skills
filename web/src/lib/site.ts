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

/** The set-up prompt for a session that starts from a link, where no task has been described yet. */
export const OPEN_PROMPT = `${AGENT_PROMPT}\nIf I have not told you my task yet, ask me what I am working on first.`;

export const skillPrompt = (name: string) =>
  `Install the ${name} research skill from ${REPO}.\n1. Run: ${skillInstall(name)} --yes\n2. Read the installed SKILL.md and follow it.\n3. Ask me what I want to use it for.\nIf you cannot run commands, read https://raw.githubusercontent.com/KalarisLabs/research-agent-skills/main/skills/${name}/SKILL.md instead.`;

/** Quotes a prompt for bash, zsh and PowerShell, on one line. Our prompts never contain a single quote. */
const quoted = (prompt: string) => `'${prompt.replaceAll("'", "’").replaceAll("\n", " ")}'`;
const q = encodeURIComponent;

/**
 * Agent harnesses the skills install into. `mono` marks draw in black and invert in dark mode.
 * How a click starts each one, checked against the maker's docs on 2026-12-29:
 *   link:    opens the app with the prompt typed in. None of them sends it until the user does.
 *   command: terminal agents have no link, so the click copies a command that starts them with the prompt.
 *   neither: no documented way to pass a prompt, so the click copies the prompt; `start` says where to paste it.
 */
export type Agent = {
  id: string;
  name: string;
  src: string;
  mono: boolean;
  /** Where to get it. */
  get: string;
  link?: (prompt: string) => string;
  command?: (prompt: string) => string;
  start?: string;
};
export const AGENTS: Agent[] = [
  // https://code.claude.com/docs/en/deep-links (prompt limit: 5,000 characters)
  { id: "claude-code", name: "Claude Code", src: "/logos/claude.svg", mono: false, get: "https://claude.com/product/claude-code", link: (p) => `claude-cli://open?q=${q(p)}` },
  // https://support.claude.com/en/articles/14729294-open-claude-desktop-with-a-link
  { id: "claude-desktop", name: "Claude Desktop", src: "/logos/claude.svg", mono: false, get: "https://claude.com/download", link: (p) => `claude://code/new?q=${q(p)}` },
  // https://learn.chatgpt.com/docs/reference/commands
  { id: "codex", name: "Codex", src: "/logos/codex.svg", mono: true, get: "https://chatgpt.com/codex", link: (p) => `codex://new?prompt=${q(p)}` },
  // https://docs.github.com/en/copilot/how-tos/github-copilot-app/open-with-deep-links
  { id: "github-copilot", name: "GitHub Copilot", src: "/logos/github.svg", mono: true, get: "https://github.com/features/copilot", link: (p) => `https://github.com/copilot/app/launch?open=${q(`ghapp://session/new?mode=interactive&prompt=${q(p)}`)}` },
  // Cursor was renamed on 2026-11-30 and kept its scheme: https://cursor.com/docs/reference/deeplinks
  { id: "grok-build", name: "Grok Build (Cursor)", src: "/logos/grok.svg", mono: true, get: "https://cursor.com/downloads", link: (p) => `cursor://anysphere.cursor-deeplink/prompt?text=${q(p)}` },
  // https://code.visualstudio.com/docs/configure/command-line
  { id: "vscode", name: "VS Code", src: "/logos/vscode.svg", mono: true, get: "https://code.visualstudio.com/download", link: (p) => `vscode://agents/new?prompt=${q(p)}` },
  // zed-industries/zed, crates/zed/src/zed/open_listener.rs, parse_agent_url
  { id: "zed", name: "Zed", src: "/logos/zed.svg", mono: true, get: "https://zed.dev/download", link: (p) => `zed://agent?prompt=${q(p)}` },
  { id: "antigravity", name: "Antigravity", src: "/logos/antigravity.svg", mono: true, get: "https://antigravity.google/download", command: (p) => `agy -i ${quoted(p)}` },
  { id: "gemini-cli", name: "Gemini CLI", src: "/logos/gemini.svg", mono: true, get: "https://geminicli.com", command: (p) => `gemini -i ${quoted(p)}` },
  { id: "devin", name: "Devin", src: "/logos/devin.svg", mono: true, get: "https://docs.devin.ai/cli", command: (p) => `devin -- ${quoted(p)}` },
  { id: "cline", name: "Cline", src: "/logos/cline.svg", mono: true, get: "https://cline.bot/cli", command: (p) => `cline ${quoted(p)}` },
  { id: "factory-droid", name: "Factory Droid", src: "/logos/factory.svg", mono: true, get: "https://factory.ai/product/cli", command: (p) => `droid ${quoted(p)}` },
  { id: "opencode", name: "OpenCode", src: "/logos/opencode.png", mono: true, get: "https://opencode.ai/download", start: "opencode" },
  { id: "kiro", name: "Kiro", src: "/logos/kiro.svg", mono: false, get: "https://kiro.dev/downloads", start: "Kiro" },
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
