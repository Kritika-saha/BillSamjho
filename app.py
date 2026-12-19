import base64
import io
import os
import re
import tempfile

import pymupdf  # PyMuPDF, used to turn PDF pages into images
import gradio as gr
from groq import Groq
from gtts import gTTS
from PIL import Image

# Reads GROQ_API_KEY from your environment
client = Groq()
MODEL = "qwen/qwen3.8-27b" # if Groq retires it, pick a vision model at console.groq.com/docs/models
MAX_PAGES = 3  # the model accepts up to 3 images per request

LANGS = {
    "Hindi": "hi", "Bengali": "bn", "Tamil": "ta", "Telugu": "te",
    "Marathi": "mr", "Gujarati": "gu", "English": "en",
}

PROMPT = """You are BillSamjho, a helper that explains financial documents (loan
agreements, bank statements, insurance policies, credit card bills, EMI letters)
to people in India who find them hard to understand.

Read the attached document and reply ONLY in {lang}, in very simple words
(5th-grade level). Use exactly this format:

## Document type
(one line)

## Key numbers
(loan amount, interest rate, tenure, EMI, total amount to be repaid, due date,
whichever are visible. Write "not found" if missing. Never guess numbers.)

## Charges and penalties
(processing fee, late payment fee, prepayment/foreclosure charges, insurance add-ons,
GST, any other deduction)

## Red flags
(anything unusual or costly: very high interest, hidden fees, auto-renewal, floating
rate changes, large penalties. If none are visible, say so.)

## Simple summary
(3 to 4 short sentences explaining what this document means for the person)

## Questions to ask before signing
(3 short questions to ask the bank or lender)

---SPOKEN---
(A 4-5 sentence spoken version of the summary and the biggest red flag, in {lang},
for reading aloud.)

Rules: Do NOT give legal or investment advice. Do NOT invent numbers. If the image is
blurry or pages are missing, say so and ask for a clearer copy. End the written part
with one line telling the person to confirm with the bank or a trusted advisor."""


def to_data_url(img: Image.Image) -> str:
    img = img.convert("RGB")
    img.thumbnail((1600, 1600))  # keep the upload small
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"


def file_to_images(path):
    """Return a list of data-URLs (max MAX_PAGES) from a PDF or an image file."""
    if path.lower().endswith(".pdf"):
        doc = pymupdf.open(path)
        urls = []
        for page in list(doc)[:MAX_PAGES]:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6))
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            urls.append(to_data_url(img))
        return urls
    return [to_data_url(Image.open(path))]


def explain(file_path, language):
    if file_path is None:
        return "Please upload a photo or PDF first.", None
    try:
        content = [{"type": "text", "text": PROMPT.format(lang=language)}]
        for url in file_to_images(file_path):
            content.append({"type": "image_url", "image_url": {"url": url}})

        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": content}],
            max_tokens=2500,
            temperature=0.2,
        )
        full = resp.choices[0].message.content or ""
        # remove any hidden "thinking" text some models add
        full = re.sub(r"<think>.*?</think>", "", full, flags=re.DOTALL).strip()

        written, _, spoken = full.partition("---SPOKEN---")
        spoken = (spoken.strip() or written).replace("*", "").replace("#", "")

        audio_path = os.path.join(tempfile.gettempdir(), "billsamjho_reply.mp3")
        gTTS(spoken, lang=LANGS[language]).save(audio_path)
        return written.strip(), audio_path
    except Exception as e:
        return f"Something went wrong: {e}", None


demo = gr.Interface(
    fn=explain,
    inputs=[
        gr.File(label="📄 Upload loan / bank document (photo or PDF)",
                file_types=[".pdf", ".png", ".jpg", ".jpeg", ".webp"],
                type="filepath"),
        gr.Dropdown(list(LANGS), value="Hindi", label="Language"),
    ],
    outputs=[
        gr.Markdown(label="Explanation"),
        gr.Audio(label="🔊 Listen"),
    ],
    title="BillSamjho – बिल समझो",
    description=(
        "Upload a loan, bank or insurance document and understand it in your own language. "
        "⚠️ Educational help only, not legal or financial advice. "
        "While testing, cover Aadhaar, PAN and account numbers."
    ),
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()
