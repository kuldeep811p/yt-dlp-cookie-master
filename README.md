# yt-dlp-cookie-master

**Use your logged-in cookies with yt-dlp without a plaintext `cookies.txt` sitting on disk** — this yt-dlp plugin calls [Cookie Master](https://github.com/snowfox-rubait/cookie-master)'s `cookie-jar use`, decrypts your age-encrypted cookies in memory only, and injects them into yt-dlp. You run `yt-dlp` exactly as always. For yt-dlp users who need authenticated downloads but don't want session cookies in a readable file.

**Status:** personal project, version 0.1.1, MIT licensed, Python 3.8+. **Not on PyPI yet** — install from GitHub (below). If `cookie-jar` is not on your `PATH`, the plugin downloads the matching prebuilt binary from the latest cookie-master GitHub release on first use. You also need the Cookie Master extension + `cookie-jar init` already done.

> **Never share real cookies, age private keys/identities, auth tokens, passwords, or encrypted bundles** — not in issues, PRs, screenshots, or chat. Anyone with your cookies has your sessions. Use dummy data (`example.com`, throwaway keys) for reports and demos.

## The Cookie Master ecosystem

Three repos, one idea: **cookies are encrypted with [age](https://age-encryption.org/) inside the browser, before they leave it** — everything downstream only ever handles ciphertext, and decryption happens on demand, in memory.

| Repo | What it does | Use it when |
|---|---|---|
| [cookie-master](https://github.com/snowfox-rubait/cookie-master) | Desktop version: extension encrypts and sends to a local `cookie-jar` listener (127.0.0.1 only); Rust CLI + TUI decrypts on demand to stdout | You want cookies on your own machine for `yt-dlp`, `gallery-dl`, `curl` |
| [cookie-master-bot](https://github.com/snowfox-rubait/cookie-master-bot) | Bot/headless version: extension downloads an age-encrypted bundle file; `cookie-jar import` stores ciphertext; no listener, no TUI | Cookies must travel over an untrusted channel (e.g. Telegram) to a server/bot |
| [yt-dlp-cookie-master](https://github.com/snowfox-rubait/yt-dlp-cookie-master) | yt-dlp plugin that calls `cookie-jar use` and injects decrypted cookies into yt-dlp in memory | You use yt-dlp and don't want a plaintext `cookies.txt` or process-substitution wrappers |

## Quickstart

```bash
# 1. Install cookie-jar (see cookie-master) and put it on PATH, then:
cookie-jar init   # if you have not already; send cookies from the extension

# 2. Install this plugin from GitHub (not on PyPI yet):
pip install "git+https://github.com/snowfox-rubait/yt-dlp-cookie-master"

# 3. Download as normal — first run asks which profile + master password
yt-dlp "https://youtube.com/watch?v=..."
```

## Screenshots / demo

_No demo capture yet — it must use a dummy profile/site, never a real session or password. Wanted: a short terminal recording of a first run (profile pick + password prompt) against a throwaway jar. Contributions welcome; see [CONTRIBUTING.md](CONTRIBUTING.md)._

## How it works

1. You send cookies from your browser using the Cookie Master extension (encrypted with your public key before they leave the browser)
2. This plugin calls `cookie-jar use <profile>` before each download, decrypts cookies into memory only, and feeds them directly to yt-dlp
3. You run `yt-dlp` exactly as you always have

Cookies are **never written to disk** during this process — they live in a RAM-backed buffer for the duration of the download.

## Install

The plugin is **not on PyPI yet**; install it from GitHub:

```bash
pip install "git+https://github.com/snowfox-rubait/yt-dlp-cookie-master"
```

The plugin needs the `cookie-jar` binary. A `cookie-jar` on your `PATH` is
always used first. Download it from the
[cookie-master releases](https://github.com/snowfox-rubait/cookie-master/releases)
or build it from source:

```bash
git clone https://github.com/snowfox-rubait/cookie-master
cd cookie-master/cookie-jar && cargo build --release
sudo cp target/release/cookie-jar /usr/local/bin/
```

If no `cookie-jar` is on `PATH`, the plugin downloads the asset for your
platform from the latest release into `~/.local/share/cookie-master/` on first
use, verifying its SHA-256 against the `SHA256SUMS` published with that
release. Verification fails closed: a mismatch, a missing `SHA256SUMS`, or a
missing checksum entry aborts the install (releases before cookie-master
v0.2.0 have no `SHA256SUMS`, so install manually if you ever pin one). Prebuilt binaries exist for Linux x86_64, macOS x86_64 and Apple Silicon
(aarch64), and Windows x86_64; anything else needs the manual install above.

## First use

Run any yt-dlp command as normal:

```bash
yt-dlp "https://youtube.com/watch?v=..."
```

On first run, the plugin will:
1. Ask which cookie profile to use (shows your saved profiles)
2. Ask for your master password (silent input)
3. Optionally save the profile choice so you don't have to pick again

After that, every download only needs:
```
[CookieMaster] 🔑  Master password:
[CookieMaster] ✅  Cookies loaded (profile 1).
```

## Skip the prompt

If you're running in a script, set the password via env var:

```bash
read -rs COOKIE_JAR_PASSWORD && export COOKIE_JAR_PASSWORD
yt-dlp "https://youtube.com/watch?v=..."
```

## Use a specific profile for one download

```bash
yt-dlp --use-postprocessor "CookieMaster:profile=2" "https://..."
```

## Reset saved config

```bash
rm ~/.config/yt-dlp/cookie-master.json
```

## Security

- Cookies are encrypted in-browser before transmission (age/X25519)
- The `cookie-jar` listener verifies requests with Bearer token + HMAC-SHA256 signing
- Decryption happens in memory only — cookies are never written to disk
- The master password is passed to `cookie-jar` via environment variable, not command-line arguments (so it never appears in `ps aux`)

## Requirements

- Python 3.8+
- yt-dlp
- Cookie Master browser extension + `cookie-jar init` already run

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for dev setup and the security rules (never attach real cookies/keys/passwords). Security reports: [SECURITY.md](SECURITY.md).

## License

MIT
