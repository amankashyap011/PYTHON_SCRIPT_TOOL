import os
import fitz  # PyMuPDF
from PIL import Image
import pytesseract
from ultralytics import YOLO

input_folder = r'C:\Users\abhis\Desktop\movies\trail_input'
output_folder = r'C:\Users\abhis\Desktop\movies\trail_input\output'
os.makedirs(output_folder, exist_ok=True)

model = YOLO('yolov8n.pt')  # small pretrained model

def classify_image(img):
    text = pytesseract.image_to_string(img)
    if len(text.strip()) > 25 and img.size[0] > 100 and img.size[1] > 100:
        return 'text_only'

    results = model(img)
    classes = [result.boxes.cls[0].item() for result in results]

    # Simplified: if anything detected, classify as 'electronic_object'
    if classes:
        return 'electronic_object'
    return 'diagram_or_table'

def extract_save_images(pdf_path, out_dir):
    doc = fitz.open(pdf_path)
    for pg in range(len(doc)):
        for img_index, img in enumerate(doc.get_page_images(pg)):
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)
            if pix.n < 5:
                continue
            img_pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            cat = classify_image(img_pil)
            if cat == 'text_only':
                continue
            out_path = os.path.join(out_dir, f"{os.path.basename(pdf_path)}_page{pg}_img{img_index}_{cat}.png")
            img_pil.save(out_path)

for fname in os.listdir(input_folder):
    if fname.lower().endswith('.pdf'):
        extract_save_images(os.path.join(input_folder, fname), output_folder)
