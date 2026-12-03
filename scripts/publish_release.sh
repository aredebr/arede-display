#!/usr/bin/env bash
# Only invoked by the trusted main release workflow. Preflight is read-only;
# publish never replaces a tag, release, or asset. A failed draft needs inspection.
set -euo pipefail
die() { printf 'STOP: %s\n' "$*" >&2; exit 1; }
mode=${1:?preflight or publish}
VERSION=${VERSION:?version required}
repo=${GITHUB_REPOSITORY:?repository required}
source_sha=${GITHUB_SHA:?source SHA required}
[[ ${GITHUB_REF:-} == refs/heads/main ]] || die 'dispatch from main'
[[ "$source_sha" =~ ^[0-9a-f]{40}$ ]] || die 'invalid source SHA'
[[ "$VERSION" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] || die 'expected stable X.Y.Z'
tag="v$VERSION"
api="repos/$repo"
[[ "$(git rev-parse HEAD)" == "$source_sha" ]] || die 'checkout differs from source'
[[ "$(gh api "$api/git/ref/heads/main" --jq .object.sha)" == "$source_sha" ]] || die 'main advanced; dispatch the qualified main again'
# Require the existing Build workflow, not a new CI or a check from another app.
runs="$(gh api "$api/actions/workflows/build.yml/runs?head_sha=$source_sha&branch=main&event=push&per_page=100")"
jq -e --arg sha "$source_sha" '
  .workflow_runs | map(select(.head_sha == $sha and .head_branch == "main" and .event == "push"))
  | sort_by(.run_number, .run_attempt) | last
  | .status == "completed" and .conclusion == "success"
' <<<"$runs" >/dev/null || die 'Build on this main SHA is not successful'
refs="$(gh api "$api/git/matching-refs/tags/$tag")"
jq -e --arg ref "refs/tags/$tag" 'type == "array" and all(.[]; .ref != $ref)' <<<"$refs" >/dev/null || die 'tag already exists or cannot be verified'
releases="$(gh api --paginate "$api/releases?per_page=100" --jq '.[].tag_name')"
if grep -Fxq "$tag" <<<"$releases"; then die 'release already exists'; fi
case "$mode" in
  preflight) exit 0 ;;
  publish) ;;
  *) die 'unknown mode' ;;
esac
zip_path=${2:?ZIP path required}
notes_path=${3:?release notes required}
expected=${4:?qualified ZIP SHA-256 required}
name="AredeDisplay-$VERSION.zip"
[[ "$(basename "$zip_path")" == "$name" && -s "$zip_path" && -s "$notes_path" ]] || die 'missing or unexpected release files'
[[ "$expected" =~ ^[0-9a-f]{64}$ ]] || die 'invalid expected digest'
actual="$(shasum -a 256 "$zip_path" | awk '{print $1}')"
[[ "$actual" == "$expected" ]] || die 'ZIP does not match build output'
# An atomic create fails if the tag already exists. No forced update or delete.
gh api --method POST "$api/git/refs" -f "ref=refs/tags/$tag" -f "sha=$source_sha" >/dev/null
ref_matches() {
  gh api "$api/git/ref/tags/$tag" | jq -e --arg sha "$source_sha" '.object.type == "commit" and .object.sha == $sha' >/dev/null
}
ref_matches || die 'tag does not resolve to source'
# Create the draft only after the package exists. Publish only after the
# registry reports the exact asset digest. Never use --clobber.
draft="$(jq -n --arg tag "$tag" --arg sha "$source_sha" --arg title "Arede Display $tag" --rawfile notes "$notes_path" \
  '{tag_name:$tag,target_commitish:$sha,name:$title,body:$notes,draft:true,prerelease:false}' |
  gh api --method POST "$api/releases" --input -)"
id="$(jq -er --arg tag "$tag" 'select(.draft == true and .tag_name == $tag) | .id | numbers' <<<"$draft")"
gh release upload "$tag" "$zip_path" --repo "$repo"
check_release() {
  local draft_state="$1"
  gh api "$api/releases/$id" | jq -e --arg tag "$tag" --arg sha "$source_sha" --arg name "$name" \
    --arg digest "sha256:$expected" --argjson draft "$draft_state" \
    '.draft == $draft and .tag_name == $tag and .target_commitish == $sha and
     (.assets | length == 1 and .[0].name == $name and .[0].digest == $digest and .[0].state == "uploaded")' >/dev/null
}
check_release true || die 'draft asset or source identity differs'
ref_matches || die 'tag changed before publication'
gh api --method PATCH "$api/releases/$id" -F draft=false >/dev/null
check_release false || die 'published state requires inspection; do not retry blindly'
ref_matches || die 'published tag requires inspection; do not retry blindly'
printf 'RELEASE=PASS %s %s sha256:%s\n' "$tag" "$source_sha" "$expected"
