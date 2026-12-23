# MuniPermit - User guide / دليل المستخدم

**Academic demonstration using fictional data only. / نسخة جامعية تجريبية ببيانات وهمية فقط.**

## Launch / التشغيل

- Install Docker Desktop / ثبت Docker Desktop.
- Run `docker compose up --build -d` / شغّل الأمر من مجلد المشروع.
- Create fictional local demo accounts: `docker compose exec backend python manage.py seed_demo`.
- Open `http://localhost:3000` / افتح الرابط محليًا.
- Optional: seed pilot-scale records with `docker compose exec backend python manage.py seed_pilot --count 500`; **this creates fake file paths, not real uploaded drawings**. / هذا ينشئ سجلات وهمية للمقاييس فقط.

## Applicant / مقدم الطلب

1. Register and verify email (development link prints to backend logs). / أنشئ حسابًا وفعّل البريد، والرابط التجريبي يظهر في سجل الخادم.
2. Choose New application. / اختر طلب جديد.
3. Enter address, zone (A=4, B=3, C=2 maximum floors), floors and total area. / أدخل عنوان العقار والمنطقة وعدد الطوابق والمساحة.
4. Attach the site plan, structural drawings and ownership deed. / ارفع مخطط الموقع والمخططات الإنشائية وسند الملكية.
5. Submit, check calculated fee, and record external receipt reference. / قدّم الطلب وتأكد من الرسوم وسجّل مرجع الإيصال.
6. Follow review days and answer information requests; permit expiry and extension show in case details. / تابع المعاملة ورد على طلبات المعلومات وراقب صلاحية التصريح.

## Clerk / موظف البلدية

1. Sign in with the assigned Clerk account. / سجّل دخول حساب الموظف.
2. Read application documents via protected download controls. / تحقق من المستندات عبر زر التحميل المحمي.
3. Verify receipt reference, then check completeness. / تحقق من الإيصال ثم اكتمال الطلب.
4. Return incomplete requests with a reason, or open three reviews. / أرجع الطلب الناقص مع السبب أو ابدأ مراجعات الأقسام الثلاثة.

## Reviewer / مراجع القسم

- Each reviewer is bound to a Zoning, Structural or Fire department. / كل مراجع مرتبط بقسم تنظيمي أو إنشائي أو دفاع مدني.
- Inspect only the assigned queue and decide Approve, Approve with conditions, Reject or Request information. / افحص طلبات قسمك واختر القرار.
- A rejection terminates the case; information requests pause the clock. / الرفض ينهي المعاملة وطلب المعلومات يوقف عداد المراجعة.

## Director / المدير

- Review case statistics and average active days. / شاهد الإحصائيات وأيام المراجعة الفعلية.
- A numbered permit can be issued only after all three departments approve. / لا يتم إصدار التصريح إلا بعد الموافقات الثلاث.
- Review day-30 escalations and the yearly permit sequence. / راجع تنبيهات اليوم 30 وأرقام التصاريح.

## Public / الجمهور

- Open the public register without signing in. / افتح السجل العام بدون تسجيل دخول.
- Verify permit number, limited address and validity; no applicant personal data is shown. / تحقق من رقم التصريح وصلاحيته دون بيانات شخصية.

## Important limitations / ملاحظات

- The development demo does not use live bank payments or real municipal identities. / لا توجد مدفوعات بنكية حقيقية أو ربط هوية حكومي.
- The public-hosted pilot requires municipal approval, external OIDC and completed security/backup/load checks. / التشغيل الحقيقي يحتاج موافقات وربط أمني وفحوصات مكتملة.
- Use the Arabic/English toggle in the portal; accessibility and translation review are still required. / استخدم زر تغيير اللغة، مع ضرورة إكمال فحص الترجمة وإمكانية الوصول.
