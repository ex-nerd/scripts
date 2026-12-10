# Miscellaneous scripts

This repository contains a bunch of miscellaneous utility scripts that I find
useful in my daily life.

It also contains an SDK for [OpenNoodle](https://opennoodle.de/), which you can
read more about in [README.noodle.md](README.noodle.md)

## Shell helpers

TBD. I still haven't ported any of my random shell scripts over to this repository.

## Python

Python apps in `src/apps/` are installed to `~/.local/bin` via `mise run install`
where they are made available to the shell environment.

Most of these are written using my barebones app framework that allows them to
also be run via MacOS Automator (see below) with a tk gui to show progress. When
run this way, holding down the option key simulates the `--prompt` argument and
allows you to override the default options for that run.

## MacOS Automator Apps

Many of these scripts in this repository are designed to also work when executed
by a [MacOS Automator](https://support.apple.com/guide/automator/welcome/mac)
app so you can drag/drop files and folders to be processed. When run via
Automator, scripts will automatically enable gui mode for progress updates and
logs.

To help with this, I use a shell script wrapper that executes a script in
`~/.local/bin` with a name that matches the app. I.e. If you save the app as
`test.app` it will run `~/.local/bin/test`.

This also means that you only need to create one app with Automator and can just
copy/rename it whenever you want to add MacOS drag/drop support to a script.

### Automator app instructions

Create a new app with the following two actions:

- `Get Specified Finder Items`
- `Run Shell Script` with the following config:
  - Shell: `/bin/zsh`
  - Pass input: `as arguments`
  - Paste the contents of the shell sript below

Save the app to wherever you want it. I use `~/Applications` to keep the global
Applications directory a bit cleaner.

```bash
#!/bin/zsh
set -u

# Automator scripts run from a limited env, so make sure PATH has
# some common extras available to it.
export PATH="~/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

APP_NAME=""
DEBUG_INFO=""

as_escape() {
  local s=${1//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\r'/}
  s=${s//$'\n'/ }
  printf '%s' "$s"
}

detect_app_name() {
  local pid=$$
  local cmd_path bundle_app ppid

  while (( pid > 1 )); do
    cmd_path=$(ps -p "$pid" -o args= 2>/dev/null || true)
    bundle_app=$(printf '%s\n' "$cmd_path" | sed -n 's/.*\/\([^/][^/]*\.app\)\/Contents\/MacOS\/.*/\1/p' | head -n 1)
    if [[ -n "$bundle_app" ]]; then
      APP_NAME="${bundle_app%.app}"
      return 0
    fi

    ppid=$(ps -p "$pid" -o ppid= 2>/dev/null | tr -d '[:space:]' || true)
    [[ -z "$ppid" || "$ppid" == "0" || "$ppid" == "$pid" ]] && break
    pid="$ppid"
  done

  DEBUG_INFO="pid=$$ | \$0='${0}' | PWD='${PWD}' | last_cmd='${cmd_path:-}'"
  return 1
}

if ! detect_app_name || [[ -z "$APP_NAME" ]]; then
  msg=$(as_escape "Could not detect enclosing .app bundle name. ${DEBUG_INFO}")
  osascript -e "display alert \"Script Error\" message \"$msg\" as critical"
  exit 1
fi

target="$HOME/.local/bin/$APP_NAME"
if [[ ! -x "$target" ]]; then
  msg=$(as_escape "Target script is missing or not executable: $target")
  osascript -e "display alert \"Script Error\" message \"$msg\" as critical"
  exit 1
fi

exec "$target" "$@"
```
