# خط حياكم

خطين مطورين من خطوط مفتوحة الرخصة (SIL OFL 1.1)، والرخص في `fonts/OFL-*.txt` ولازم تبقى معاهم:

- **Hayyakum Names** (الأسماء والعناوين): من Gulzar الفارسي. آخر حرف في الاسم ياخذ ذيل أو سحبة خاصة بحياكم تلقائياً (`calt`).
- **Hayyakum** 400 و700 (النصوص): من Markazi Text.

البناء: `pip install fonttools brotli shapely numpy uharfbuzz` ثم `python3 tools/font/build.py fonts`
التركيب على دعوة: `python3 tools/font/apply.py <مجلد الدعوة>` (ينعاد بأمان). الأسماء تنكتب بدون كشيدة «ـ».
`lettering.py`: `kashida()` يمد وصلة في اسم مرسوم SVG للمخصصة والملكية.
