# Release checklist · ShotLoop

## Current main and release scope - 2026-12-27

v3.0.3-rc.2 source-only prerelease; downloadable standalone skill remains v3.0.3-rc.1. Main documentation/CI commit [4b88cd7feaf81e332e41499b386bfc1169bba4ee](https://github.com/reallabsprojects/shotloop/commit/4b88cd7feaf81e332e41499b386bfc1169bba4ee); not a new release. 24 offline Linux tests passed locally on this exact commit. GitHub Check Shotloop run 52123196874 completed successfully for Python 3.10 and 3.12. [Check Shotloop](https://github.com/reallabsprojects/shotloop/actions/runs/52123196874).

[95-control Real Labs release evidence register](docs/RELEASE_STANDARD_V2.md) and [support/recovery](docs/SUPPORT.md). Historical checklist below is preserved; references labelled current in older dated records refer to those historical snapshots. Keep unfinished P0 gates open.

# چک‌لیست انتشار

[Real Labs master checklist](https://github.com/reallabsprojects/reallabsprojects/blob/main/RELEASE_CHECKLIST.md) · [Current public release](https://github.com/reallabsprojects/shotloop/releases/tag/v3.0.3-rc.1) · [Website](https://reallabsprojects.github.io/shotloop/)

**Audit date / تاریخ بررسی:** 2026-12-22. **Tag:** `v3.0.3-rc.1`. **Main evidence snapshot:** [`11d3831`](https://github.com/reallabsprojects/shotloop/tree/11d3831bc377a86b46158222996fd5cc29a4a145).

**Scope / دامنه:** Public v3.0.3-rc.1, offline analysis and content-planning skill; synthetic examples, not guaranteed viral growth. / اسکیل پیش‌انتشار؛ مثال ساختگی، بدون تضمین رشد.

`[x]` = documented evidence at the pinned snapshot (not a blanket certification). `[ ]` = pending or not verified for the stated build; do not tick without evidence. / تایید فقط برای شواهد مشخص این نسخه؛ موارد باز باید مستند و آزموده شوند.

## Current-release record / وضعیت نسخهٔ فعلی

- [x] Release stage and exact public scope / نوع انتشار و محدوده: Public v3.0.3-rc.1, offline analysis and content-planning skill; synthetic examples, not guaranteed viral growth. / اسکیل پیش‌انتشار؛ مثال ساختگی، بدون تضمین رشد.
- [x] Tag and public download identity / تطبیق تگ و فایل: `v3.0.3-rc.1`; public release API identifies it as a prerelease. README identifies the current release; website and release page returned HTTP 200 on this audit. Review all labels again for each new build.
- [x] Recorded QA and limits / گزارش آزمون و محدودیت: 24/24 offline Linux incl. synthetic FFmpeg; Windows 21 passed, 3 FFmpeg skips. / آزمون حساب واقعی و میزبان واقعی تأیید نشده.
- [ ] Clean installation/upgrade/rollback or supported portable/host startup / نصب و ارتقا و بازگردانی کامل: only the checks documented above are evidenced; complete outstanding product-specific gates below.
- [ ] Direct release assets, SHA-256 manifest and downloads / پیوست ریلیز و هش: Immutable raw download links in release notes; native release assets absent / لینک ثابت در توضیحات؛ پیوست مستقیم هنوز ندارد. A checksum is not a publisher signature; see links below. Retest exact bytes and manifest before new release.
- [x] Visual evidence is scoped / تصویر و دمو: Illustrated brand cover and reproducible synthetic demo, not actual analytics of a live account. / مثال ساختگی با برچسب.
- [x] License and third-party rights are documented / حقوق و مجوز: [Scoped MIT](LICENSE) for original code/docs only, [NOTICE](NOTICE.md); brand, media, fonts and third-party material excluded.
- [x] Existing project guides and support / راهنما، مستندات و گزارش مشکل: [release](docs/RELEASE.md), [example and demo](examples/DEMO.md), [security](SECURITY.md), [changelog](CHANGELOG.md). Issue templates exist. Creator: Amir Mirbagheri · Real Labs.
- [ ] Scan source/artifact secrets for the next release and record SHA-256/SBOM/provenance for new artifact / بررسی مجدد اسرار و فایل‌ها؛ no new build is produced by this documentation change.
- [ ] Final public verification before announcing a new release / بررسی پروفایل، صفحهٔ ریلیز، سایت، دانلود برای نسخهٔ بعدی.

## Versioned downloads / دانلود و صحت فایل

Immutable raw download links in release notes; native release assets absent / لینک ثابت در توضیحات؛ پیوست مستقیم هنوز ندارد

- [Skill ZIP](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-Skill.zip) — HTTP 200 on audit
- [Source ZIP](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-Source.zip) — HTTP 200 on audit
- [SHA-256 manifest](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-SHA256SUMS.txt) — HTTP 200 on audit

## Product-specific release gates / آزمون‌های لازم قبل از نسخهٔ بعدی

- [ ] Test real host and optional platform APIs with authorized accounts, provenance, redacted exports and no scraped/private data committed. / تست میزبان و حساب مجاز.
- [ ] Run Windows FFmpeg/ffprobe tests with installed supported tools and verify captions/audio/video lengths, malformed input, and rollback. / تست کامل رسانهٔ ویندوز.
- [ ] Attach exact RC ZIPs and checksum to native release assets; root legacy checksum files belong to historical v3.0.1 and should not be confused with RC. / تفکیک هش تاریخی و نسخهٔ جاری.

## Required for every next release / الزامات هر انتشار بعدی

- [ ] Record exact tag, commit, version, supported platforms, release type, build commands, artifact names, platform/architecture, and rollback path. / ثبت نسخه، محیط و مسیر بازگردانی.
- [ ] Run automated tests and user-visible smoke; record pass/fail/skip and unsupported paths; distinguish live device/network from simulation. / ثبت نتایج واقعی.
- [ ] Verify checksums against exact downloadable bytes, verify publisher signatures if claimed, and ensure download links work. / هش و امضای واقعی.
- [ ] Update FA/EN README, About, changelog, versioned release notes, site, actual current-build image/demo and known limitations. / هماهنگی تمام مستندات و رسانه‌ها.
- [ ] Check third-party licenses, artwork/fonts, privacy/security documentation and source/asset secret scans; do not publish private data or broaden licensing. / بررسی حقوق، حریم خصوصی و امنیت.
- [ ] Confirm backup/restore where user data is held, accessibility and performance; preserve existing release tags and assets. / حفظ داده و نسخه‌های قبلی.
- [ ] Verify public links and actual release state after publishing, then announce to approved channels; track genuine feedback, issues and traffic. / بررسی پس از انتشار و بازخورد واقعی.

**Release sign-off / تأیید نهایی:** pending for the next release. A documentation audit is not a new binary release, stability claim or security certification.

## 2026-12-24 source-only v3.0.3-rc.2 evidence

- [x] Issue #1 scoped keyboard contrast and FA/EN reflow checks verified in isolated Windows headless Chrome 159.0.8154.113 (six cases); [report and limitations](docs/ACCESSIBILITY-QA.md). This is not a full accessibility certification.
- [x] Offline Linux regression suite 24/24. Windows FFmpeg/ffprobe are not on PATH; Windows media testing remains open.
- [ ] Verify the actual source-only prerelease page, assets and checksums after publication. Existing RC1 skill remains unchanged.
