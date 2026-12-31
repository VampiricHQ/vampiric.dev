#!/usr/bin/env bash
# Install the latest published Vamp CLI bundle for Linux x86-64.
set -euo pipefail

setup_path() {
    local shell=${SHELL:-bash} profile line
    case "${shell##*/}" in
        bash) profile="$HOME/.bashrc" ;;
        zsh)  profile="${ZDOTDIR:-$HOME}/.zshrc" ;;
        fish) profile="${XDG_CONFIG_HOME:-$HOME/.config}/fish/config.fish" ;;
        *) return 1 ;;
    esac
    if [[ ${shell##*/} == fish ]]; then
        line='fish_add_path --path "$HOME/.local/bin"'
    else
        line='[[ ":$PATH:" == *":$HOME/.local/bin:"* ]] || export PATH="$HOME/.local/bin:$PATH"'
    fi

    if [[ -e $profile ]]; then
        [[ -f $profile && -r $profile ]] || return 1
        grep -Fqx "$line" "$profile" && return 0
    fi
    mkdir -p "${profile%/*}" || return 1
    printf '\n# Vamp CLI\n%s\n' "$line" >> "$profile" || return 1
    printf 'Added ~/.local/bin to PATH in %s.\n' "$profile"
}

install_vamp() {
    if [ "$(uname -s)" != Linux ] || [ "$(uname -m)" != x86_64 ]; then
        echo "The Vamp CLI installer requires Linux x86-64. See https://vampiric.dev/cli/" >&2
        exit 1
    fi

    for tool in curl mktemp sha256sum tar; do
        if ! command -v "$tool" >/dev/null; then
            echo "Install $tool and try again." >&2
            exit 1
        fi
    done

    releases=https://github.com/VampiricHQ/cli/releases
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
    (
        cd "$work"
        # Pin the archive to the exact version named by the release checksums.
        curl -fsSL --retry 3 "$releases/latest/download/SHA256SUMS" -o SHA256SUMS
        entry='^([[:xdigit:]]{64})  (vamp-([0-9]+\.[0-9]+\.[0-9]+)-linux-x64\.tar)$'
        archive=
        while IFS= read -r line || [[ -n $line ]]; do
            [[ $line =~ $entry ]] || continue
            digest=${BASH_REMATCH[1]}
            archive=${BASH_REMATCH[2]}
            version=${BASH_REMATCH[3]}
            break
        done < SHA256SUMS
        if [[ -z $archive ]]; then
            echo "No Linux x64 archive found in the latest Vamp CLI release." >&2
            exit 1
        fi
        echo "Downloading Vamp CLI $version for Linux x86-64..."
        curl -fsSL --retry 3 "$releases/download/v$version/$archive" -o "$archive"
        printf '%s  %s\n' "$digest" "$archive" | sha256sum -c -
        tar -xf "$archive"
        PATH="$HOME/.local/bin:$PATH" ./bin/vamp install
    )

    "$HOME/.local/bin/vamp" version
    if [[ $(command -v vamp || true) == "$HOME/.local/bin/vamp" ]]; then
        echo 'Run vamp help new to get started.'
    elif [[ :$PATH: != *":$HOME/.local/bin:"* && ${VAMP_NO_MODIFY_PATH:-0} != 1 ]] && setup_path; then
        echo 'Open a new terminal to use vamp, or run ~/.local/bin/vamp help new now.'
    else
        echo 'Put ~/.local/bin first on PATH, or run ~/.local/bin/vamp help new.'
    fi
}

install_vamp
