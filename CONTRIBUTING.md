# Contributing to ShotLoop / مشارکت در شات‌لوپ

Thanks for helping improve a bilingual, offline-first creative research tool. Good contributions are small, reproducible, and honest about their evidence.

## Start here
1. Fork the repository and create a focused branch from current `main`. Keep historical release tags and download files intact.
2. Use Python 3.9 or later and run the offline suite before and after the change:
   ```bash
   python -m unittest discover -s tests -v
   ```
   Media checks require FFmpeg and ffprobe on PATH; if unavailable, disclose skipped tests. Live credentials are not needed.
3. Reproduce the [synthetic example](examples/DEMO.md) as appropriate. For a bug, add a small fixture or regression test. Keep generated private output outside the checkout.
4. Explain the problem, change, test results, and remaining limits in a focused pull request; use the [bug or idea template](https://github.com/reallabsprojects/shotloop/issues/new/choose) for feedback or problems.
5. Respect the scoped [MIT License](LICENSE), [NOTICE](NOTICE.md), third-party rights, and [SECURITY.md](SECURITY.md). No trademark or visual-asset license is implied. Do not add credentials, private analytics, real identifiers, or unauthorized assets.

## Small starter tasks
- Add an anonymized synthetic CSV/JSON fixture and matching regression test.
- Improve FA/EN instructions or glossary for the same workflow.
- Check keyboard navigation, RTL/LTR switching, and contrast in the static site.
- Improve example documentation, without presenting synthetic numbers as real performance.

<div dir="rtl">

## چگونه مشارکت کنیم؟
یک شاخهٔ مستقل از main بسازید، تغییر کوچک و مشخص انجام دهید و قبل و بعد از آن تست آفلاین بالا را اجرا کنید. در تغییرات رسانه‌ای، وضعیت نصب FFmpeg و تست‌های ردشده یا اجرا‌نشده را مشخص کنید. از دادهٔ ساختگی نمونه استفاده کنید؛ برای هر ایراد، مراحل بازتولید و نتیجهٔ واقعی و مورد انتظار را ثبت کنید.

**کارهای مناسب برای شروع:** افزودن نمونهٔ ساختگی و آزمون، اصلاح راهنمای فارسی و انگلیسی، بررسی دسترسی صفحه‌کلید و راست‌چین/چپ‌چین و کنتراست سایت، و بهبود توضیح نمونه‌ها.

**حریم خصوصی و حقوق:** کلید API، توکن، آمار خصوصی، شناسهٔ واقعی یا فایل خروجی حساب را وارد مخزن یا Issue نکنید. مجوز MIT فقط در محدودهٔ نرم‌افزار و مستندات اصیل تعریف‌شده در LICENSE اعمال می‌شود؛ هویت بصری و دارایی‌های دیگر مشمول آن نیستند. نسخه‌ها و فایل‌های انتشار قدیمی را تغییر ندهید.

</div>

## Reproducible feedback

Before opening a report, search existing issues and identify the exact release, operating system or host, expected behavior and actual result. Prefer a disposable example and synthetic or otherwise authorized data. Remove secrets, personal paths and identifying details. Preserve the project's license and notices; public availability alone does not grant rights to third-party materials or proprietary source. Check the [release-readiness checklist](RELEASE_CHECKLIST.md) and follow [security reporting instructions](SECURITY.md) for vulnerabilities.
