# Preparing a GitHub release • راهنمای انتشار

## مشخصات پیشنهادی

<div dir="rtl">

نام پیشنهادی مخزن `shotloop` و عنوان نسخه `Shotloop v3.0.1` است. پیش از عمومی کردن، دربارهٔ مجوز استفاده از کد و دارایی‌های بصری تصمیم بگیر. نام Real Labs را در نشان و متن معرفی بررسی کن. هیچ کلید دسترسی، گزارش خصوصی یا خروجی حساب را به مخزن اضافه نکن.

بستهٔ فشرده شامل پوشهٔ اصلی پروژه است. بعد از استخراج، همان پوشه‌ای را که فایل README.md در آن است به‌عنوان ریشهٔ مخزن انتخاب کن. اگر از فایل bundle استفاده می‌کنی، نیازی به استخراج نسخهٔ فشرده نیست. پس از ساخت نسخهٔ محلی، پیش از ارسال به گیت‌هاب فهرست فایل‌ها، شاخه و برچسب انتشار را بررسی کن.

</div>

## Current licensing revision

Version 3.0.2 adds the scoped MIT license for original software and documentation. Include both LICENSE and NOTICE.md in the standalone skill ZIP. Keep the existing v3.0.1 archive and tag unchanged. The original bundle instructions below refer to that historical package.

## Current prerelease candidate

The v3.0.3-rc.2 **source-only** revision improves the website demo focus indicator. The existing downloadable v3.0.3-rc.1 skill remains the same; its malformed-input and media-timing fixes are preserved. License scope remains the same as v3.0.2. See [accessibility evidence](ACCESSIBILITY-QA.md). The 3.0.1 metadata and bundle instructions below are historical.

## Historical project metadata

| Setting | Suggested value |
| --- | --- |
| Repository | `shotloop` |
| Branch | `main` |
| Release | `Shotloop v3.0.1` |
| Tag | `v3.0.1` |
| About | Bilingual research and production tools for social video. Trace post metrics, plan shots and review experiments. |
| Topics | `social-analytics`, `video-production`, `agent-skills`, `youtube`, `content-strategy`, `python`, `persian` |
| Social preview | [social-preview.png](../brand/social-preview.png) · 1280 × 640 |
| Avatar | [Avatar.png](../brand/applications/Avatar.png) · 1024 × 1024 |

## Open the source locally

Use one of these two options from a new directory containing the downloaded files. The archive is a portable copy of the source tree. The Git bundle also carries the local main branch and release tag. Neither option connects an account.

```bash
tar -xzf Shotloop-3.0.1.tar.gz
```

```bash
git clone Shotloop-3.0.1.bundle shotloop
```

When using the bundle, the initial origin points to the local file. Remove that local origin or change it to the intended destination before publishing. Do not upload the bundle as the repository contents.

## Preflight

1. Open the extracted or cloned folder. Check the original files with `sha256sum -c SHA256SUMS` where available. Run `python -m unittest discover -s tests -v` and the [offline demo](../README.md). The checksum list describes the supplied distribution. Regenerate it or remove it when changing the files.
2. Review [the rights notice](../NOTICE.md). Decide whether to grant a code license, define the treatment of the brand assets and update both README files accordingly. A license choice is separate from making a repository visible.
3. Check all tracked files and any history for secrets, identifiers and private reports. Use the root of this folder for the source. Keep .github and .gitignore. Do not add local analytics runs.
4. Choose the destination account and visibility. Set the About text, topics and social preview. Check that the README cover and Persian links render correctly on mobile. Review automated check results if Actions is enabled.
5. For an unchanged bundle, use the included tag. If you have amended the release locally, point your new release tag at the reviewed revision before publishing. Attach the brand book and matching source archive if desired.

## Suggested release copy

Shotloop 3.0.1 pairs a bilingual design system with research and production tools for social video teams. Search YouTube, inspect authorized post metrics or import a native export with English or Persian column names. Trace every result to its observation time, compare similar posts and choose one change for the next shoot. Try the included offline example without connecting an account.

## متن فارسی معرفی

شات‌لوپ به تیم تولید ویدیو کمک می‌کند از روی آمار قابل پیگیری، شروع ویدیوی بعدی را انتخاب کند. یک موضوع را در یوتیوب جست‌وجو کن یا گزارش حساب خودت را وارد کن. پست‌های هم‌شرایط را کنار هم ببین و یک تغییر مشخص را برای ویدیوی بعدی بسنج. نسخهٔ ۳ با مثال فارسی و راهنمای تصویری دوزبانه ارائه می‌شود.

## Checksum files serve different purposes

- [Root SHA256SUMS](../SHA256SUMS): manifest for the current checked-out source tree; excludes itself. Check it from the repository root with `sha256sum -c SHA256SUMS`.
- [Historical v3.0.1 package SHA256SUMS](../Shotloop-3.0.1-SHA256SUMS.txt): checks the original public skill ZIP from that tag; intentionally preserved, not a second current-tree manifest.
- [v3.0.3-rc.1 download manifest](https://raw.githubusercontent.com/reallabsprojects/shotloop/246072266937d3578b2d1d15f903b675d4f8b6bb/release-assets/ShotLoop-3.0.3-rc.1-SHA256SUMS.txt): verifies the exact separately published source and skill ZIPs, not an arbitrary checkout.

Do not delete or merge these manifests: their targets and version scopes differ. The tagged prerelease source and archive manifest remain immutable.

## GitHub Pages deployment

The bilingual static site is under `docs/` with relative assets and `.nojekyll`. To enable GitHub Pages, choose **Deploy from a branch → main → /docs**. Check both FA and EN routes and the release links after build. The current official site is [GitHub Pages](https://reallabsprojects.github.io/shotloop/). The [earlier hosted showcase](https://shotloop-studio.paddedglint128.chatgpt.site) is a historical external site; the GitHub Pages site is the canonical current link.
