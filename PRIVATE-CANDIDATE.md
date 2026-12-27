# Private engineering candidate - 2026-12-27
**NOT A PUBLIC RELEASE; do not install or publish automatically.**

- Public baseline: v3.0.3-rc.2 source-only, v3.0.3-rc.1 standalone.
- Verified public main: `85511fcdc7cdc597350eafa9e32f20f72d8cf507`.
- Candidate modifications: P03 preserves original 21-member scope with optional artwork metadata omitted; public source/standalone remain separate. Canonical MIT body unchanged; previous exact scope copied verbatim into root and skill NOTICE. Existing brand and runtime files remain unchanged.
- Source and standalone archive build metadata identify the private candidate commit separately. The runtime version stays at the public baseline until an approved new version/tag; archive labels explicitly say PRIVATE, and historic public release assets remain immutable.
- Local QA: Previous RC2 standalone package: 24 offline tests + 5 builder regression tests. This integrated candidate must be independently reverified after packaging. Candidate extraction/reproducibility evidence is supplied separately.
- Release blockers: Owner must review any proposed canonical LICENSE presentation before public merge. Test Windows FFmpeg and supported host activation; preserve code/docs-only scope, no live account or posting.
- No new license grant, user count, stable claim, public release, tag, or signed publisher assertion is made. Preserve all existing rights notices and relevant third-party terms. No owner approval to publish this candidate is inferred from the engineering handoff.

Review [release checklist](RELEASE_CHECKLIST.md), [95-control evidence register](docs/RELEASE_STANDARD_V2.md), and [support/recovery](docs/SUPPORT.md).
