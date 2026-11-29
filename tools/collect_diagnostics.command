#!/bin/sh
# Minimal report: intentionally omits SSID, IP, MAC, serials, full IORegistry and raw logs.
set -u
report="$(mktemp "${TMPDIR:-/tmp}/SER5-summary.XXXXXX")" || exit 1
{
  printf 'SER5 diagnostic summary (review before sharing)\n'
  /usr/bin/sw_vers
  /usr/bin/uname -r
  printf '\nSelected loaded driver modules:\n'
  /usr/bin/kmutil showloaded 2>/dev/null | /usr/bin/grep -iE 'com.zxystd.(itlwm|AirportItlwm)|org.ChefKiss.NootedRed|as.vit9696.Lilu|DebugEnhancer' || true
  printf '\nActual itlwm service present: '
  if /usr/sbin/ioreg -r -c itlwm -d 1 | /usr/bin/grep -q '<class itlwm,'; then printf 'yes\n'; else printf 'no\n'; fi
  printf '\nGraphics summary:\n'
  /usr/sbin/system_profiler SPDisplaysDataType | /usr/bin/grep -E 'Chipset Model:|VRAM|Metal Support:|Resolution:|UI Looks like:|Connection Type:' || true
  printf '\nPower settings:\n'
  /usr/bin/pmset -g custom
  printf '\nThermal status:\n'
  /usr/bin/pmset -g therm
  printf '\nSwap:\n'
  /usr/sbin/sysctl vm.swapusage
} > "$report" 2>&1
printf 'Report saved to %s\n' "$report"
/usr/bin/open -a TextEdit "$report"
