#!/usr/bin/env bash
set -euo pipefail

# Creates/ensures an 8G swapfile at /swapfile (Ubuntu/Mint friendly).
# Requires root (run via sudo).

TARGET_GB=8
SWAPFILE="/swapfile"

echo "[swap] Ensuring ${TARGET_GB}G swap at ${SWAPFILE}"

# If swapfile already exists, we won't shrink it; we recreate if smaller.
existing_bytes=0
if [ -f "$SWAPFILE" ]; then
  existing_bytes=$(stat -c%s "$SWAPFILE" || echo 0)
fi

target_bytes=$((TARGET_GB * 1024 * 1024 * 1024))

# Turn off swap if currently active on this file
if swapon --show=NAME | grep -q "^${SWAPFILE}$"; then
  echo "[swap] Turning off current swapfile..."
  swapoff "$SWAPFILE" || true
fi

if [ "$existing_bytes" -lt "$target_bytes" ]; then
  echo "[swap] Creating swapfile (this may take a bit)..."
  rm -f "$SWAPFILE"
  fallocate -l "${TARGET_GB}G" "$SWAPFILE" 2>/dev/null || dd if=/dev/zero of="$SWAPFILE" bs=1M count=$((TARGET_GB*1024))
  chmod 600 "$SWAPFILE"
  mkswap "$SWAPFILE"
else
  echo "[swap] Existing swapfile size is OK."
  chmod 600 "$SWAPFILE" || true
  mkswap "$SWAPFILE" || true
fi

echo "[swap] Enabling swap..."
swapon "$SWAPFILE"

# Persist in /etc/fstab if not present
if ! grep -qE "^/swapfile\s" /etc/fstab; then
  echo "[swap] Adding to /etc/fstab"
  echo "/swapfile none swap sw 0 0" >> /etc/fstab
fi

echo "[swap] Done. Current swap:"
free -h | awk 'NR==1 || /Swap:/'
