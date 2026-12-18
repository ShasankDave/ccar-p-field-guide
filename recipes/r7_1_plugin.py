"""7.1 Generate a plugin, a marketplace and managed settings, then validate the set.

Files go to a temporary folder. Pass a path to keep them:
    python recipes/r7_1_plugin.py ./release-kit
"""
import json
import pathlib
import sys
import tempfile

from _kit import check, table

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="release-kit-"))
REPO = "example-org/claude-plugins"

FILES = {
    "plugins/release/.claude-plugin/plugin.json": {
        "name": "release", "description": "Checks and steps for shipping a service.",
        "version": "1.0.0", "author": {"name": "Platform team"}},
    "plugins/release/skills/release/SKILL.md": (
        "---\nname: release\ndescription: Prepare a service release. Use when someone asks to ship, "
        "tag or release a service.\n---\n\n1. Run the test suite.\n2. Write release notes from merged changes.\n"
        "3. Open a release pull request. A person merges it.\n"),
    "plugins/release/agents/notes-writer.md": (
        "---\nname: notes-writer\ndescription: Writes release notes from a list of merged changes.\n"
        "tools: Read, Grep, Glob\n---\n\nWrite one plain sentence per change. Link each change.\n"),
    ".claude-plugin/marketplace.json": {
        "name": "example-org", "owner": {"name": "Platform team"},
        "plugins": [{"name": "release", "description": "Ship a service safely.", "source": "./plugins/release"}]},
    "managed-settings.json": {
        "strictKnownMarketplaces": [{"source": "github", "repo": REPO}],
        "extraKnownMarketplaces": {"example-org": {"source": {"source": "github", "repo": REPO}}},
        "enabledPlugins": {"release@example-org": True},
        "allowManagedHooksOnly": True,
        "permissions": {"disableBypassPermissionsMode": "disable", "deny": ["Bash(git push --force *)"]}},
}
for name, body in FILES.items():
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body if isinstance(body, str) else json.dumps(body, indent=2) + "\n")

table(("file", "bytes"), [(str(p.relative_to(root)), p.stat().st_size) for p in sorted(root.rglob("*")) if p.is_file()])
market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
settings = json.loads((root / "managed-settings.json").read_text())
for plugin in market["plugins"]:
    manifest = json.loads((root / plugin["source"] / ".claude-plugin/plugin.json").read_text())
    check(manifest["name"] == plugin["name"], "the marketplace entry points at a real plugin with the same name")
check(len(settings["strictKnownMarketplaces"]) == 1, "only the internal marketplace is allowed")
check("permissionMode" not in FILES["plugins/release/agents/notes-writer.md"], "no permissionMode in a plugin agent: it would be ignored")

table(("control", "decided by"), [
    ("marketplace sources, bypass mode, hooks", "organization, in managed settings"),
    ("plugin content and version", "platform team, by review"),
    ("project conventions in CLAUDE.md", "each team"),
])
print(f"  files written to {root}")
