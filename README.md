# CS course projects

Thirteen practice projects, one for each of the 13 courses in the plan that do not end in a certificate: 8 from AWS Educate and 5 from Cisco Networking Academy. Each project turns a course into something you can point at afterwards: a document, a table, a diagram, a small data set, or a script with a result you can check.

Every project runs offline or on paper, with synthetic data. No cloud account, no real network, no real device, no malicious sample, and no claim about output a project did not produce. Each one is a training suggestion written for this repository, not an official requirement of the platform's badge, and not one of the platform's own assessments.

## Status

All thirteen projects are built and tested. Every folder holds working code, tests, a bilingual README and a requirements file. A project moves to `in progress` when its artifacts start landing in its folder, and to `done` when its acceptance criteria can be checked from the files in this repository.

## AWS Educate — 8 projects, 90 minutes each

| # | course | project | time | status |
| --- | --- | --- | --- | --- |
| 1 | [Cloud 101](aws-educate/cloud-101/README.md) | خريطة خدمات وتصميم من ثلاث طبقات | 90 min | done — 11 tests |
| 2 | [Getting Started with Compute](aws-educate/compute/README.md) | محاكاة نسخة حوسبة محلية | 90 min | done — 11 tests |
| 3 | [Getting Started with Cloud Operations](aws-educate/cloud-operations/README.md) | غرفة عمليات محلية | 90 min | done — 15 tests |
| 4 | [Getting Started with Networking](aws-educate/networking/README.md) | مخطط VPC افتراضي | 90 min | done — 19 tests |
| 5 | [Getting Started with Databases](aws-educate/databases/README.md) | قاعدة محلية ببيانات مولّدة | 90 min | done — 9 tests |
| 6 | [Getting Started with Serverless](aws-educate/serverless/README.md) | محاكاة دالة وطابور محليًا | 90 min | done — 10 tests |
| 7 | [Introduction to Generative AI](aws-educate/generative-ai/README.md) | دفتر توجيهات ومعايير تقييم | 90 min | done — 13 tests |
| 8 | [Machine Learning Foundations](aws-educate/machine-learning-foundations/README.md) | خط تدريب وتقييم محلي | 90 min | done — 11 tests |

## Cisco Networking Academy — 5 projects

| # | course | project | time | status |
| --- | --- | --- | --- | --- |
| 9 | [Networking Basics](cisco/networking-basics/README.md) | تصميم شبكة منزل ومكتب وهمية | 6 h | done — 13 tests |
| 10 | [Endpoint Security](cisco/endpoint-security/README.md) | تحليل عينة اصطناعية وضوابط جهاز | 5 h | done — 19 tests |
| 11 | [Introduction to Modern AI](cisco/introduction-to-modern-ai/README.md) | تصنيف محلي لرسائل ملفقة | 3 h | done — 12 tests |
| 12 | [Network Defense](cisco/network-defense/README.md) | مخطط دفاع طبقي ومراجعة أحداث | 4 h | done — 13 tests |
| 13 | [Cyber Threat Management](cisco/cyber-threat-management/README.md) | صفحة سياسة وسجل مخاطر | 3 h | done — 17 tests |

The time column is the estimate for the project on its own. It is not the course length, and it is not a schedule.

---

# مشاريع كورسات علوم الحاسب

تلتاشر مشروع تدريب، واحد لكل كورس من الـ١٣ كورس في الخطة اللي مابتنتهيش بشهادة: ٨ من AWS Educate و٥ من Cisco Networking Academy. كل مشروع بيحوّل الكورس لحاجة تقدر تشاور عليها بعدين: مستند، جدول، مخطط، مجموعة بيانات صغيرة، أو سكربت بنتيجة تقدر تتحقق منها.

كل مشروع بيتم أوفلاين أو على الورق ببيانات اصطناعية: مفيش حساب سحابي، ولا شبكة حقيقية، ولا جهاز حقيقي، ولا عينة خبيثة، ولا ادعاء بنتيجة مشروع مانتجها. وكل مشروع اقتراح تدريب مكتوب للريبو ده، مش متطلب رسمي من بادج المنصة، ومش واحد من تقييمات المنصة نفسها.

**الحالة:** الفولدرات والموجزات موجودة، ومفيش مشروع اتبني لحد الآن، فكل الصفوف مكتوب فيها `planned`. المشروع بيتحول لـ`in progress` أول ما تبدأ ملفاته تتحط في فولدره، ولـ`done` لما معايير القبول بتاعته تبقى قابلة للفحص من الملفات اللي في الريبو.

**مدة المشروع** في الجدول تقدير للمشروع لوحده، مش مدة الكورس ومش جدول زمني.

## Layout

```
aws-educate/           8 AWS Educate projects, one folder each
cisco/                 5 Cisco projects, one folder each
```

Each folder has a `README.md` with what the project asks for, its acceptance criteria, and its scope rules. Artifacts go in the same folder as they are built.
