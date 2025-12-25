import os
import pandas as pd

# Source directory path for folder analysis
directory_path = r"C:\Users\abhis\Desktop\movies\All_Nokia_eBay\Nokia"

# Destination directory path for saving the Excel file
output_dir = r"C:\Users\abhis\Desktop\movies\All_Nokia_eBay\Nokia AirScale Base Station"
excel_filename = "Nokia.xlsx"
excel_filepath = os.path.join(output_dir, excel_filename)

# Supported image extensions
image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp')

results = []
for folder in os.listdir(directory_path):
    full_path = os.path.join(directory_path, folder)
    if os.path.isdir(full_path):
        image_count = sum(
            1 for filename in os.listdir(full_path)
            if filename.lower().endswith(image_extensions)
        )
        results.append({'Folder Name': folder, 'Image Count': image_count})

df = pd.DataFrame(results)
df.to_excel(excel_filepath, index=False, sheet_name="Folders")
