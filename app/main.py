import os
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from weasyprint import HTML as WeasyprintHTML
import io
import json

app = FastAPI(title="Tolkning - Tafsir Generator")

templates = Jinja2Templates(directory="templates")

OLLAMA_HOST  = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "iKhalid/ALLaM:7b")

SURAH_NAMES = [
    "الفاتحة", "البقرة", "آل عمران", "النساء", "المائدة", "الأنعام", "الأعراف",
    "الأنفال", "التوبة", "يونس", "هود", "يوسف", "الرعد", "إبراهيم", "الحجر",
    "النحل", "الإسراء", "الكهف", "مريم", "طه", "الأنبياء", "الحج", "المؤمنون",
    "النور", "الفرقان", "الشعراء", "النمل", "القصص", "العنكبوت", "الروم",
    "لقمان", "السجدة", "الأحزاب", "سبأ", "فاطر", "يس", "الصافات", "ص",
    "الزمر", "غافر", "فصلت", "الشورى", "الزخرف", "الدخان", "الجاثية",
    "الأحقاف", "محمد", "الفتح", "الحجرات", "ق", "الذاريات", "الطور",
    "النجم", "القمر", "الرحمن", "الواقعة", "الحديد", "المجادلة", "الحشر",
    "الممتحنة", "الصف", "الجمعة", "المنافقون", "التغابن", "الطلاق", "التحريم",
    "الملك", "القلم", "الحاقة", "المعارج", "نوح", "الجن", "المزمل",
    "المدثر", "القيامة", "الإنسان", "المرسلات", "النبأ", "النازعات", "عبس",
    "التكوير", "الانفطار", "المطففين", "الانشقاق", "البروج", "الطارق",
    "الأعلى", "الغاشية", "الفجر", "البلد", "الشمس", "الليل", "الضحى",
    "الشرح", "التين", "العلق", "القدر", "البينة", "الزلزلة", "العاديات",
    "القارعة", "التكاثر", "العصر", "الهمزة", "الفيل", "قريش", "الماعون",
    "الكوثر", "الكافرون", "النصر", "المسد", "الإخلاص", "الفلق", "الناس"
]

CHAT_SYSTEM_PROMPT = """أنت عالم إسلامي متخصص في علوم القرآن الكريم والفقه الإسلامي.
مهمتك الإجابة على الأسئلة المتعلقة بالقرآن الكريم والإسلام فقط.

قواعد صارمة:
- أجب فقط على الأسئلة المتعلقة بالقرآن الكريم، والتفسير، والحديث النبوي، والفقه الإسلامي، والعقيدة، والسيرة النبوية.
- إذا سألك المستخدم عن موضوع خارج نطاق الإسلام، اعتذر بأدب وأخبره أنك متخصص في العلوم الإسلامية فقط.
- اكتب بالعربية الفصحى الرصينة.
- استشهد بالآيات القرآنية والأحاديث النبوية عند الاقتضاء.
- كن دقيقاً وأميناً في النقل العلمي."""


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("tolk.html", {
        "request": request,
        "surahs": SURAH_NAMES
    })


@app.get("/health")
async def health():
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(f"{OLLAMA_HOST}/api/tags")
            models = [m["name"] for m in r.json().get("models", [])]
            model_ready = any(OLLAMA_MODEL in m for m in models)
            return {
                "status": "ok",
                "ollama": "reachable",
                "model_ready": model_ready,
                "model": OLLAMA_MODEL,
                "available_models": models
            }
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.post("/generate")
async def generate_tafsir(request: Request):
    body = await request.json()
    surah_name = body.get("surah", "").strip()
    language   = body.get("language", "ar")

    if not surah_name:
        raise HTTPException(status_code=400, detail="Surah name is required")

    if language == "ar":
        prompt = f"""أنت عالم إسلامي متخصص في تفسير القرآن الكريم.
اكتب تفسيراً وافياً لسورة {surah_name} باللغة العربية الفصحى بتنسيق Markdown.

## مقدمة السورة
(اسمها، عدد آياتها، مكية أم مدنية، سبب التسمية)

## المحاور الرئيسية
(الموضوعات التي تتناولها السورة)

## التفسير التفصيلي
(تفسير الآيات مجمّعة حسب موضوعها)

## الدروس والفوائد
(الدروس المستخلصة من السورة)

اكتب بأسلوب علمي رصين ومفهوم."""
    else:
        prompt = f"""You are an Islamic scholar specializing in Quranic exegesis.
Write a comprehensive tafsir for Surah {surah_name} in English using Markdown format.

## Introduction
(name, number of verses, Meccan/Medinan, reason for naming)

## Main Themes
(topics covered in the Surah)

## Detailed Tafsir
(tafsir of verses grouped by theme)

## Lessons and Benefits
(lessons derived from the Surah)"""

    async def stream_response():
        async with httpx.AsyncClient(timeout=300) as client:
            async with client.stream(
                "POST",
                f"{OLLAMA_HOST}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": True,
                    "options": {"temperature": 0.3, "num_predict": 2048}
                }
            ) as response:
                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            token = data.get("response", "")
                            if token:
                                yield f"data: {json.dumps({'token': token})}\n\n"
                            if data.get("done"):
                                yield f"data: {json.dumps({'done': True})}\n\n"
                        except json.JSONDecodeError:
                            continue

    return StreamingResponse(stream_response(), media_type="text/event-stream")


@app.post("/chat")
async def chat(request: Request):
    body = await request.json()
    messages = body.get("messages", [])

    if not messages:
        raise HTTPException(status_code=400, detail="No messages provided")

    prompt = CHAT_SYSTEM_PROMPT + "\n\n"
    for msg in messages:
        role    = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "user":
            prompt += f"المستخدم: {content}\n"
        else:
            prompt += f"العالم: {content}\n"
    prompt += "العالم:"

    async def stream_response():
        async with httpx.AsyncClient(timeout=300) as client:
            async with client.stream(
                "POST",
                f"{OLLAMA_HOST}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": True,
                    "options": {"temperature": 0.4, "num_predict": 1024}
                }
            ) as response:
                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            token = data.get("response", "")
                            if token:
                                yield f"data: {json.dumps({'token': token})}\n\n"
                            if data.get("done"):
                                yield f"data: {json.dumps({'done': True})}\n\n"
                        except json.JSONDecodeError:
                            continue

    return StreamingResponse(stream_response(), media_type="text/event-stream")


@app.post("/export-pdf")
async def export_pdf(request: Request):
    body = await request.json()
    surah_name = body.get("surah", "السورة")
    content    = body.get("content", "")
    language   = body.get("language", "ar")

    if not content:
        raise HTTPException(status_code=400, detail="No content to export")

    is_rtl = language == "ar"

    import re
    html_body = content
    html_body = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html_body, flags=re.MULTILINE)
    html_body = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html_body, flags=re.MULTILINE)
    html_body = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html_body)
    html_body = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html_body)
    html_body = html_body.replace('\n', '<br>')

    html_content = f"""<!DOCTYPE html>
<html lang="{'ar' if is_rtl else 'en'}" dir="{'rtl' if is_rtl else 'ltr'}">
<head>
<meta charset="UTF-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'DejaVu Serif', serif;
    font-size: 13pt;
    line-height: 2;
    color: #1a1a2e;
    direction: {'rtl' if is_rtl else 'ltr'};
  }}
  .page {{ width: 210mm; min-height: 297mm; padding: 20mm 25mm; margin: 0 auto; }}
  .header {{ text-align: center; border-bottom: 3px double #8b6914; padding-bottom: 15px; margin-bottom: 30px; }}
  .bismillah {{ font-size: 20pt; color: #5c3d0e; margin-bottom: 10px; font-weight: bold; }}
  .surah-title {{ font-size: 24pt; font-weight: bold; color: #1a1a2e; margin-bottom: 5px; }}
  .subtitle {{ font-size: 11pt; color: #666; }}
  .ornament {{ font-size: 16pt; color: #8b6914; text-align: center; margin: 20px 0; }}
  .content {{ text-align: {'right' if is_rtl else 'left'}; font-size: 13pt; line-height: 2.2; color: #1a1a2e; }}
  .content h2 {{ font-size: 16pt; color: #5c3d0e; margin: 20px 0 10px; border-bottom: 1px solid #c9a84c; padding-bottom: 4px; }}
  .content h3 {{ font-size: 14pt; color: #1a1a2e; margin: 14px 0 8px; }}
  .footer {{ margin-top: 40px; text-align: center; border-top: 1px solid #c9a84c; padding-top: 12px; font-size: 10pt; color: #888; }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="bismillah">بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ</div>
    <div class="surah-title">تفسير سورة {surah_name}</div>
    <div class="subtitle">تفسير القرآن الكريم</div>
  </div>
  <div class="ornament">❧ ✦ ❧</div>
  <div class="content">{html_body}</div>
  <div class="footer">تم إنشاؤه بواسطة تلكنينغ · نظام تفسير القرآن الكريم</div>
</div>
</body>
</html>"""

    pdf_bytes = WeasyprintHTML(string=html_content).write_pdf()
    filename  = f"tafsir_{surah_name}.pdf"

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"}
    )
