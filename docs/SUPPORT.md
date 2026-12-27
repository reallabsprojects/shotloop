# ShotLoop support and recovery

The source-only RC2 and existing standalone RC1 skill package differ. Check the exact tag and package before troubleshooting. The tool offers offline analysis and planning; live account access and media generation depend on the host.

- Start with [README](../README.md), the [synthetic demo](../examples/DEMO.md), [data mapping](DATA.md) and [release notes](RELEASE.md). Use a new output directory for each run. Follow the documented host-specific installation steps without replacing a working skill.
- CSV mapping/import errors: keep the original export read-only, compare headers with the documented schema, redact account identifiers, and reproduce with a synthetic fixture. Do not substitute unknown metrics with fabricated numbers.
- Video timing or tools unavailable: verify FFmpeg and ffprobe on PATH; preserve originals, run checks on a copy and record actual tool versions. Do not claim media repair passed when checks were skipped.
- Rollback: retain the previous exact standalone package and a separate copy of any project-local settings and output. Restore only that reviewed project-local copy if an upgrade fails, keeping source/skill versions distinct. Native host recovery has not been verified.
- No background polling or posting. Do not provide private analytics, account tokens, unauthorized media or personal identifiers in bug reports. Use [CONTRIBUTING](../CONTRIBUTING.md) and [SECURITY](../SECURITY.md).
