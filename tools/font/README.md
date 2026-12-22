# خط حياكم

خط عربي خاص بحياكم، مرسوم من الصفر (مب معدل من خط ثاني).

- `letters.py` هياكل الحروف، `pen.py` القلم، `build.py` يبني الملفات.
- البناء: `pip install fonttools brotli shapely numpy` ثم `python3 tools/font/build.py fonts`
- `Hayyakum` (400 و700) للنصوص، و`Hayyakum Names` للأسماء والعناوين: ذيل آخر حرف يطول بروحه.

```css
@font-face{font-family:"Hayyakum Names";font-weight:400 700;src:url(/fonts/Hayyakum-Names.woff2) format("woff2")}
@font-face{font-family:Hayyakum;font-weight:400;src:url(/fonts/Hayyakum-Regular.woff2) format("woff2")}
@font-face{font-family:Hayyakum;font-weight:700;src:url(/fonts/Hayyakum-Bold.woff2) format("woff2")}
```

ما فيه حروف إنجليزية: خل Cormorant Garamond بعده في `font-family`.
