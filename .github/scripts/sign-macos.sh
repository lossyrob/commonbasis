#!/bin/bash
# Adapted from lossyrob/telex at e7ca81d38decffe47d471730f412fe6ff90a45d4.
# Replacing the keychain search list is safe only on this disposable runner.
set -euo pipefail
test "$GITHUB_EVENT_NAME" = workflow_dispatch || exit 1
test "$GITHUB_REPOSITORY_ID" = 1494648617 || exit 1
case "$GITHUB_REPOSITORY" in
  lossyrob/simplex|lossyrob/commonbasis) ;;
  *) exit 1 ;;
esac
test "$GITHUB_REF" = refs/heads/main || exit 1
test "$RUNNER_ENVIRONMENT" = github-hosted || exit 1
test "$RUNNER_OS" = macOS || exit 1

# No credential handling before the dispatch and runner checks.
: "${RUNNER_TEMP:?}" "${DEVELOPER_ID_P12:?}" "${DEVELOPER_ID_PASSWORD:?}"
[[ "$APPLE_TEAM_ID" =~ ^[A-Z0-9]{10}$ ]] || exit 1

umask 077
scratch=$(mktemp -d "$RUNNER_TEMP/simplex-sign.XXXXXXXX")
chain="$scratch/sign.keychain-db"
cleanup() {
  security delete-keychain "$chain" >/dev/null 2>&1 || true
  rm -f "$scratch/identity.p12"
  rmdir "$scratch" || true
}
trap cleanup EXIT

password=$(openssl rand -hex 32)
security create-keychain -p "$password" "$chain"
security unlock-keychain -p "$password" "$chain"
printf '%s' "$DEVELOPER_ID_P12" | base64 -D > "$scratch/identity.p12"
security import "$scratch/identity.p12" -k "$chain" -P "$DEVELOPER_ID_PASSWORD" -T /usr/bin/codesign
unset DEVELOPER_ID_P12 DEVELOPER_ID_PASSWORD
rm -f "$scratch/identity.p12"
security set-key-partition-list -S apple-tool:,apple: -s -k "$password" "$chain" >/dev/null
security list-keychains -d user -s "$chain"
identity=$(security find-identity -v -p codesigning |
  awk -v team="($APPLE_TEAM_ID)\"" '/"Developer ID Application: / && $NF == team {print $2}')
[[ "$identity" =~ ^[A-F0-9]{40}$ ]] || { echo 'Expected one matching Developer ID Application identity'; exit 1; }

codesign --force --sign "$identity" --keychain "$chain" --timestamp --options runtime \
  --identifier com.lossyrob.simplex.cli signed/simplex
