# پرامپت‌های توسعه با جنگو

از جدول پایین پرامپت مناسب رو انتخاب کنین. اگه دستیار کدنویسی‌تون به پروژه دسترسی داره، مسیر فایل و توضیح کار رو بهش بدین. مثلاً این پیام رو بفرستین.

> طبق `prompts/maintenance/refactor.md` فایل `users/services/notifier.py` رو بررسی کن. می‌خوام انتخاب بین ایمیل و پیامک راحت‌تر خونده بشه. قبل از تغییر کد، پلنت رو فارسی بگو.

برای کپی مستقیم، متن داخل کادر هر فایل رو بردارین و جای عبارت‌های داخل `[ ]` اطلاعات پروژه‌تون رو بذارین. پرامپت‌ها انگلیسی‌ان، ولی می‌تونین درخواستتون رو فارسی بنویسین.

| می‌خوام… | پرامپت |
|---|---|
| یه تغییر کوچیک رو توی یه چت انجام بدم | [فیچر کوچیک](development/small-feature.md) |
| قبل از کدنویسی، نیازها و طراحی فیچر رو مشخص کنم | [طراحی فیچر](development/plan-feature.md) |
| از روی پلن تأییدشده کد و تست بنویسم | [پیاده‌سازی فیچر](development/build-feature.md) |
| یه فیچر بزرگ رو از بررسی نیازها تا قبل از مرج، مرحله‌به‌مرحله جلو ببرم | [۷ مرحله در ۲ چت](development/large-feature.md) |
| برای کد فعلی تست بنویسم | [تست با pytest](testing/existing-feature.md) |
| کد رو بدون تغییر رفتارش تمیز کنم | [ریفکتور مرحله‌به‌مرحله](maintenance/refactor.md) |
| تغییرات رو به یه دستیار دیگه برای بررسی بدم | [گرفتن نظر دوم](review/second-opinion.md) |
| دسترسی‌ها و تنظیمات امنیتی رو بررسی کنم | [بازبینی امنیتی](review/security-review.md) |
| پکیج‌ها و ایمیج‌های داکر رو بررسی یا آپدیت کنم | [آپدیت وابستگی‌ها](maintenance/dependency-updates.md) |
| یه مفهوم رو با مثال از همین پروژه یاد بگیرم | [آموزش قدم‌به‌قدم](learning/learn-a-concept.md) |
| قبل از کامیت، تغییرات رو بفهمم و دسته‌بندی کنم | [مرور تغییرات](learning/commit-walkthrough.md) |

## کدوم مسیر به کارم میاد؟

- **تغییر کوچیک** مثل نمایش پیام «نتیجه‌ای پیدا نشد» توی پنل رو با [یه پرامپت](development/small-feature.md) انجام بدین.
- **فیچر جدید** مثل اپ یادداشت‌ها رو توی چت اول [طراحی کنین](development/plan-feature.md) و توی چت دوم [بسازین و تست کنین](development/build-feature.md).
- **فیچر بزرگ** مثل اشتراک‌گذاری یادداشت با لینک قابل لغو رو با [راهنمای ۷ مرحله‌ای](development/large-feature.md) جلو ببرین. هر بار فقط کادر همون مرحله رو بفرستین. برای طراحی، `review` منتظر تأییدتون می‌مونه و `autonomous` پلن رو مستقیم می‌نویسه.

## English

Pass the file path and your task to a coding assistant with repository access, or copy the fenced prompt and fill in the brackets. Ask for the response in your preferred language.

- **Build** · [Small change](development/small-feature.md) or [plan a feature](development/plan-feature.md) and [implement it in a new chat](development/build-feature.md) using the same slug.
- **Large features** · [Seven steps in two chats](development/large-feature.md#english) with a choice of design mode and separate prompts for review, testing and integration.
- **Improve code** · [Test existing behavior](testing/existing-feature.md) before [refactoring](maintenance/refactor.md).
- **Review** · [Second opinion](review/second-opinion.md), [security controls](review/security-review.md), [dependency updates](maintenance/dependency-updates.md).
- **Learn** · [Explore a concept](learning/learn-a-concept.md) or [walk through a diff before committing](learning/commit-walkthrough.md).
