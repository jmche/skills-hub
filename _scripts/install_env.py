#!/usr/bin/env python3
"""install_env.py - idempotent shell-environment installer.

Does two things (all repeatable; existing items are skipped):
  1. Load _scripts/load_env.sh (it sources ~/.agents/skills/.env, then
     ~/.agents/.env, then ~/.shell_env) at shell start:
     - ~/.bashrc, ~/.profile and ~/.bash_profile (each when present) get
       the line
        [ -f "$HOME/.agents/skills/_scripts/load_env.sh" ] && . "$HOME/.agents/skills/_scripts/load_env.sh"
       placed BEFORE the interactive guard ("case $- in" /
       "If not running interactively" / "[ -z "$PS1" ]"). Skipped when
       already present.
     - zsh users (login shell zsh, or ~/.zshrc / ~/.zshenv present) get the
       same line in ~/.zshenv, which every zsh reads; created if missing.
     - Claude Code (~/.claude present): env.BASH_ENV in
       ~/.claude/settings.json points at load_env.sh, because its bash tool
       shells read none of the startup files. A BASH_ENV that points
       elsewhere than ~/.shell_env is left alone and reported.
     A .bak.TIMESTAMP copy is made before any edit.
  2. Verify: `bash -lc` checks that keys from ~/.agents/.env /
     ~/.agents/skills/.env are non-empty (values are never printed).
"""
import json
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile

HOME = os.path.expanduser('~')
LOADER = os.path.join(HOME, '.agents', 'skills', '_scripts', 'load_env.sh')
CORE = '[ -f "$HOME/.agents/skills/_scripts/load_env.sh" ] && . "$HOME/.agents/skills/_scripts/load_env.sh"'
STAMP = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
shell_env = os.path.join(HOME, '.shell_env')
sources = [os.path.join(HOME, '.agents', '.env'),
           os.path.join(HOME, '.agents', 'skills', '.env')]

def ts():
    print(f'  [{datetime.datetime.now().strftime("%H:%M:%S")}]', end=' ')

def ensure_core_line(path: str, create: bool = False) -> str:
    """Returns the action taken: skipped|inserted|appended|created|absent."""
    if not os.path.isfile(path):
        if not create:
            ts(); print(f'{os.path.basename(path)}: file missing; skipped'); return 'absent'
        with open(path, 'w', encoding='utf-8') as f:
            f.write('# --- API keys: ~/.agents/skills/.env, ~/.agents/.env, ~/.shell_env ---\n' + CORE + '\n')
        ts(); print(f'{os.path.basename(path)}: created with the core line'); return 'created'
    txt = open(path, encoding='utf-8', errors='replace').read()
    if CORE in txt:
        ts(); print(f'{os.path.basename(path)}: core line already present -> skipped'); return 'skipped'
    lines = txt.splitlines(keepends=True)
    insert_at = None
    guard = re.compile(r'^(case \$- in|# If not running interactively|#.*interactive guard|export PS1=|\[ -z "?\$PS1"? \])', re.I)
    for i, ln in enumerate(lines):
        if guard.match(ln):
            insert_at = i
            break
    block = ['# --- API keys: ~/.agents/skills/.env, ~/.agents/.env, ~/.shell_env (before interactive guard) ---\n',
             CORE + '\n', '\n']
    if insert_at is None:
        if lines and not lines[-1].endswith('\n'):
            lines[-1] += '\n'
        lines += block
        action = 'appended'
    else:
        lines[insert_at:insert_at] = block
        action = 'inserted'
    bak = f'{path}.bak.{STAMP}'
    shutil.copy2(path, bak)
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    ts(); print(f'{os.path.basename(path)}: core line {action} (backup: {os.path.basename(bak)})')
    return action

def ensure_claude_bash_env() -> str:
    """Point Claude Code's BASH_ENV at load_env.sh. Returns skipped|set|kept|absent."""
    claude = os.path.join(HOME, '.claude')
    if not os.path.isdir(claude):
        ts(); print('Claude Code: ~/.claude missing; skipped'); return 'absent'
    # 符号链接（例如 dotfiles 仓库管理的 settings.json）改写它指向的文件，链接本身保留
    path = os.path.realpath(os.path.join(claude, 'settings.json'))
    data = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    env = data.setdefault('env', {})
    cur = env.get('BASH_ENV', '')
    if cur == LOADER:
        ts(); print('Claude Code: BASH_ENV already points at load_env.sh -> skipped'); return 'skipped'
    if cur and os.path.expanduser(cur.replace('${HOME}', HOME).replace('$HOME', HOME)) != shell_env:
        ts(); print(f'Claude Code: BASH_ENV is {cur}; kept (source {LOADER} from it to load the skill keys)')
        return 'kept'
    env['BASH_ENV'] = LOADER
    note = ''
    if os.path.exists(path):
        bak = f'{path}.bak.{STAMP}'
        shutil.copy2(path, bak)
        note = f' (backup: {os.path.basename(bak)})'
    # 先写同目录的临时文件再 os.replace，避免写到一半时被 Claude Code 读到；沿用原文件权限
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.settings.json.')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
    os.replace(tmp, path)
    ts(); print(f'Claude Code: BASH_ENV set to load_env.sh{note}')
    return 'set'

def env_keys(path: str):
    """yield the names of real KEY=VALUE lines (export optional)."""
    if not os.path.isfile(path):
        return
    for raw in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=', raw)
        if m:
            yield m.group(1)

def verify(keys):
    ts(); print('verifying key visibility under bash -lc ...')
    # 去掉只加载一次的标记，让 bash -lc 像新开的终端一样重新加载
    env = {k: v for k, v in os.environ.items() if k != '_SKILLS_ENV_LOADED'}
    for k in keys:
        r = subprocess.run(['bash', '-lc', f'test -n "${{{k}:-}}" && echo yes'],
                           capture_output=True, text=True, env=env)
        mark = 'OK ' if r.stdout.strip() == 'yes' else 'MISS'
        print(f'        {mark} {k}')

def main(dry=False):
    ts(); print('-- 1/2 shell startup files --')
    zsh = (os.environ.get('SHELL', '').endswith('zsh')
           or any(os.path.isfile(os.path.join(HOME, f)) for f in ('.zshrc', '.zshenv')))
    if dry:
        print('  [dry] (dry) would check ~/.bashrc ~/.profile ~/.bash_profile'
              + (' ~/.zshenv' if zsh else '') + ' ~/.claude/settings.json')
    else:
        ensure_core_line(os.path.join(HOME, '.bashrc'))
        ensure_core_line(os.path.join(HOME, '.profile'))
        if os.path.isfile(os.path.join(HOME, '.bash_profile')):
            ensure_core_line(os.path.join(HOME, '.bash_profile'))
        if zsh:
            ensure_core_line(os.path.join(HOME, '.zshenv'), create=True)
        ensure_claude_bash_env()
    ts(); print('-- 2/2 verification --')
    sample = []
    for src in sources:
        for k in env_keys(src):
            if k not in sample:
                sample.append(k)
    if dry or not sample:
        print('  (dry-run or no keys in ~/.agents/.env / ~/.agents/skills/.env; verification skipped)')
    else:
        verify(sample[:8])
    ts(); print('DONE')

if __name__ == '__main__':
    main(dry='--dry-run' in sys.argv)
