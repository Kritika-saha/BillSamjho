# BillSamjho
# BillSamjho – बिल समझो
AI helper that explains loan, bank and insurance documents in simple Indian languages, with audio.

## Problem
Many people sign loan and bank documents they can't fully read or understand. Hidden charges, penalties and high interest rates are easy to miss.

## Solution
Upload a photo or PDF. BillSamjho returns:
- Key numbers (interest rate, EMI, tenure, amount)
- Charges and penalties
- Red flags
- A simple summary and questions to ask the lender
- A spoken audio summary in Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati or English

## Tech stack
Python, Gradio, Groq API (vision LLM), PyMuPDF, gTTS

## Run locally
1. `pip install -r requirements.txt`
2. Set your key: `$env:GROQ_API_KEY="your_key"` (Windows PowerShell)


3. `python app.py` and open http://127.0.0.1:7860

## Safety
It never invents numbers (shows "not found"), gives no legal or financial advice, and tells users to confirm with their bank.

## Future scope
WhatsApp bot, offline mode, more languages, partnerships with banks, NGOs and self-help groups.
