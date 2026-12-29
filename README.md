# Homelab From Scratch 🏠

**A picture-first guide to understanding, fixing, and growing your own home server — explained as if you've never heard any of these words before.**

This repo is an open-source, offline-friendly learning site built from a real, battle-tested homelab: a UGREEN NAS, a CachyOS desktop with an RTX 3060 Ti, a router behind CGNAT, a Tailscale tailnet, AdGuard DNS, a media stack, and a pile of backups. Every concept starts with a plain-English story and an SVG diagram, then maps it onto real hardware and commands (with placeholders instead of secrets).

**Live site:** https://mightyman007.github.io/homelab-from-scratch/

---

## Start here

| Order | Page | What you get |
|---|---|---|
| 1 | [📍 You Are Here](start-here.html) | Your whole lab in plain words: which box does what, and why. |
| 2 | [🗺️ The Lab Map](lab-map.html) | One big picture of every computer, cable, tunnel, and backup. |
| 3 | [📘 Lesson 0 — What is a homelab?](lessons/00-what-is-a-homelab.html) | Servers, NAS, containers, and Compose from zero. |
| 4 | [🏠 Lesson 1 — IPs, Subnets & Ports](lessons/01-ips-subnets-ports.html) | House numbers, street boundaries, door numbers, and who can knock. |
| 5 | [📖 Lesson 2 — DNS & AdGuard](lessons/02-dns-adguard.html) | The internet's phonebook, ad blocking, and DNS from anywhere. |
| 6 | [🛠️ Project 00 — First Week Fixes](projects/00-first-week-fixes.html) | Five free, reversible improvements on your real lab. |

Everything is also indexed in the [Video Library](videos.html) with a "watch for" hint per video.

---

## What's inside

```
homelab-from-scratch/
├── index.html                      # landing page (GitHub Pages entry)
├── start-here.html                 # "You Are Here" — the lab explained from zero
├── lab-map.html                    # big illustrated network + hardware map
├── videos.html                     # curated, verified video index
├── lessons/
│   ├── 00-what-is-a-homelab.html
│   ├── 01-ips-subnets-ports.html
│   └── 02-dns-adguard.html
├── projects/
│   └── 00-first-week-fixes.html
├── templates/
│   ├── template.html               # page skeleton + Watch/Try-it components
│   └── wireguard-example.html      # the original picture-first explainer
├── scripts/
│   └── verify_site.py              # HTML balance, links, sanitization, video checks
└── LICENSE                         # MIT
```

### Roadmap

- [x] Orientation: You Are Here + Lab Map
- [x] Stage 0 — Ground Zero: Lessons 0, 1, 2
- [x] Project 00 — First Week Fixes
- [ ] Stage 1 — Containers & Compose (images, volumes, profiles)
- [ ] Stage 2 — Storage (RAID vs backup, CIFS vs NFS, hardlinks vs symlinks)
- [ ] Stage 3 — Remote access (CGNAT, WireGuard, Tailscale, kill switches, Serve)
- [ ] Stage 4 — Backups (3-2-1, snapshots vs dumps, restore drills, cheap offsite)
- [ ] Stage 5 — Automation & observability (timers, watchdogs, SMART, phone alerts)
- [ ] Projects: restore drill, cheap offsite backup, 2.5 GbE upgrade, Proxmox sandbox

---

## How every page is made

Each page is a **single, self-contained HTML file** with:

- a **dark theme by default** — deep navy cards, soft glow background, bright diagram colors tuned for dark surfaces
- one metaphor spine per page (tiny town, streets and doorways, phonebook clerk…)
- at least one inline SVG diagram per section, with `role="img"` + `aria-label`
- a **Word Decoder** table mapping plain words to the real technical terms
- a closing **"Whole Thing in One Breath"** summary
- optional **Watch It Click Into Place** videos: click-to-open `<details>` with a lazy `youtube-nocookie.com` embed and a plain YouTube link — no JavaScript, and the page still works offline if you never open a video
- a safe **Try It on Your Lab** exercise with placeholder values and a checkbox "Done when"

The visual system comes from the `explaining-with-diagrams` skill and the original [WireGuard, Explained with Pictures](templates/wireguard-example.html) page. Contributors can copy [`templates/template.html`](templates/template.html) to start a new lesson.

### Video policy

- Every video ID is verified against YouTube's oEmbed endpoint before it ships.
- `python3 scripts/verify_site.py --online` re-checks every embedded ID.
- Channel names in the Video Library are taken from YouTube metadata, not memory.

### Sanitization promise

This repo is public, so real infrastructure values never appear here:

- no real LAN / tailnet / public IPs — use `<NAS_IP>`, `<DESKTOP_IP>`, `<TAILNET_IP>`, `<ROUTER_IP>`
- no real tailnet domain, ntfy topic, hostnames, tokens, API keys, or `.env` contents
- no personal filesystem paths (use `/path/to/...` or `<COMPOSE_FILE>`)

`scripts/verify_site.py` fails the build if a known banned string appears.

---

## Run it locally

No build step needed. Either open `index.html` directly in a browser, or serve the folder:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Verify before you push

```bash
python3 scripts/verify_site.py            # fast, offline checks
python3 scripts/verify_site.py --online   # also re-checks every YouTube ID
```

## Contributing

Issues and PRs with fixes, clearer analogies, or corrected diagrams are welcome. Please run the verifier and keep the sanitization rules above. New lessons should follow the structure in `templates/template.html`.

## Credits

Built from a live homelab's deployment notes and lessons learned; the picture-first format is based on `wireguard-for-kids.html`.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 mightyman007.
