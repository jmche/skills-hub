# 技能库的 API key 加载文件，由 ~/.bashrc、~/.profile、~/.zshrc 和 Claude Code 的 BASH_ENV 加载（bash 和 zsh 通用）
# 依次加载存在的文件，后加载的覆盖先加载的：~/.agents/skills/.env < ~/.agents/.env < ~/.shell_env
# set -a 让没写 export 的 KEY=value 也进入环境变量
case $- in *a*) _skills_env_a=1 ;; *) _skills_env_a=; set -a ;; esac
for _skills_env_f in "$HOME/.agents/skills/.env" "$HOME/.agents/.env" "$HOME/.shell_env"; do
  if [ -f "$_skills_env_f" ]; then . "$_skills_env_f"; fi
done
[ -n "$_skills_env_a" ] || set +a
unset _skills_env_a _skills_env_f
