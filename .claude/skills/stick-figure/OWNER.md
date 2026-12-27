# Cloud session notes (added by the owner's assistant, 2026-12-27)
- The shared kit is at `<skills>/../kit` (the setup script copies it). Do not run `kit/setup.sh` first: its Playwright browser download is blocked here.
- GSAP: if `kit/vendor/gsap.min.js` is missing, take it from npm: `npm pack gsap@3.12.5`, unpack, copy `package/dist/gsap.min.js` there.
- Browser: `export PRODUCER_HEADLESS_SHELL_PATH=$(ls /opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell | head -1)` and the same for `HYPERFRAMES_BROWSER_PATH`.
- Tested: `/graph` renders (4 s video in about 7 s). The others, and the voice models for stick-figure and zach-d-films, were not tested here.
