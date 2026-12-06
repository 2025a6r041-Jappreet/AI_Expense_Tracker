
import os
import uuid
import re
import shutil
from io import BytesIO
from datetime import datetime

import pytesseract
from PIL import Image
from pdf2image import convert_from_bytes

# Use Windows executable locally; use PATH on Streamlit Cloud
if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = (
        r"J:\Program Files\Tesseract-OCR\tesseract.exe"
    )
else:
    pytesseract.pytesseract.tesseract_cmd = (
        shutil.which("tesseract") or "tesseract"
    )

def extract_receipt_text(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    if uploaded_file.type == "application/pdf":

        if os.name == "nt":

            pages = convert_from_bytes(
                file_bytes,
                poppler_path=r"J:\Program Files\Poppler\poppler-26.09.0\Library\bin"
            )

        else:

            pages = convert_from_bytes(file_bytes)

        extracted_text = []

        for page in pages:
            text = pytesseract.image_to_string(page)
            extracted_text.append(text)

        return "\n".join(extracted_text)

    else:
        image = Image.open(BytesIO(file_bytes))
        return pytesseract.image_to_string(image)


def extract_amount(text):

    patterns = [
        r"(?:grand\s*total|total\s*amount|amount\s*payable|net\s*amount|total)\s*[:\-]?\s*(?:₹|rs\.?|inr)?\s*([0-9,]+\.?\d*)",
        r"(?:₹|rs\.?|inr)\s*([0-9,]+\.?\d*)"
    ]

    for pattern in patterns:

        matches = re.findall(
            pattern,
            text,
            re.IGNORECASE
        )

        if matches:
            amount = matches[0].replace(",", "")
            return float(amount)

    return None

def extract_date(text):

    patterns = [
        r"\b\d{2}[-/]\d{2}[-/]\d{4}\b",
        r"\b\d{4}[-/]\d{2}[-/]\d{2}\b"
    ]

    for pattern in patterns:

        matches = re.findall(pattern, text)

        if matches:

            date_text = matches[0]

            formats = [
                "%d-%m-%Y",
                "%d/%m/%Y",
                "%Y-%m-%d",
                "%Y/%m/%d"
            ]

            for date_format in formats:

                try:
                    return datetime.strptime(
                        date_text,
                        date_format
                    ).date()

                except ValueError:
                    continue

    return None

def extract_merchant(text):

    lines = [
        line.strip()
        for line in text.split("\n")
        if line.strip()
    ]

    if lines:
        return lines[0]

    return None

def extract_receipt_details(text):

    amount = extract_amount(text)
    date = extract_date(text)
    merchant = extract_merchant(text)

    return {
        "merchant": merchant,
        "amount": amount,
        "date": str(date) if date else None
    }

def upload_receipt(client, user_id, uploaded_file):

    file_bytes = uploaded_file.getvalue()

    extension = os.path.splitext(uploaded_file.name)[1].lower()

    file_name = f"{uuid.uuid4()}{extension}"

    file_path = f"{user_id}/{file_name}"

    client.storage.from_("receipts").upload(
        file_path,
        file_bytes,
        {
            "content-type": uploaded_file.type,
            "upsert": "false"
        }
    )

    file_type = (
        "pdf"
        if uploaded_file.type == "application/pdf"
        else "image"
    )

    response = (
        client.table("receipts")
        .insert({
            "user_id": user_id,
            "file_name": uploaded_file.name,
            "file_path": file_path,
            "file_type": file_type,
            "processing_status": "pending"
        })
        .execute()
    )

    return response.data


def save_extracted_text(
    client,
    user_id,
    receipt_id,
    extracted_text,
    details
):

    response = (
        client.table("receipts")
        .update({
            "extracted_text": extracted_text,
            "extracted_amount": details["amount"],
            "extracted_date": details["date"],
            "extracted_merchant": details["merchant"],
            "processing_status": "processed"
        })
        .eq("id", receipt_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response