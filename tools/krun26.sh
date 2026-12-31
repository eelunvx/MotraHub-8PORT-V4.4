#!/bin/bash
ROOT=/home/user/Doubao/chats/38461906057975042/MotraHub-8PORT-V3.0/tools/kicadroot
PROJ=/home/user/Doubao/chats/38461906057975042/MotraHub-8PORT-V4.5-place26
exec unshare -rm bash -c '
ROOT="'$ROOT'"; PROJ="'$PROJ'"
mount --bind "$PROJ" "$ROOT/work"
mount -t proc proc "$ROOT/proc" 2>/dev/null
mount --bind /dev "$ROOT/dev" 2>/dev/null
export HOME=/tmp KICAD9_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD9_SYMBOL_DIR=/usr/share/kicad/symbols KICAD_CONFIG_HOME=/tmp/.config/kicad
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:/lib/x86_64-linux-gnu
chroot "$ROOT" /usr/bin/env HOME=/tmp KICAD9_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD9_SYMBOL_DIR=/usr/share/kicad/symbols KICAD_CONFIG_HOME=/tmp/.config/kicad PATH=/usr/bin:/bin:/usr/local/bin "$@"
' _ "$@"
