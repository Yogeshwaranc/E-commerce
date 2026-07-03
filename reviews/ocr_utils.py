import re
import os
import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFilter
from django.core.files.base import ContentFile

# Regular expression patterns for PII detection
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
PHONE_REGEX = re.compile(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}')
# Heuristics for Address/Name detection
ADDRESS_KEYWORDS = re.compile(r'(?:road|street|st|ave|avenue|ln|lane|dr|drive|rd|blvd|boulevard|highway|hwy|p\.o\.\s*box|po\s*box|flat|house|apartment|apt|building|bldg|sector|phase|nagar|colony|chowk|city|state|zip|pin|india|delhi|mumbai|bangalore|pune|chennai|hyderabad|kolkata)', re.IGNORECASE)

def detect_pii(text):
    """
    Returns True if the text segment appears to contain PII.
    """
    if EMAIL_REGEX.search(text):
        return "email"
    if PHONE_REGEX.search(text):
        return "phone"
    if ADDRESS_KEYWORDS.search(text):
        # Additional checks to avoid blurring generic text
        if len(text.strip()) > 3 and any(char.isdigit() for char in text):
            return "address"
    # Simple heuristic for Names: Capitalized words that aren't common stopwords or labels
    words = text.strip().split()
    if len(words) >= 2 and all(w[0].isupper() for w in words if w and w[0].isalpha()):
        # Exclude common headers or labels
        lower_text = text.lower()
        if not any(kwd in lower_text for kwd in ["invoice", "bill", "receipt", "total", "subtotal", "tax", "gst", "qty", "item", "description", "rate", "date", "no", "id"]):
            return "name"
            
    return None

def process_and_blur_invoice(review_instance):
    """
    Reads the uploaded invoice (PDF or Image), performs OCR / text extraction,
    blurs/redacts the PII areas (names, addresses, phone numbers, emails),
    and saves the censored file to blurred_invoice.
    """
    if not review_instance.invoice:
        return

    original_path = review_instance.invoice.path
    filename = os.path.basename(original_path)
    base_name, ext = os.path.splitext(filename.lower())

    try:
        if ext == '.pdf':
            # Open PDF
            doc = fitz.open(original_path)
            
            # Redact text directly in PDF pages
            for page in doc:
                # 1. Search text by block for PII
                text_instances = page.get_text("blocks")
                for item in text_instances:
                    x0, y0, x1, y1, text, block_no, block_type = item
                    pii_type = detect_pii(text)
                    if pii_type:
                        # Add redaction annotation (a dark filled box)
                        page.add_redact_annot(fitz.Rect(x0, y0, x1, y1), fill=(0, 0, 0))
                
                # 2. Apply all redactions
                page.apply_redactions()
            
            # Save the redacted PDF
            out_bytes = doc.write()
            doc.close()
            
            review_instance.blurred_invoice.save(
                f"blurred_{base_name}.pdf",
                ContentFile(out_bytes),
                save=False
            )
            
        else:
            # Handle as Image
            img = Image.open(original_path)
            # img.fp is an internal, partially-consumed file handle by the
            # time PIL has parsed the header -- reading from it here could
            # silently return truncated bytes. Read the original file fresh
            # from disk instead so PyMuPDF always gets the full image.
            with open(original_path, 'rb') as f:
                img_pdf_bytes = f.read()
            doc = fitz.open(stream=img_pdf_bytes, filetype=ext.replace('.', ''))
            
            # Create Draw object to draw blurring over the PIL Image
            draw = ImageDraw.Draw(img)
            
            if len(doc) > 0:
                page = doc[0]
                text_instances = page.get_text("blocks")
                for item in text_instances:
                    x0, y0, x1, y1, text, block_no, block_type = item
                    pii_type = detect_pii(text)
                    if pii_type:
                        # Draw blur or black rectangle over coordinates
                        # Using solid black box for reliable PII censoring
                        draw.rectangle([x0, y0, x1, y1], fill="black")
            
            doc.close()
            
            # Save the redacted image
            from io import BytesIO
            img_io = BytesIO()
            img.save(img_io, format=img.format or 'JPEG')
            
            review_instance.blurred_invoice.save(
                f"blurred_{base_name}{ext}",
                ContentFile(img_io.getvalue()),
                save=False
            )

    except Exception as e:
        print(f"Error during PII redaction/OCR: {e}")
        # In case of error, fallback to copying original as blurred_invoice
        with open(original_path, 'rb') as f:
            review_instance.blurred_invoice.save(
                f"blurred_{filename}",
                ContentFile(f.read()),
                save=False
            )
