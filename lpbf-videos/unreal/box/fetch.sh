#!/usr/bin/env bash
# Downloads cooked bundles (public files only) and unpacks them into bundles/.
#
#   bash fetch.sh URL [URL ...]      each URL is a NAME.tar.zst made by unreal/pack_bundle.py
#
# A bundle already unpacked from a file with the same sha256 is left as it is.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
for url in "$@"; do
  f="$(basename "${url%%\?*}")"
  name="${f%.tar.zst}"
  tmp="$BUNDLES/$f.part"
  curl -fL --retry 3 --retry-delay 5 -sS -o "$tmp" "$url"
  sum="$(sha256sum "$tmp" | cut -d' ' -f1)"
  if [[ -f "$BUNDLES/$name/.sha256" && "$(<"$BUNDLES/$name/.sha256")" == "$sum" ]]; then
    echo "fetch: $name unchanged"
  else
    if [[ -d "$BUNDLES/$name" ]]; then mv "$BUNDLES/$name" "$BUNDLES/$name.old.$$"; fi
    tar --zstd -xf "$tmp" -C "$BUNDLES"
    echo "$sum" >"$BUNDLES/$name/.sha256"
    echo "fetch: $name $(du -sh "$BUNDLES/$name" | cut -f1), sha256 ${sum:0:12}"
  fi
  mv -f "$tmp" "$BUNDLES/.last.tar.zst"
done
if [[ "$(id -u)" == "0" ]]; then chown -R "$UE_USER" "$BUNDLES"; fi
