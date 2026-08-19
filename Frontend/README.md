# NG59 Grounded Assistant — الفرونت إند

فرونت إند كامل لمشروع NG59 RAG (ألم أسفل الظهر وعرق النسا — NICE Guideline NG59)، مبني بـ HTML/CSS/JS خالص من غير أي build step، عشان تفتحه على طول.

## التشغيل

افتح `index.html` في أي متصفح — مفيش حاجة تتثبت. كل الداتا (chunks الدليل + أسئلة الـ benchmark) متضمنة جوه `app.js` عشان التطبيق يشتغل حتى وهو مفتوح من الجهاز مباشرة (`file://`) من غير سيرفر.

لو عايز تشغّله عن طريق سيرفر بسيط (اختياري):
```bash
cd ng59-frontend
python3 -m http.server 5500
# افتح http://localhost:5500
```

## وضعين للتشغيل

### 1. وضع العرض التجريبي (الافتراضي)
مسترجع حقيقي (lexical retrieval — تراكب كلمات) بيشتغل جوه المتصفح على نص NG59 الفعلي (45 chunk مستخرجين من الـ PDF بترقيم الأقسام والصفحات الحقيقية). مفيش أي نموذج لغوي هنا — الإجابة بتتبني من نص الـ chunks المسترجعة نفسها، ومنطق الرفض (threshold = 0.70) والـ confidence levels بيحاكي بالظبط اللي اتعمل في الـ notebook (Day 3/4):
- `retrieve()` ≈ `retrieve(vectordb, question, k)`
- عتبة الرفض ≈ `CONFIDENCE_THRESHOLD` المعايرة بنفس الصيغة: `(max(answerable) + min(unanswerable)) / 2`
- `isClaimSupported()` ≈ `is_claim_supported()` (هيوريستيك تراكب الكلمات، شبكة أمان ثانية مش حكم نهائي)

### 2. وضع الاتصال بالـ Backend الحقيقي
من زرار ⚙ في الأعلى، حط رابط الـ FastAPI backend (اللي بنيناه في المحادثة السابقة)، وهيتوجه الطلب فعليًا بدل المحاكاة المحلية.

**العقد المتوقع من الـ backend:**

`POST {API_BASE}/ask`
```json
// Request
{ "question": "string", "k": 3 }

// Response — لازم يطابق (أو يلف) بنية 5Pillars.json:
{
  "answer": "string",
  "claims": [{ "text": "string", "supported_by": ["doc-ng59-ch-0020"] }],
  "citations": [{ "chunk_id": "doc-ng59-ch-0020", "document": "NICE Guideline NG59", "section": "1.2.6", "page": 7 }],
  "grounded": true,
  "confidence": "high"
}
```
الفرونت إند بيقبل الرد سواء كان الكائن ده مباشرة، أو ملفوف جوه `{ "result": {...} }` أو `{ "answer_json": {...} }`.

`POST {API_BASE}/eval` — بيرجع نتائج تشغيل `Day4_Starter_Benchmark.csv`:
```json
{ "results": [ { "question": "...", "category": "...", "expected_source": "...", "correct_behavior": true, "precision_at_k": 1.0 }, ... ] }
```

`GET {API_BASE}/health` — اختياري، بيستخدم بس للتأكد من الاتصال وقت الحفظ في الإعدادات.

> ملحوظة CORS: لازم الـ backend يسمح بالـ origin بتاع الصفحة اللي فاتح منها الفرونت إند (أو `*` وقت التطوير) عشان الـ `fetch` يشتغل.

## هيكل الملفات
```
ng59-frontend/
├── index.html      — الصفحة الرئيسية (RTL عربي)
├── styles.css       — نظام التصميم (IBM Plex Sans Arabic / Serif / Mono)
├── app.js           — كل المنطق + بيانات NG59 و benchmark مضمّنة
├── data/
│   ├── chunks.json      — نفس بيانات الـ chunks (لو حبيت تستخدمها في مكان تاني، مثلًا seed للـ backend الحقيقي)
│   └── benchmark.json    — نفس أسئلة Day4_Starter_Benchmark.csv بصيغة JSON
└── README.md
```

## دقة بيانات الـ demo mode
الـ 45 chunk في `data/chunks.json` مستخرجين يدويًا من النص الحقيقي لملف `low-back-pain-and-sciatica-in-over-16s.pdf` (صفحات 5–12، التوصيات 1.1.1 حتى 1.3.9)، مع رقم الصفحة الصحيح لكل توصية (اتحقق منه بمقارنة نص كل صفحة PDF على حدة). تجربة أسئلة الـ benchmark الثلاثة الخاصة بالاسترجاع بتطابق الصفحة المتوقعة في `Day4_Starter_Benchmark.csv` بالظبط (صفحة 6 للأشعة، 7 للأحزمة/الكورسيهات، 8 للإبر الصينية).

## اللي ممكن تزوده بعدين
- ربط `data/chunks.json` فعليًا كـ seed data لبناء Chroma index في الـ backend، بدل الاعتماد على استخراج الـ PDF وقت التشغيل.
- دعم streaming للإجابة (SSE) لو الـ backend يدعمها.
- زرار تصدير نتيجة السؤال الحالي كـ JSON مطابق لـ 5Pillars.json.
