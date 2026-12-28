> **Current downloadable skill package: [v3.0.3-rc.1](https://github.com/reallabsprojects/shotloop/releases/tag/v3.0.3-rc.1)** · [Release history](https://github.com/reallabsprojects/shotloop/releases) · [Website](https://reallabsprojects.github.io/shotloop/) · [Previous v3.0.1 package](https://github.com/reallabsprojects/shotloop/releases/tag/v3.0.1) · [Skill ZIP](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-Skill.zip) · [Release checksums](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-SHA256SUMS.txt)

**Source-only v3.0.3-rc.2:** small demo keyboard-focus contrast fix; the existing downloadable skill remains v3.0.3-rc.1. [Accessibility QA and limits](docs/ACCESSIBILITY-QA.md). No runtime Python or metrics changes.

![Shotloop by Real Labs. A pause is a clue.](brand/social-preview.png)

# Shotloop

[فارسی](README.fa.md) · [Data sources](skills/design-social-content/references/research.md) · [Brand book](brand/Shotloop-Brandbook.pdf) · [Release guide](docs/RELEASE.md) · [Contributing](CONTRIBUTING.md)

**What should we film next, and how will we know if it worked?** Shotloop helps a creator answer both questions. It combines an English–Persian agent skill with local Python tools for research, video direction and post analysis.

The agent can inspect accessible references, design an original shoot and check an edit. The Python tools work independently for data collection, comparison and technical video checks. Your host supplies the language model, any media generation tools and optional account connections. There is no background polling or posting.

## Try a complete experiment offline

Run these commands from the repository root with Python 3.9 or later. Use `python3` or `py -3` if needed. Collection and analytics use the standard library. The output folder must be new.

```bash
python skills/design-social-content/scripts/collect.py import Instagram examples/reels.csv --origin fixture --source demo --as-of 2026-10-12T12:00:00Z --out ../studio-demo
python skills/design-social-content/scripts/learn.py measure ../studio-demo/matched.csv examples/plan.json
```

All example posts are synthetic. Three reference Reels have a median of **10 sends per 1,000 accounts reached** after 24 hours. B1 got 12 and B2 got 14. B1 also lost 0.3 seconds of average watch time against an allowed loss of 0.2. The result is `hold_guardrail`. Retest the opening before adopting it.

![Synthetic fixture visual report](docs/assets/shotloop-demo-report.svg)

[Visual report, reproducible CLI walkthrough and actual output](examples/DEMO.md).

For a Persian export with custom headers, try [the mapping example](docs/DATA.md). To run the offline suite use `python -m unittest discover -s tests -v`.

## Research real posts

| Source | What you can collect | Access |
| --- | --- | --- |
| YouTube | Topic search followed by public video statistics, or a list of IDs | `YOUTUBE_API_KEY` |
| Instagram | Supported lifetime insights for one authorized media ID | Instagram Login, `INSTAGRAM_API_VERSION`, `INSTAGRAM_ACCESS_TOKEN` |
| TikTok | Counts for authorized video IDs | `TIKTOK_ACCESS_TOKEN` with `video.list` |
| GitHub | Public repository stars, forks and subscribers for context | Public metadata |
| Native exports | Selected columns in UTF-8 CSV, TSV or flat JSON | Your own export |
| Connected analytics | Account reports available to an authorized agent, including Metricool where connected | Host connector, separate from the CLI |

```bash
python skills/design-social-content/scripts/collect.py pull github psf/requests --out ../repo-snapshot
python skills/design-social-content/scripts/collect.py search "motion typography" --region US --limit 8 --out ../video-research
```

The second command requires a configured key and uses API quota. [More commands and outputs](docs/DATA.md) · [Provider documentation](skills/design-social-content/references/research.md) · [Handling private data](SECURITY.md)

Each observation keeps its source and capture time. Public plays, account reach and sends measure different things. Public search can suggest a reference. Watch the video and check its fit before drawing creative conclusions. A single view count cannot establish growth.

## Use with an agent

For a compatible host, copy the complete [design-social-content](skills/design-social-content/) directory into that host's skill directory. Keep its folder name and relative paths. Follow the host's reload instructions. For standalone data work, run the scripts directly. Local video analysis, repair and assembly need FFmpeg and ffprobe on PATH.

> Use $design-social-content to compare these Reels at 24 hours. Show where each number came from, then write one new opening and a shot list. Keep the product demo unchanged.

| Decision | Guide |
| --- | --- |
| Which approved file belongs in this cut? | [Brand memory and revisions](skills/design-social-content/references/brand.md) |
| Is the format taking off across creators? | [Comparable observations over time](skills/design-social-content/references/growth.md) |
| Which reference is relevant to this audience? | [Reference fit](skills/design-social-content/references/viral.md) |
| What should the editor cut or repair? | [Direction and quality checks](skills/design-social-content/references/direction.md) |
| What does the release teach us? | [Measurement](skills/design-social-content/references/measurement.md) |

## Project identity

[Identity and lettering](brand/README.md) · [Brand motion](brand/applications/Shotloop-Intro.mp4) · [Design tokens](brand/tokens.json) · [Editable guide](brand/guide/) · [Release notes](CHANGELOG.md) · [Rights](NOTICE.md)

A Real Labs project by Amir Mirbagheri. Starting with v3.0.2, original software code and documentation are available under the [MIT License](LICENSE). Logos, visual identity, artwork, media, fonts, third-party materials and standalone example data are excluded; see [Rights and credits](NOTICE.md). Earlier release packages retain their original terms.

[Release readiness checklist / چک‌لیست انتشار و وضعیت آزمون‌ها](RELEASE_CHECKLIST.md)

### Private scoped packaging review
The private candidate keeps the existing MIT grant limited to original software and software documentation. The MIT text is canonical; the exact previous scope is preserved verbatim in [NOTICE.md](NOTICE.md) and in the standalone skill notice. Brand, artwork, fonts, media, third-party material and standalone example data are excluded; no trademark rights are granted. No public release or license change has been made. The current downloadable public skill remains RC1 and the public source release remains RC2 until separate release approval.

## Start exploring in about 60 seconds

With Python 3.9+ prepared, run the documented local offline import and measure on synthetic fixtures in a new output folder. Downloadable skill remains RC1; source RC2.

This is a short orientation, not an installation-time promise. Prepare documented prerequisites before running local examples. See the [release readiness checklist](RELEASE_CHECKLIST.md) for known limits and exact version evidence.

[Roadmap and feedback priorities](ROADMAP.md) · [راهنمای فارسی](README.fa.md)

**Feedback:** Report unclear guardrail or sanitized import format; no account tokens. [Issues](https://github.com/reallabsprojects/shotloop/issues). Use SECURITY for vulnerability reports; no private data.
