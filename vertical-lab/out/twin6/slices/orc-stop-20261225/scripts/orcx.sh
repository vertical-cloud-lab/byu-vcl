#!/bin/bash
# Run a command on ORC in a login shell; output is redacted on ORC (home path -> ~, username -> <user>, uid -> <uid>)
# and only what follows the marker is shown, so the login banner is dropped. Writes no file on ORC.
#   orcx 'command string'
B64=$(printf '%s' "$1" | base64 -w0)
ssh orc "bash -lc 'echo __BEGIN__; echo $B64 | base64 -d | bash 2>&1 | sed -e \"s#\$HOME#~#g\" -e \"s#\$USER#<user>#g\" -e \"s#\\b\$(id -u)\\b#<uid>#g\"'" 2>&1 | sed -n '/__BEGIN__/,$p' | sed '1d' | sed 's/\x1b\[[0-9;]*[A-Za-z]//g'
