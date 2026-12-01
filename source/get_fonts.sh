#!/usr/bin/env bash
# Downloads the three open-licensed (OFL) brand fonts from the fontsource npm packages into source/fonts/.
# The fonts are only used to turn text into outlines (paths) inside the SVG files, so none are shipped.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p fonts /tmp/o2s-fonts && cd /tmp/o2s-fonts
for p in big-shoulders-display geist-sans jetbrains-mono; do npm pack "@fontsource/$p" --silent >/dev/null; mkdir -p "x-$p" && tar -xzf fontsource-$p-*.tgz -C "x-$p"; done
cp x-big-shoulders-display/package/files/big-shoulders-display-latin-700-normal.woff "$OLDPWD/fonts/bsd700.woff"
cp x-big-shoulders-display/package/files/big-shoulders-display-latin-800-normal.woff "$OLDPWD/fonts/bsd800.woff"
cp x-geist-sans/package/files/geist-sans-latin-400-normal.woff "$OLDPWD/fonts/geist400.woff"
cp x-geist-sans/package/files/geist-sans-latin-500-normal.woff "$OLDPWD/fonts/geist500.woff"
cp x-jetbrains-mono/package/files/jetbrains-mono-latin-400-normal.woff "$OLDPWD/fonts/jbm400.woff"
echo "fonts ready"
