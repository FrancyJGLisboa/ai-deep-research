#!/usr/bin/env python3
"""AI Deep Research — Cross-platform installer.

Detects AI coding tools (Claude Code, OpenCode, Copilot, Cursor, Gemini CLI,
Codex CLI, Windsurf, Roo Code, Cline, Kilo Code) and installs skills, agents,
and strategy modules to the correct locations.

Also installs to ~/.agents/skills/ (the universal cross-tool path) so that any
tool that follows the agentskills.io convention picks up the skills automatically.

Works on Windows, macOS, and Linux.  Requires Python 3.8+.
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

# ── Paths relative to this script ────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
SKILLS_SRC = SCRIPT_DIR / "skills"
TEMPLATE = SCRIPT_DIR / "agents" / "web-search-agent.template.md"
MODULES_SRC = SCRIPT_DIR / "agents" / "web-search-modules"
TOOLS_DIR = SCRIPT_DIR / "tools"

HOME = Path.home()
IS_WINDOWS = platform.system() == "Windows"

# ── Colored output (works on modern Windows 10+ too) ─────────────────────────

def _supports_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if IS_WINDOWS:
        os.system("")  # enable ANSI on Windows 10+
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

_COLOR = _supports_color()

def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOR else text

def info(msg: str)  -> None: print(f"{_c('0;36', '[info]')}  {msg}")
def ok(msg: str)    -> None: print(f"{_c('0;32', '[ok]')}    {msg}")
def warn(msg: str)  -> None: print(f"{_c('1;33', '[warn]')}  {msg}")
def err(msg: str)   -> None: print(f"{_c('0;31', '[error]')} {msg}", file=sys.stderr)

# ── Tool registry ────────────────────────────────────────────────────────────

def _opencode_config() -> Path:
    """Return the OpenCode config root, respecting XDG / APPDATA."""
    if IS_WINDOWS:
        base = Path(os.environ.get("APPDATA", HOME / "AppData" / "Roaming"))
        return base / "opencode"
    return HOME / ".config" / "opencode"


# Tools that support the web-search-agent (have an agents/ directory concept)
_AGENT_TOOLS = {"claude-code", "opencode", "copilot", "cursor"}


def _tool_paths(tool: str) -> dict:
    """Return a dict of dest paths + reference strings for *tool*.

    Tools that support agents get skills_dest + agent_dest + modules_dest.
    Skills-only tools get just skills_dest.
    """
    paths = {
        # ── Tools with agent support ─────────────────────────────────────
        "claude-code": {
            "skills_dest":  HOME / ".claude" / "skills",
            "agent_dest":   HOME / ".claude" / "agents" / "web-search-agent.md",
            "modules_dest": HOME / ".claude" / "agents" / "web-search-modules",
            "frontmatter":  TOOLS_DIR / "claude-code.frontmatter.yaml",
            "modules_ref":  "~/.claude/agents/web-search-modules/",
            "skills_ref":   "~/.claude/skills",
        },
        "opencode": {
            "skills_dest":  HOME / ".claude" / "skills",  # shared with Claude Code
            "agent_dest":   _opencode_config() / "agents" / "web-search.md",
            "modules_dest": _opencode_config() / "agents" / "web-search-modules",
            "frontmatter":  TOOLS_DIR / "opencode.frontmatter.yaml",
            "modules_ref":  str(_opencode_config() / "agents" / "web-search-modules").replace(str(HOME), "~") + "/",
            "skills_ref":   "~/.claude/skills",
        },
        "copilot": {
            "skills_dest":  HOME / ".copilot" / "skills",
            "agent_dest":   HOME / ".copilot" / "agents" / "web-search-agent.agent.md",
            "modules_dest": HOME / ".copilot" / "agents" / "web-search-modules",
            "frontmatter":  TOOLS_DIR / "copilot.frontmatter.yaml",
            "modules_ref":  "~/.copilot/agents/web-search-modules/",
            "skills_ref":   "~/.copilot/skills",
        },
        "cursor": {
            "skills_dest":  HOME / ".cursor" / "skills",
            "agent_dest":   HOME / ".cursor" / "agents" / "web-search-agent.md",
            "modules_dest": HOME / ".cursor" / "agents" / "web-search-modules",
            "frontmatter":  TOOLS_DIR / "cursor.frontmatter.yaml",
            "modules_ref":  "~/.cursor/agents/web-search-modules/",
            "skills_ref":   "~/.cursor/skills",
        },
        # ── Skills-only tools ────────────────────────────────────────────
        "gemini-cli": {
            "skills_dest":  HOME / ".gemini" / "skills",
            "skills_ref":   "~/.gemini/skills",
        },
        "codex-cli": {
            "skills_dest":  HOME / ".agents" / "skills",
            "skills_ref":   "~/.agents/skills",
        },
        "windsurf": {
            "skills_dest":  HOME / ".codeium" / "windsurf" / "skills",
            "skills_ref":   "~/.codeium/windsurf/skills",
        },
        "roo-code": {
            "skills_dest":  HOME / ".roo" / "skills",
            "skills_ref":   "~/.roo/skills",
        },
        "cline": {
            "skills_dest":  HOME / ".cline" / "skills",
            "skills_ref":   "~/.cline/skills",
        },
        "kilo-code": {
            "skills_dest":  HOME / ".kilocode" / "skills",
            "skills_ref":   "~/.kilocode/skills",
        },
        # ── Universal cross-tool path ────────────────────────────────────
        "agents-universal": {
            "skills_dest":  HOME / ".agents" / "skills",
            "skills_ref":   "~/.agents/skills",
        },
    }
    return paths[tool]


# ── Detection ────────────────────────────────────────────────────────────────

def _cmd_exists(name: str) -> bool:
    return shutil.which(name) is not None


def detect_tools() -> list[str]:
    found = []
    # Claude Code
    if (HOME / ".claude").is_dir() or _cmd_exists("claude"):
        found.append("claude-code")
    # OpenCode
    if _opencode_config().is_dir() or _cmd_exists("opencode"):
        found.append("opencode")
    # Copilot CLI / VS Code Copilot
    if (HOME / ".copilot").is_dir() or _cmd_exists("copilot"):
        found.append("copilot")
    # Cursor
    if (HOME / ".cursor").is_dir() or _cmd_exists("cursor"):
        found.append("cursor")
    # Gemini CLI
    if (HOME / ".gemini").is_dir() or _cmd_exists("gemini"):
        found.append("gemini-cli")
    # Codex CLI
    if (HOME / ".codex").is_dir() or _cmd_exists("codex"):
        found.append("codex-cli")
    # Windsurf
    if (HOME / ".codeium").is_dir() or _cmd_exists("windsurf"):
        found.append("windsurf")
    # Roo Code (VS Code extension — check config dir)
    if (HOME / ".roo").is_dir():
        found.append("roo-code")
    # Cline (VS Code extension — check config dir)
    if (HOME / ".cline").is_dir():
        found.append("cline")
    # Kilo Code (VS Code/JetBrains extension — check config dir)
    if (HOME / ".kilocode").is_dir():
        found.append("kilo-code")
    return found


# ── Install / Uninstall ─────────────────────────────────────────────────────

def _install_skills(tool: str, p: dict) -> None:
    """Copy skill directories to the tool's skills_dest."""
    p["skills_dest"].mkdir(parents=True, exist_ok=True)
    for skill_dir in sorted(SKILLS_SRC.iterdir()):
        if not skill_dir.is_dir():
            continue
        dest_dir = p["skills_dest"] / skill_dir.name
        dest_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(skill_dir.iterdir()):
            if not f.is_file():
                continue
            if f.name == "SKILL.md":
                text = f.read_text(encoding="utf-8").replace("__SKILLS_DIR__", p["skills_ref"])
                (dest_dir / f.name).write_text(text, encoding="utf-8")
            else:
                shutil.copy2(f, dest_dir / f.name)
    ok(f"Skills  -> {p['skills_dest']}")


def _generate_agent(frontmatter: Path, template: Path, modules_ref: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fm_text = frontmatter.read_text(encoding="utf-8")
    body = template.read_text(encoding="utf-8").replace("__MODULES_DIR__", modules_ref)
    dest.write_text(f"---\n{fm_text}---\n\n{body}", encoding="utf-8")


def install_tool(tool: str) -> None:
    p = _tool_paths(tool)
    info(f"Installing for {tool} ...")

    # Skills (all tools)
    _install_skills(tool, p)

    # Agent + Modules (only tools that support them)
    if tool in _AGENT_TOOLS:
        _generate_agent(p["frontmatter"], TEMPLATE, p["modules_ref"], p["agent_dest"])
        ok(f"Agent   -> {p['agent_dest']}")

        p["modules_dest"].mkdir(parents=True, exist_ok=True)
        for f in sorted(MODULES_SRC.glob("*.md")):
            shutil.copy2(f, p["modules_dest"] / f.name)
        ok(f"Modules -> {p['modules_dest']}")


def uninstall_tool(tool: str) -> None:
    p = _tool_paths(tool)
    info(f"Uninstalling for {tool} ...")

    # Skills — only remove dirs that match our source skill names
    for skill_dir in sorted(SKILLS_SRC.iterdir()):
        if not skill_dir.is_dir():
            continue
        target = p["skills_dest"] / skill_dir.name
        if target.is_dir():
            shutil.rmtree(target)
            ok(f"Removed {target}")

    # Agent + Modules (only tools that have them)
    if tool in _AGENT_TOOLS:
        if p["agent_dest"].is_file():
            p["agent_dest"].unlink()
            ok(f"Removed {p['agent_dest']}")

        if p["modules_dest"].is_dir():
            shutil.rmtree(p["modules_dest"])
            ok(f"Removed {p['modules_dest']}")


# ── pyyaml check ─────────────────────────────────────────────────────────────

def _yaml_importable() -> bool:
    """Check if pyyaml is importable by any python the agents might use."""
    # Direct check: fastest path
    try:
        import yaml  # noqa: F401
        return True
    except ImportError:
        pass
    # Also try other pythons on PATH and uv run (which uses the active venv)
    for args in [
        ["python3", "-c", "import yaml"],
        ["python", "-c", "import yaml"],
    ]:
        try:
            subprocess.run(args, check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
    # Check if uv can resolve it (covers venvs managed by uv)
    if shutil.which("uv"):
        try:
            subprocess.run(
                ["uv", "run", "python", "-c", "import yaml"],
                check=True, capture_output=True,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
    return False


def check_pyyaml() -> None:
    if _yaml_importable():
        ok("pyyaml is installed")
        return

    warn("pyyaml is not installed (required by validate_json.py)")
    try:
        ans = input("Install pyyaml now? [Y/n] ").strip()
    except EOFError:
        ans = "y"

    if ans.lower().startswith("n"):
        warn("Skipping pyyaml install. validate_json.py will not work without it.")
        return

    # Try multiple strategies in order of preference:
    #   1. uv pip install (respects active venv, avoids PEP 668)
    #   2. pip install --user (per-user, avoids PEP 668)
    #   3. pip install (system-wide, may fail on PEP 668 systems)
    install_cmds = [
        (["uv", "pip", "install", "pyyaml"], "uv"),
        ([sys.executable, "-m", "pip", "install", "--user", "pyyaml"], "pip --user"),
        (["pip3", "install", "--user", "pyyaml"], "pip3 --user"),
        ([sys.executable, "-m", "pip", "install", "pyyaml"], "pip"),
    ]
    for args, label in install_cmds:
        if not shutil.which(args[0]):
            continue
        try:
            subprocess.run(args, check=True, capture_output=True)
            ok(f"pyyaml installed (via {label})")
            return
        except subprocess.CalledProcessError:
            continue

    err("Could not install pyyaml automatically.")
    info("Please install it manually:")
    info("  pip install --user pyyaml")
    info("  # or: uv pip install pyyaml")
    info("  # or: brew install python-pyyaml  (macOS)")


# ── Interactive picker ───────────────────────────────────────────────────────

ALL_TOOLS = [
    "claude-code", "opencode", "copilot", "cursor",
    "gemini-cli", "codex-cli", "windsurf",
    "roo-code", "cline", "kilo-code",
]

_TOOL_LABELS = {
    "claude-code": "Claude Code",
    "opencode":    "OpenCode",
    "copilot":     "Copilot (CLI & VS Code)",
    "cursor":      "Cursor",
    "gemini-cli":  "Gemini CLI",
    "codex-cli":   "Codex CLI (OpenAI)",
    "windsurf":    "Windsurf",
    "roo-code":    "Roo Code",
    "cline":       "Cline",
    "kilo-code":   "Kilo Code",
}

def pick_tools() -> list[str]:
    print()
    print("No supported tools auto-detected. Select which to install for:")
    for i, tool in enumerate(ALL_TOOLS, 1):
        print(f"  {i:2d}) {_TOOL_LABELS[tool]}")
    print(f"  {len(ALL_TOOLS) + 1:2d}) All")
    print(f"   0) Cancel")
    print()
    try:
        choices = input("Choice (comma-separated, e.g. 1,3,5): ").strip()
    except EOFError:
        sys.exit(0)

    selected = []
    all_choice = str(len(ALL_TOOLS) + 1)
    for c in choices.replace(",", " ").split():
        c = c.strip()
        if c == "0":
            print("Cancelled.")
            sys.exit(0)
        if c == all_choice:
            return list(ALL_TOOLS)
        try:
            idx = int(c) - 1
        except ValueError:
            continue
        if 0 <= idx < len(ALL_TOOLS):
            selected.append(ALL_TOOLS[idx])

    if not selected:
        err("No tools selected.")
        sys.exit(1)
    return selected


# ── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Install Deep Research skills for AI coding tools.",
    )
    parser.add_argument(
        "--uninstall", action="store_true",
        help="Remove previously installed skills, agents, and modules",
    )
    args = parser.parse_args()

    print()
    print("+" + "=" * 44 + "+")
    print("|   AI Deep Research Installer               |")
    print("+" + "=" * 44 + "+")
    print()

    detected = detect_tools()

    if not detected:
        if args.uninstall:
            warn("No tools detected. Nothing to uninstall.")
            sys.exit(0)
        detected = pick_tools()

    labels = [_TOOL_LABELS.get(t, t) for t in detected]
    info(f"Detected tools: {', '.join(labels)}")
    print()

    for tool in detected:
        if args.uninstall:
            uninstall_tool(tool)
        else:
            install_tool(tool)
        print()

    # Always install to the universal cross-tool path (~/.agents/skills/)
    # unless codex-cli already covers it (same path)
    if not args.uninstall:
        if "codex-cli" not in detected:
            info("Installing to universal cross-tool path ...")
            _install_skills("agents-universal", _tool_paths("agents-universal"))
            print()

        check_pyyaml()
        print()
        ok("Installation complete!")
        print()
        info("Installed to tool-specific paths + ~/.agents/skills/ (universal)")
        info("")
        info("Quick start:")
        info("  1. Open your AI coding tool")
        info("  2. Run /research <topic> to generate a research outline")
        info("  3. Run /research-deep to start deep research")
        info("  4. Run /research-report to generate a detailed report")
        info("  5. Run /research-explain to generate a plain-language briefing")
        info("  6. Run /research-visualize to generate Excalidraw diagrams")
        print()
        info(f"To uninstall: python {__file__} --uninstall")
    else:
        # Also clean the universal path
        if "codex-cli" not in detected:
            uninstall_tool("agents-universal")
        print()
        ok("Uninstall complete!")


if __name__ == "__main__":
    main()
