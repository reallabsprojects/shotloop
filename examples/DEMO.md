# Synthetic visual report / گزارش تصویری نمونه

**Synthetic fixture; these are not real account results.** داده‌ها فقط آموزشی هستند و از حساب واقعی نیامده‌اند.

![ShotLoop synthetic 24-hour experiment](../docs/assets/shotloop-demo-report.svg)

Run the two public CLI commands below in the repository root. No API connection or account access is needed. Use a new output directory.

```bash
python skills/design-social-content/scripts/collect.py import Instagram examples/reels.csv --origin fixture --source demo --as-of 2026-10-12T12:00:00Z --out ../studio-demo
python skills/design-social-content/scripts/learn.py measure ../studio-demo/matched.csv examples/plan.json
```

[Input fixture](reels.csv) · [Decision policy](plan.json) · [Actual saved CLI output](synthetic-demo-result.json)

| Result | Sends per 1,000 reached | Average watch time | Watch-time guardrail |
|---|---:|---:|---|
| Median of 3 reference Reels | 10 | 6.4 s | Reference |
| B1 | 12 | 6.1 s | Fail: lost 0.3 s |
| B2 | 14 | 6.5 s | Pass: gained 0.1 s |

The preregistered maximum loss is 0.2 seconds, so the minimum acceptable watch time is 6.2 seconds. The actual CLI verdict is `hold_guardrail`. Retest before adopting. No live data, private records, or performance claims.

<div dir="rtl">

نتیجهٔ محاسبهٔ واقعی اسکیل روی دادهٔ ساختگی: شروع B1 تعداد ارسال را افزایش داده، اما افت زمان تماشا از حد مجاز بیشتر است. B2 در همین نمونه از هر دو شرط عبور کرده؛ با این حال نتیجهٔ کلی توقف و تکرار آزمون است، نه ادعای رشد واقعی.

</div>

The report graphic and synthetic sample data are excluded from the scoped software MIT grant. See [NOTICE](../NOTICE.md) and [asset rights](../docs/ASSET-RIGHTS.md).
