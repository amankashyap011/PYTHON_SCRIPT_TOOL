import fitz  # PyMuPDF
import os

input_folder = r"C:\Users\abhis\Desktop\movies\trail_input"
output_folder = r"C:\Users\abhis\Desktop\movies\output_trail"

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(input_folder):
    if filename.lower().endswith(".pdf"):
        pdf_path = os.path.join(input_folder, filename)
        pdf_file = fitz.open(pdf_path)
        file_base_name = os.path.splitext(filename)[0]  # get filename without extension

        for page_num in range(len(pdf_file)):
            page = pdf_file.load_page(page_num)
            images = page.get_images(full=True)

            if images:
                print(f"[+] Found {len(images)} images in '{filename}' on page {page_num + 1}")

                for img_index, img in enumerate(images, start=1):
                    xref = img[0]
                    base_image = pdf_file.extract_image(xref)
                    image_bytes = base_image.get("image")
                    image_ext = base_image.get("ext")

                    # Extra safety checks
                    if not image_bytes:
                        print(f"[-] Skipped: image at page {page_num + 1} img {img_index} (No Data)")
                        continue
                    if not image_ext or len(image_bytes) < 100:
                        print(f"[-] Skipped: image at page {page_num + 1} img {img_index} (Unknown format or tiny size)")
                        continue

                    # renamed image saving line to older filename + page no + image no
                    image_name = f"{file_base_name}_page{page_num + 1}_img{img_index}.{image_ext}"
                    image_path = os.path.join(output_folder, image_name)

                    try:
                        with open(image_path, "wb") as img_file:
                            img_file.write(image_bytes)
                        print(f"[+] Saved: {image_name}")
                    except Exception as e:
                        print(f"[!] Error writing {image_name}: {e}")

print("Image extraction completed.")
