[[ -o interactive ]] || return 0
autoload -Uz add-zsh-hook
setopt prompt_percent prompt_subst

_glass_hypr_precmd() {
    emulate -L zsh
    local branch='' lead='  ' arrow='❯'
    local cyan='%F{#89dceb}' blue='%F{#b4befe}' lilac='%F{#cba6f7}'
    local result='%(?.%F{#94e2d5}.%F{#f38ba8})' reset='%f'
    local -i cols=${COLUMNS:-80} path_width branch_width
    (( cols > 0 )) || cols=80
    if [[ -n $NO_COLOR || $TERM == dumb || $TERM == linux ]]; then
        cyan='' blue='' lilac='' result='' reset='' lead='' arrow='>'
    fi
    [[ -n $SSH_CONNECTION ]] && lead='%n@%m  '
    (( EUID == 0 )) && lead="root@%m  "
    (( cols < 36 && EUID != 0 )) && lead=''
    # path_width limits the directory label in narrow terminals.
    path_width=$(( cols < 30 ? 9 : cols / 3 ))
    branch_width=$(( cols / 4 ))

    typeset -g _glass_hypr_git=''
    if (( cols >= 45 && $+commands[git] )); then
        if branch=$(command git --no-optional-locks symbolic-ref --short -q HEAD 2>/dev/null); then
            :
        elif (( $? == 1 )); then
            branch=$(command git --no-optional-locks rev-parse --short HEAD 2>/dev/null) || branch=''
        fi
        if [[ -n $branch ]]; then
            _glass_hypr_git=${branch//\%/%%}
        fi
    fi

    PROMPT="${cyan}${lead}${blue}%${path_width}<…<%~%<<${reset}"
    if [[ -n $_glass_hypr_git ]]; then
        local mark=''
        [[ -z $cyan ]] && mark='git'
        PROMPT+="  ${lilac}${mark} %${branch_width}>…>"'${_glass_hypr_git}'"%>>${reset}"
    fi
    PROMPT+="  ${result}${arrow}${reset} "
    return 0
}

add-zsh-hook precmd _glass_hypr_precmd
_glass_hypr_precmd
