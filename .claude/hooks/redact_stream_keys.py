"""Replace YouTube stream keys in what Claude's tools print with <KEY>.

GitHub masks only the secrets it knows, and a stream key is made fresh for every
broadcast, so a key that a command prints would end up in the public run log.

settings.json runs this two ways, because neither covers everything:
  PostToolUse   hides keys in any tool's result (Read, Grep, MCP...), but Claude Code
                doesn't let hooks change the output of a command that fails.
  SessionStart  makes every Bash command send its output through `--filter`, which
                covers the ones that fail.
Text without a key is left as it is.
"""
import json
import os
import re
import shlex
import sys

G = r"[a-z0-9]{4}"
KEY = re.compile(rf"(?<![A-Za-z0-9-])(?=[a-z-]*[0-9])(?=[0-9-]*[a-z]){G}(?:-{G}){{3,4}}(?![A-Za-z0-9-])")
URL = re.compile(r"(rtmps?://[^\s\"'<>\\]*?/live2/)(?=[\w-]*[0-9])[\w-]{8,}")

# Runs in Claude's shell before each command. On exit it waits for the filter to finish
# printing, up to 2 s in case a background program still holds the output open. `trap` is
# wrapped so that a command's own EXIT trap runs before that wait instead of replacing it.
SHELL = """
if [ -n "$BASH_VERSION" ] && [ -z "$_KEY_FILTER" ] && [ -x "@PYTHON@" ]; then
  _KEY_FILTER=1
  exec > >(exec "@PYTHON@" -u @SCRIPT@ --filter) 2>&1
  _key_filter_pid=$!
  _key_filter_wait() {
    [ "$BASHPID" = "$$" ] || return 0
    exec >&- 2>&-
    for _ in {1..40}; do kill -0 $_key_filter_pid 2>/dev/null || break; sleep 0.05; done
  }
  trap() {
    [ "$1" = "--" ] && shift
    if [ "$BASHPID" != "$$" ] || [ $# -lt 2 ] || [[ "$1" == -?* ]]; then builtin trap "$@"; return; fi
    local do=$1 sig
    for sig in "${@:2}"; do
      case $sig in
        0|EXIT|exit) [ "$do" = "-" ] && builtin trap _key_filter_wait EXIT || builtin trap "$do"$'\\n_key_filter_wait' EXIT ;;
        *) builtin trap -- "$do" "$sig" ;;
      esac
    done
  }
  builtin trap _key_filter_wait EXIT
fi
"""


def clean(value):
    if isinstance(value, str):
        return KEY.sub("<KEY>", URL.sub(r"\1<KEY>", value))
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    return value


def filter_stdin():
    for line in sys.stdin.buffer:
        text = line.decode("utf-8", "surrogateescape")
        sys.stdout.buffer.write(clean(text).encode("utf-8", "surrogateescape"))
        sys.stdout.buffer.flush()


def main():
    if "--filter" in sys.argv:
        return filter_stdin()
    event = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    if event["hook_event_name"] == "SessionStart":
        if os.environ.get("CLAUDE_ENV_FILE"):
            path = lambda p: p.replace("\\", "/")  # noqa: E731
            with open(os.environ["CLAUDE_ENV_FILE"], "a", newline="\n") as f:
                f.write(SHELL.replace("@PYTHON@", path(sys.executable)).replace(
                    "@SCRIPT@", shlex.quote(path(os.path.abspath(__file__)))))
    else:
        before = event.get("tool_response")
        after = clean(before)
        if after != before:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PostToolUse", "updatedToolOutput": after}}))


if __name__ == "__main__":
    main()
