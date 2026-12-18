# 技能库的 API key 加载文件，由 ~/.bashrc、~/.profile、~/.zshenv 和 Claude Code 的 BASH_ENV 加载（bash、zsh、sh 通用）
# 依次加载存在的文件，后加载的覆盖先加载的：~/.agents/skills/.env < ~/.agents/.env < ~/.shell_env
# 交互 shell 总是重新加载（新终端、source ~/.bashrc、exec bash 都读到最新的文件）。
# 非交互 shell 看 _SKILLS_ENV_LOADED 记录的 PID：直接父进程就是加载过的 shell，或者那个 shell 用 exec 换成了当前进程（PID 相同）时，
# 不再加载，命令行上显式传给子进程的值不会被覆盖；Claude Code 工具 shell 的父进程不是这样的 shell，会重新读取
case $- in *i*) _skills_env_load=1 ;; *) _skills_env_load= ;; esac
if [ -n "$_skills_env_load" ] || { [ "${_SKILLS_ENV_LOADED:-}" != "$PPID" ] && [ "${_SKILLS_ENV_LOADED:-}" != "$$" ]; }; then
  # 加载期间关闭 nounset（.env 的值里可能引用未定义的变量），结束后按原状态恢复
  case $- in *u*) _skills_env_u=1; set +u ;; *) _skills_env_u= ;; esac
  # 两个 .env 用 set -a 加载，没写 export 的 KEY=value 也进入环境变量；~/.shell_env 按原样加载
  case $- in *a*) _skills_env_a=1 ;; *) _skills_env_a= ;; esac
  set -a
  for _skills_env_f in "$HOME/.agents/skills/.env" "$HOME/.agents/.env"; do
    if [ -f "$_skills_env_f" ]; then . "$_skills_env_f"; fi
  done
  [ -n "$_skills_env_a" ] || set +a
  if [ -f "$HOME/.shell_env" ]; then . "$HOME/.shell_env"; fi
  [ -z "$_skills_env_u" ] || set -u
  unset _skills_env_a _skills_env_u _skills_env_f
fi
unset _skills_env_load
export _SKILLS_ENV_LOADED=$$
