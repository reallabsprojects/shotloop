# Collecting evidence • راهنمای ورود آمار

[English overview](../README.md) · [فارسی](../README.fa.md) · [Official provider links](../skills/design-social-content/references/research.md)

Run from the root of the repository. Write only to a **new folder inside an existing private parent**, outside the repository. Use a different directory for each observation. The examples below use sibling folders.

## ورود فایل با سرستون فارسی

<div dir="rtl">

در [نمونهٔ فارسی](../examples/mapped.fa.csv) ستون یادداشت کنار گذاشته می‌شود و چهار ستون با [نقشهٔ نام‌ها](../examples/columns.fa.json) خوانده می‌شوند. در سطر سوم، دسترسی و اشتراک‌گذاری هر دو صفرند. زمان تماشا خالی است. تقسیم بر صفر نباید به گزارش نرخ منجر شود. چون نمونهٔ فارسی مشخصات گروه مقایسه را ندارد، فقط دو فایل آمار و منشأ داده ساخته می‌شود.

</div>

```bash
python skills/design-social-content/scripts/collect.py import Instagram examples/mapped.fa.csv --origin fixture --source demo-fa --as-of 2026-10-12T12:00:00Z --map examples/columns.fa.json --out ../studio-fa
```

<div dir="rtl">

برای آمار خودت از مسیر واقعی فایل، تاریخ واقعی مشاهده با اختلاف ساعت و `--origin export` استفاده کن. نام سمت چپ در فایل نقشه نام استاندارد است و سمت راست باید دقیقاً با سرستون خروجی یکی باشد. برای هر پلتفرم و هر زمان مشاهده، فایل جدا بده. از نام مستعار حساب استفاده کن. عبارت‌هایی مثل «۱۲ هزار» و «۱۲K» را به عدد دقیق تبدیل نکن.

</div>

## Read-only requests

Configure secrets through the local environment or secret manager used to run the process. The CLI does not load .env files. Substitute the uppercase media placeholders below with authorized numeric IDs. Never put a token in a command, prompt, source label or issue.

```bash
python skills/design-social-content/scripts/collect.py search "motion typography" --region US --since 2026-01-01T00:00:00Z --limit 5 --out ../yt-discovery
python skills/design-social-content/scripts/collect.py pull youtube UXqq0ZvbOnk u9lj-c29dxI --out ../yt-snapshot
python skills/design-social-content/scripts/collect.py pull instagram MEDIA_ID --metrics reach,saved,shares --out ../ig-snapshot
python skills/design-social-content/scripts/collect.py pull tiktok VIDEO_ID --out ../tt-snapshot
python skills/design-social-content/scripts/collect.py pull github psf/requests --out ../gh-snapshot
```

| Provider | This adapter's scope per request | Interpretation |
| --- | --- | --- |
| YouTube | One relevance page followed by a statistics lookup, or up to 50 distinct IDs | Public views, likes and comments when visible. Search region does not establish viewer location. |
| Instagram | One authorized media item with lifetime fields | Choose supported metrics. A lifetime total cannot reconstruct the first 24 hours. |
| TikTok | Up to 20 authorized video IDs | Views, likes, comments and shares if provided. |
| GitHub | One public owner/repository | Developer interest, separate from media performance. |

To inspect an already captured first-party response, use `replay`. Supply the original capture time, including UTC offset. For Instagram also pass `--media-id`. This example is a template for an existing private file.

```bash
python skills/design-social-content/scripts/collect.py replay github ../private/repository.json --source repo-api --as-of 2026-10-12T12:00:00Z --out ../repo-replay
```

## Input contract

- Input is a UTF-8 table with a comma, semicolon or tab separator, or a JSON array with one flat object per post. Provide `post_id` and at least one usable metric per row. CSV rows must include a field for every header (use an explicit empty field for a missing metric); duplicate JSON keys are rejected. Preserve IDs as strings. Supply a map for non-standard or extra columns. An accepted import validates format, not authenticity.
- Choose `export` for a native file, `connector` for an authorized report, `public_index` for observations from search results and `fixture` for a demo. Keep the date of the underlying data separate from retrieval time if uncertain. No indexed count should appear as a fresh API read.
- To compare groups, supply `account`, `surface`, `distribution`, `window`, `cohort` and `role` (`baseline` or `target`). The platform can come from the command. Keep the account, placement, window, cohort and promotion status consistent. Do not mix lifetime counters with 24-hour observations.
- Do not map shares to sends or impressions to reach. Use `avg_watch_s` for seconds, `ctr_pct` for percent units and exact counts for `views`, `sends`, `shares` and `reach`. [The comparison module](../skills/design-social-content/scripts/compare.py) lists more supported fields and derived rates.

## Output contract

| File | When written | Contents |
| --- | --- | --- |
| `evidence.json` | Successful run | Provider, origin, observed time, context, known gaps, normalized records and input digest for local files |
| `counters.csv` | Successful run | Selected metrics, scope and source columns. Missing values stay empty. |
| `matched.csv` | Eligible export, connector or demo with full labels | Data for matched analysis. Keep the evidence file beside it. |
| `comparison.json` | Same as matched.csv | Grouped comparisons and caveats |

For trend research, repeat the same observation for comparable time windows. Keep the original timestamps. See [the trend guide](../skills/design-social-content/references/growth.md) for a three-point example and handling of stale observations. To learn from an experiment, use [the example plan](../examples/plan.json) as a structural reference and define the test before reviewing results. Keep synthetic tests out of project memory.

## When data is missing

Check access and scope on authorization errors. Let quota recover on rate limits. If a counter is hidden, preserve the gap. If a provider changes its schema, consult the linked provider documentation and capture a fresh authorized response. If there is no connection, continue with an authorized file or publicly visible material and label the limits.
