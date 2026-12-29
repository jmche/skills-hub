---
name: credentials
description: >-
  Instructions for handling API keys and credentials safely, verifying their
  presence, and prompting the user to add them if missing using a safe protocol.
---

# Safe Credentials Protocol

Many skills require API keys or other credentials to function or to access
higher rate limits. This skill defines the standard safe credentials protocol
for verifying and prompting for these credentials without leaking sensitive keys
into the agent context or the conversation history.

## Safe Verification (No Leaks)

As soon as a skill that requires a credential or API key looks relevant to the
user's request, you **MUST** immediately verify if the credential is present —
**before doing any other work** for that skill. The helper scripts read a
credential from the environment first, then from `~/.agents/.env`,
`~/.agents/skills/.env` and `~/.env`, so it counts as present when any of these
holds a non-empty value. Check `~/.shell_env` as well: this library's own loader
(`_scripts/load_env.sh`) sources it and its installer can create it, so a key may
live only there — and most machines do not have the file at all, which the `-s`
flag below turns into a no-op.

**CRITICAL**: You must verify the presence of the credential *without* printing
its value to the terminal or reading it into your context.

### How to verify:

Test the environment variable with `[ -n ... ]` (prints nothing), then ask each
file that exists, in a subshell that answers 0 for found and 1 for absent. Lines
may carry a leading `export`.

```bash
[ -n "${CREDENTIAL_NAME:-}" ] || ( for f in ~/.agents/.env ~/.agents/skills/.env ~/.env ~/.shell_env; do [ -f "$f" ] && grep -qE "^(export[[:space:]]+)?CREDENTIAL_NAME=[\"']?[^\"'[:space:]#]" "$f" && exit 0; done; exit 1 )
```

**One file at a time, and skipped when it is not there, because handing `grep`
all four at once answers the wrong question.** `grep` exits 2 when any file it
was named cannot be read, and that 2 outranks a match found in another file, so
the check reported "not provisioned" for a key that was present whenever one of
these paths was missing — which is the normal case; most machines have one or two
of the four. `-s` does not help: it silences the message, not the status. This is
not one implementation's quirk — measured the same on GNU grep 3.11 and on
ugrep 7.8.4. Keep the `[ -f ... ]` guard and the per-file loop if you rewrite it;
a single `grep` over a path list reintroduces the defect, silently and in the
direction that hides a working credential.

Replace `CREDENTIAL_NAME` (both places) with the actual credential name required
by the calling skill (e.g., `ALPHAGENOME_API_KEY` or `USER_EMAIL`).

-   If the command **succeeds** (exit code 0), the credential is present. You
    can proceed.
-   If the command **fails** (any non-zero exit code — whether the credential is
    missing or none of the files exists yet), the credential is missing.
    You **MUST IMMEDIATELY** stop and prompt the user to add it using the
    instructions in
    [Prompting the User to Add Credentials](#prompting-the-user-to-add-credentials)
    before attempting to run any scripts or tools. Do not conclude the turn by
    simply stating that the key is missing.

> [!CRITICAL] If verification fails (any non-zero exit code), you **MUST NOT**
> attempt to execute any tools or scripts from the calling skill, nor should you
> conclude the turn by simply reporting the missing key. You **MUST
> IMMEDIATELY** generate the appropriate terminal command from the templates
> below and prompt the user to run it. The template command will create
> `~/.agents/.env` if it does not already exist.

**NEVER** run `cat` on any `.env` file, `grep "VAR"` on one (without `-q`),
`echo $VAR`, or `printenv` to check for credentials.

## Prompting the User to Add Credentials

If a credential is missing, do **NOT** ask the user to paste it into the chat.
This would leak the value into the agent's context and the conversation history.

Instead, you **MUST** generate a specific command for the user to run in their
terminal by replacing the placeholders in one of the templates below.

**CRITICAL**: Before presenting the command to the user, you **MUST** replace
`CREDENTIAL_NAME` (both places) with the actual variable name needed (e.g.,
`ALPHAGENOME_API_KEY`, `USER_EMAIL`).

### Template

All credentials are treated as sensitive. The `read -s` flag hides the user's
typing. You **MUST** inform the user that their typing will be hidden.

**CRITICAL**: When requesting a credential, you **MUST** also provide the user
with the appropriate registration link or instructions provided by the calling
skill so they know how to obtain the value if they do not have one.

```bash
printf "Enter CREDENTIAL_NAME (typing hidden): " && read -rs val && echo && case "$val" in *"'"*) echo "Not saved: the value contains a single quote; add it to ~/.agents/.env by hand."; unset val; false ;; *) mkdir -p ~/.agents && touch ~/.agents/.env && chmod 600 ~/.agents/.env && printf "export CREDENTIAL_NAME='%s'\n" "$val" >> ~/.agents/.env && unset val && echo "Saved." ;; esac
```

The value is written in single quotes, so neither the shell nor `dotenv`
expands `$` or backticks in it when the file is loaded.

## Running scripts requiring credentials

All helper scripts inside the calling skills load these credentials
automatically from `~/.agents/.env`, `~/.agents/skills/.env` and `~/.env`
using `dotenv` when the environment does not already hold them. A key kept only
in `~/.shell_env` reaches them through the environment instead, that file being
sourced by `_scripts/load_env.sh` at shell start rather than read by `dotenv`.

**You do NOT need to** manually read the keys, export them to the shell
environment, or pass them as CLI arguments, when calling the helper scripts that
require them. As long as you have verified the key is present using the safe
protocol above, simply run the script directly — the script will load the
credential automatically.
