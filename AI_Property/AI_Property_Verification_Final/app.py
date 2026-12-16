import json
import re
from pathlib import Path

import streamlit as st
import pymupdf
from google import genai
from google.genai import types

# -------------------- Page setup --------------------
st.set_page_config(
    page_title="نظام التحقق العقاري الذكي",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_NAME = "gemini-3.5-flash-lite"

# -------------------- Styling --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
:root{--green:#075B49;--green2:#0B8064;--pale:#E8F4ED;--ink:#17352C;--muted:#71837A;--line:#E2EAE5}
html,body,[class*="css"]{font-family:'IBM Plex Sans Arabic',sans-serif}
.stApp{background:#F4F7F5;color:var(--ink)}
.block-container{max-width:1440px;padding-top:1.1rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:#083F35}
[data-testid="stSidebar"] *{color:#F3FAF6!important}
[data-testid="stSidebar"] input{color:#17352C!important;background:#fff!important}
[data-testid="stSidebar"] [data-testid="stTextInput"] label{color:#E8F4ED!important}
[data-testid="stHeader"]{background:transparent}
.gov-nav{direction:rtl;display:flex;align-items:center;justify-content:space-between;gap:20px;
background:#fff;border:1px solid var(--line);border-radius:14px;padding:13px 22px;margin-bottom:16px;
box-shadow:0 3px 12px rgba(20,55,42,.035)}
.gov-brand{color:var(--green);font-weight:700;font-size:1.05rem;white-space:nowrap}
.gov-brand small{display:block;color:#83928A;font-size:.7rem;font-weight:500}
.gov-links{display:flex;gap:23px;align-items:center;color:#33483F;font-size:.86rem;font-weight:600;flex-wrap:wrap}
.gov-links span:first-child{color:var(--green2)}
.gov-pill{background:#EFF7F1;color:var(--green);border:1px solid #D7E8DC;border-radius:30px;padding:6px 12px;font-size:.75rem;white-space:nowrap}
.hero{direction:rtl;text-align:right;position:relative;overflow:hidden;color:#fff;
background:linear-gradient(105deg,rgba(4,62,51,.94),rgba(7,91,73,.94)),linear-gradient(120deg,#064C40,#0B8064);
padding:30px 36px;border-radius:18px;margin-bottom:22px;min-height:164px;
box-shadow:0 10px 25px rgba(7,91,73,.12)}
.hero:before{content:"";position:absolute;left:-10px;bottom:0;width:42%;height:100%;opacity:.28;
background:repeating-linear-gradient(90deg,transparent 0 25px,#021E1A 26px 45px,transparent 46px 62px);
clip-path:polygon(0 40%,8% 40%,8% 58%,16% 58%,16% 24%,24% 24%,24% 51%,34% 51%,34% 10%,42% 10%,42% 53%,52% 53%,52% 31%,62% 31%,62% 60%,72% 60%,72% 18%,81% 18%,81% 48%,91% 48%,91% 32%,100% 32%,100% 100%,0 100%)}
.hero-kicker{font-size:.82rem;color:#D8F1E3;margin-bottom:8px;position:relative;z-index:1}
.hero h1{font-size:1.75rem;line-height:1.5;margin:0 0 7px;font-weight:700;position:relative;z-index:1}
.hero p{font-size:.95rem;line-height:1.85;color:#E4F1EA;margin:0;max-width:820px;position:relative;z-index:1}
.section-head{display:flex;align-items:center;gap:10px;color:#173A2F;font-size:1.15rem;font-weight:700;margin:18px 0 5px}
.step{display:inline-flex;align-items:center;justify-content:center;background:#E4F2E9;color:#08765C;
width:29px;height:29px;border-radius:8px;font-size:.78rem}
.helper{color:#73847B;font-size:.86rem;margin:0 0 12px}
div[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:0 4px 16px rgba(19,55,38,.035)}
div[data-testid="stFileUploader"]{background:#FAFCFA;border:1.5px dashed #B8CDBF;border-radius:12px;padding:9px}
div[data-testid="stFileUploader"] section{border:0}
.stTextInput input{border-radius:9px;border-color:#D8E4DC;min-height:2.65rem}
.stTextInput input:focus{border-color:var(--green2);box-shadow:0 0 0 1px var(--green2)}
div.stButton>button,div.stDownloadButton>button{border-radius:10px;min-height:2.7rem;font-weight:700;transition:all .18s ease}
div.stButton>button[kind="primary"]{background:var(--green2);border:1px solid var(--green2);color:white;box-shadow:0 4px 12px rgba(11,128,100,.15)}
div.stButton>button[kind="primary"]:hover{background:#076B54;border-color:#076B54;transform:translateY(-1px)}
div.stDownloadButton>button{background:#EFF7F1;color:var(--green);border:1px solid #D0E3D7}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;box-shadow:0 3px 12px rgba(19,55,38,.025);text-align:right}
[data-testid="stMetricLabel"]{color:#6E8177}
[data-testid="stMetricValue"]{color:var(--green);font-weight:700}
.stTabs [data-baseweb="tab-list"]{background:#EAF1EC;border-radius:11px;padding:5px;gap:7px}
.stTabs [data-baseweb="tab"]{border-radius:8px;padding:8px 16px}
.stTabs [aria-selected="true"]{background:#fff;color:var(--green2)}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
.stAlert{border-radius:11px}
footer{visibility:hidden}
@media(max-width:800px){.block-container{padding-left:1rem;padding-right:1rem}.gov-nav{align-items:flex-start;flex-direction:column}.gov-links{gap:12px}.hero{padding:24px 21px}.hero h1{font-size:1.35rem}}
</style>
""", unsafe_allow_html=True)

# -------------------- Helpers --------------------
FIELD_LABELS = [
    ("plot_number", "رقم القطعة"),
    ("area_sqm", "المساحة (م²)"),
    ("dimensions", "الأبعاد"),
    ("north_boundary", "الحد الشمالي"),
    ("south_boundary", "الحد الجنوبي"),
    ("east_boundary", "الحد الشرقي"),
    ("west_boundary", "الحد الغربي"),
]
FIELD_SUFFIXES = {
    "plot_number": "p", "area_sqm": "a", "dimensions": "d",
    "north_boundary": "n", "south_boundary": "s",
    "east_boundary": "e", "west_boundary": "w", "notes": "x",
}

def read_pdf_text(uploaded_file):
    doc = pymupdf.open(stream=uploaded_file.getvalue(), filetype="pdf")
    return "\n".join(page.get_text() for page in doc)[:18000]

def extract_with_gemini(uploaded_file, document_type, api_key):
    client = genai.Client(api_key=api_key)
    prompt = f"""
أنت مساعد لاستخراج بيانات عقارية من مستند. استخرج من {document_type}
المعلومات الظاهرة فقط، ولا تخمّن أي قيمة. أعد JSON صالحاً فقط بالمفاتيح:
plot_number, area_sqm, dimensions, north_boundary, south_boundary,
east_boundary, west_boundary, notes.
اجعل القيم نصوصاً أو null. إذا لم تظهر المعلومة بوضوح فاكتب null.
"""
    if Path(uploaded_file.name).suffix.lower() == ".pdf":
        text = read_pdf_text(uploaded_file)
        if not text.strip():
            raise ValueError("ملف PDF لا يحتوي على نص قابل للاستخراج. إذا كان ممسوحاً ضوئياً، جرّب رفعه كصور واضحة أو أدخل البيانات يدوياً.")
        contents = [prompt + "\nمحتوى المستند:\n" + text]
    else:
        mime = uploaded_file.type or "image/png"
        contents = [
            prompt,
            types.Part.from_bytes(data=uploaded_file.getvalue(), mime_type=mime),
        ]

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0,
        ),
    )
    raw = (response.text or "").strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I)
    result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("لم يرجع النموذج بيانات بصيغة JSON متوقعة.")
    return result

def set_extracted_values(prefix, values):
    for field, suffix in FIELD_SUFFIXES.items():
        value = values.get(field)
        if value not in (None, ""):
            st.session_state[prefix + suffix] = str(value)

def render_fields(prefix):
    left, right = st.columns(2)
    with left:
        plot = st.text_input("رقم القطعة", key=prefix + "p", placeholder="مثال: 125")
        area = st.text_input("المساحة (م²)", key=prefix + "a", placeholder="مثال: 600")
        dimensions = st.text_input("الأبعاد", key=prefix + "d", placeholder="مثال: 20 × 30")
        north = st.text_input("الحد الشمالي", key=prefix + "n", placeholder="وصف الحد الشمالي")
    with right:
        south = st.text_input("الحد الجنوبي", key=prefix + "s", placeholder="وصف الحد الجنوبي")
        east = st.text_input("الحد الشرقي", key=prefix + "e", placeholder="وصف الحد الشرقي")
        west = st.text_input("الحد الغربي", key=prefix + "w", placeholder="وصف الحد الغربي")
        notes = st.text_input("ملاحظات إضافية", key=prefix + "x", placeholder="اختياري")
    return {
        "plot_number": plot, "area_sqm": area, "dimensions": dimensions,
        "north_boundary": north, "south_boundary": south,
        "east_boundary": east, "west_boundary": west, "notes": notes,
    }

def normalize(value):
    value = str(value or "").strip().lower()
    value = re.sub(r"\s+", " ", value)
    return value

# -------------------- UI / Dashboard --------------------
if "verification_history" not in st.session_state:
    st.session_state["verification_history"] = []
if "deed_analysis_status" not in st.session_state:
    st.session_state["deed_analysis_status"] = "لم يبدأ"
if "drawing_analysis_status" not in st.session_state:
    st.session_state["drawing_analysis_status"] = "لم يبدأ"

st.markdown("""
<div class="gov-nav" dir="rtl">
  <div class="gov-brand">منصة التحقق الذكي<small>مراجعة المستندات العقارية والهندسية</small></div>
  <div class="gov-links"><span>الرئيسية</span><span>التحقق الجديد</span><span>سجل العمليات</span><span>التقارير</span></div>
  <div class="gov-pill">نظام مساعد تجريبي</div>
</div>
<div class="hero" dir="rtl">
  <div class="hero-kicker">منصة رقمية لمراجعة المستندات العقارية</div>
  <h1>نظام التحقق العقاري الذكي</h1>
  <p>استخراج بيانات الصكوك والمخططات الهندسية ومقارنتها باستخدام الذكاء الاصطناعي، مع توضيح البنود المتطابقة والاختلافات التي تحتاج إلى مراجعة.</p>
</div>
""", unsafe_allow_html=True)

# Sidebar: keep the original Gemini API key and model configuration.
with st.sidebar:
    st.markdown("## ⚙️ لوحة التحكم")
    st.caption("إعدادات المنصة وأدوات التحقق")
    api_key = st.text_input("مفتاح Gemini API", type="password",
        help="يُستخدم عند طلب استخراج البيانات بالذكاء الاصطناعي.")
    st.caption(f"النموذج المستخدم: `{MODEL_NAME}`")
    st.divider()
    st.markdown("**خطوات الاستخدام**")
    st.markdown("1. ارفع الصك والمخطط.\\n2. استخرج البيانات بالذكاء الاصطناعي.\\n3. راجع الحقول وعدّلها عند الحاجة.\\n4. ابدأ المقارنة وحمّل التقرير.")
    st.warning("النتائج استرشادية وتتطلب مراجعة المختص، ولا تمثل اعتماداً عقارياً أو هندسياً رسمياً.")

# Real session counters, derived from completed comparisons only.
history = st.session_state["verification_history"]
total_ops = len(history)
matched_ops = sum(item["result"] == "متطابق" for item in history)
review_ops = sum(item["result"] == "يحتاج مراجعة" for item in history)

st.markdown('<div class="section-head">لوحة المؤشرات</div>', unsafe_allow_html=True)
stat1, stat2, stat3 = st.columns(3)
stat1.metric("إجمالي عمليات التحقق", total_ops)
stat2.metric("عمليات متطابقة", matched_ops)
stat3.metric("تحتاج إلى مراجعة", review_ops)

# Document upload and feature cards.
upload_col, feature_col = st.columns([1.8, 1], gap="large")
with upload_col:
    st.markdown('<div class="section-head"><span class="step">01</span> رفع المستندات</div>', unsafe_allow_html=True)
    st.markdown('<div class="helper">ارفع نسخة PDF أو صورة واضحة لكل مستند للبدء في عملية التحقق.</div>', unsafe_allow_html=True)
    file_col1, file_col2 = st.columns(2)
    with file_col1:
        with st.container(border=True):
            st.markdown("#### 📄 الصك العقاري")
            st.caption("المستند المرجعي لبيانات العقار")
            deed = st.file_uploader("اسحب الملف هنا أو اختره", type=["pdf", "png", "jpg", "jpeg"], key="deed_upload")
            if deed:
                st.success(f"تم إرفاق الملف: {deed.name}")
            else:
                st.caption("PDF أو PNG أو JPG")
    with file_col2:
        with st.container(border=True):
            st.markdown("#### 📐 المخطط الهندسي")
            st.caption("المخطط المطلوب مطابقة بياناته")
            drawing = st.file_uploader("اسحب الملف هنا أو اختره", type=["pdf", "png", "jpg", "jpeg"], key="drawing_upload")
            if drawing:
                st.success(f"تم إرفاق الملف: {drawing.name}")
            else:
                st.caption("PDF أو PNG أو JPG")

    extract_clicked = st.button("✨ استخراج البيانات بالذكاء الاصطناعي", type="primary", use_container_width=True)
    st.caption("يمكنك أيضاً إدخال البيانات يدوياً دون استخدام الاستخراج الآلي.")

with feature_col:
    st.markdown('<div class="section-head">مزايا النظام</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("**⚡ استخراج ذكي للبيانات**")
        st.caption("قراءة بيانات الصك والمخطط بمساعدة Gemini.")
        st.divider()
        st.markdown("**🛡️ مقارنة منظمة**")
        st.caption("مطابقة الحقول وإظهار البنود التي تتطلب مراجعة.")
        st.divider()
        st.markdown("**📑 تقرير قابل للتنزيل**")
        st.caption("تصدير نتيجة المقارنة للاحتفاظ بها ومراجعتها.")

# Separate document analysis status, with concise user-facing errors.
if extract_clicked:
    if not deed or not drawing:
        st.warning("يرجى إرفاق الصك العقاري والمخطط الهندسي أولاً.")
    elif not api_key:
        st.warning("أدخل مفتاح Gemini API من لوحة التحكم، أو تابع بإدخال البيانات يدوياً.")
    else:
        st.session_state["deed_analysis_status"] = "جارٍ التحليل"
        st.session_state["drawing_analysis_status"] = "بانتظار التحليل"
        try:
            with st.spinner("جارٍ تحليل الصك العقاري..."):
                deed_values = extract_with_gemini(deed, "الصك العقاري", api_key)
                st.session_state["deed_analysis_status"] = "اكتمل"
            with st.spinner("جارٍ تحليل المخطط الهندسي..."):
                st.session_state["drawing_analysis_status"] = "جارٍ التحليل"
                drawing_values = extract_with_gemini(drawing, "المخطط الهندسي", api_key)
                st.session_state["drawing_analysis_status"] = "اكتمل"
            set_extracted_values("deed", deed_values)
            set_extracted_values("draw", drawing_values)
            st.session_state["extraction_done"] = True
            st.success("اكتمل استخراج بيانات المستندين. راجع الحقول قبل المقارنة.")
        except Exception:
            st.session_state["deed_analysis_status"] = "تعذر التحليل" if st.session_state["deed_analysis_status"] != "اكتمل" else "اكتمل"
            st.session_state["drawing_analysis_status"] = "تعذر التحليل" if st.session_state["drawing_analysis_status"] != "اكتمل" else st.session_state["drawing_analysis_status"]
            st.error("تعذر تحليل أحد المستندات. تحقق من الملف ومفتاح API ثم حاول مرة أخرى.")

status1, status2 = st.columns(2)
with status1:
    st.caption(f"حالة تحليل الصك: **{st.session_state['deed_analysis_status']}**")
with status2:
    st.caption(f"حالة تحليل المخطط: **{st.session_state['drawing_analysis_status']}**")

# Manual review section: original render_fields implementation and session keys retained.
st.markdown('<div class="section-head"><span class="step">02</span> مراجعة البيانات</div>', unsafe_allow_html=True)
st.markdown('<div class="helper">راجع القيم المستخرجة وعدّل أي حقل بالرجوع إلى المستند الأصلي.</div>', unsafe_allow_html=True)
tab_deed, tab_drawing = st.tabs(["📄 بيانات الصك العقاري", "📐 بيانات المخطط الهندسي"])
with tab_deed:
    with st.container(border=True):
        deed_data = render_fields("deed")
with tab_drawing:
    with st.container(border=True):
        drawing_data = render_fields("draw")

# Original field-by-field comparison logic preserved.
st.markdown('<div class="section-head"><span class="step">03</span> مقارنة المستندين</div>', unsafe_allow_html=True)
compare_clicked = st.button("🔍 ابدأ المقارنة", type="primary", use_container_width=True)

if compare_clicked:
    comparison = []
    for key, label in FIELD_LABELS:
        deed_value = normalize(deed_data[key])
        drawing_value = normalize(drawing_data[key])
        if not deed_value or not drawing_value:
            status = "غير مكتمل"
            detail = "توجد قيمة مفقودة في أحد المستندين."
        elif deed_value == drawing_value:
            status = "متطابق"
            detail = "القيمتان متطابقتان نصياً."
        else:
            status = "يحتاج مراجعة"
            detail = f"الصك: {deed_data[key]} | المخطط: {drawing_data[key]}"
        comparison.append({
            "البند": label, "بيانات الصك": deed_data[key],
            "بيانات المخطط": drawing_data[key], "الحالة": status, "التفاصيل": detail
        })
    st.session_state["comparison_rows"] = comparison
    mismatch_count = sum(row["الحالة"] == "يحتاج مراجعة" for row in comparison)
    incomplete_count = sum(row["الحالة"] == "غير مكتمل" for row in comparison)
    if mismatch_count:
        overall_result = "يحتاج مراجعة"
    elif incomplete_count:
        overall_result = "غير مكتمل"
    else:
        overall_result = "متطابق"
    st.session_state["verification_history"].append({
        "رقم العملية": f"VER-{len(st.session_state['verification_history']) + 1:04d}",
        "التاريخ": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M"),
        "result": overall_result,
        "النتيجة": overall_result,
    })

if st.session_state.get("comparison_rows"):
    rows = st.session_state["comparison_rows"]
    matched_fields = sum(row["الحالة"] == "متطابق" for row in rows)
    review_fields = sum(row["الحالة"] == "يحتاج مراجعة" for row in rows)
    incomplete_fields = sum(row["الحالة"] == "غير مكتمل" for row in rows)
    st.markdown('<div class="section-head">ملخص نتيجة التحقق</div>', unsafe_allow_html=True)
    r1, r2, r3 = st.columns(3)
    r1.metric("بيانات متطابقة", matched_fields)
    r2.metric("تحتاج إلى مراجعة", review_fields)
    r3.metric("بيانات غير مكتملة", incomplete_fields)

    if review_fields:
        st.warning("توجد اختلافات بين بيانات الصك والمخطط. راجع البنود الموضحة في الجدول.")
    elif incomplete_fields:
        st.info("بعض البيانات غير مكتملة. استكمل الحقول قبل اعتماد نتيجة المراجعة.")
    else:
        st.success("جميع الحقول المدخلة متطابقة نصياً.")

    display_rows = [
        {k: row[k] for k in ["البند", "بيانات الصك", "بيانات المخطط", "الحالة"]}
        for row in rows
    ]
    st.dataframe(display_rows, use_container_width=True, hide_index=True)

    report = "# تقرير مقارنة الصك العقاري والمخطط الهندسي\\n\\n"
    report += "\\n".join(
        f"- **{row['البند']}** — {row['الحالة']}: {row['التفاصيل']}"
        for row in rows
    )
    report += "\\n\\n---\\nتنبيه: هذا تقرير استرشادي، ويجب التحقق من النتائج واعتمادها من الموظف المختص."
    st.download_button(
        "⬇️ تحميل تقرير المقارنة",
        data=report,
        file_name="property_verification_report.md",
        mime="text/markdown",
        use_container_width=True,
    )

# Actual in-session operation history, not fabricated demo data.
st.markdown('<div class="section-head">سجل عمليات التحقق</div>', unsafe_allow_html=True)
history = st.session_state["verification_history"]
if history:
    st.dataframe(
        [{"رقم العملية": h["رقم العملية"], "التاريخ": h["التاريخ"], "النتيجة": h["النتيجة"]} for h in reversed(history)],
        use_container_width=True, hide_index=True
    )
else:
    st.caption("لا توجد عمليات تحقق مسجلة في هذه الجلسة بعد.")

st.divider()
st.caption("🔒 تنبيه الخصوصية: لا ترفع مستندات حقيقية أو سرية إلى خدمة خارجية إلا بعد موافقة الجهة المختصة. سجل العمليات الحالي محفوظ خلال الجلسة فقط.")
