import pytesseract
from PIL import Image
import pandas as pd

def extract_data(image_path):
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    data = []
    for line in text.split('\n'):
        parts = line.strip().split()
        if len(parts) == 2:
            code, status = parts
            data.append([code, status])
    return data

image_files = [
    "WhatsApp-Image-2025-10-28-at-21.00.03_1399d31c.jpg",
    "WhatsApp-Image-2025-10-28-at-21.00.01_ffef8a8a.jpg",
    "WhatsApp-Image-2025-10-28-at-21.00.01_356368fb.jpg",
    "WhatsApp-Image-2025-10-28-at-21.00.02_df116ad9.jpg",
    "WhatsApp-Image-2025-10-28-at-21.00.03_736967ea.jpg",
    "WhatsApp-Image-2025-10-28-at-21.00.02_0a7de169.jpg"
]

all_data = []
for img_file in image_files:
    all_data += extract_data(img_file)

df = pd.DataFrame(all_data, columns=['Code', 'Status'])
df.to_excel("codes_status.xlsx", index=False)
