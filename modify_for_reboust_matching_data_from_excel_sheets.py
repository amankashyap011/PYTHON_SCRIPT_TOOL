import pandas as pd
import os

# File paths
sheet1_path = r"C:\Users\abhis\Desktop\movies\nokia_excelsheet\all_nokia_product.code.xlsx"
sheet2_path = r"C:\Users\abhis\Desktop\movies\nokia_excelsheet\sheet 2\Codes_Status_List.xlsx"
output_folder = r"C:\Users\abhis\Desktop\movies\nokia_excelsheet\final_result_2"
os.makedirs(output_folder, exist_ok=True)
output_file = os.path.join(output_folder, "product_with_visible_ICs.name.xlsx")

# Read Excel sheets
sheet1_df = pd.read_excel(sheet1_path)
sheet2_df = pd.read_excel(sheet2_path)

# Extract column 1 'Code' from sheet2 as list of strings, strip whitespace and lower case for uniformity
codes_to_match = sheet2_df['Code'].astype(str).str.strip().str.lower().tolist()

# Extract column 1 from sheet1 as strings, strip whitespace and lower case to match
sheet1_col1 = sheet1_df.iloc[:, 0].astype(str).str.strip().str.lower()

matched_indices = set()

# Match ignoring case and whitespace
for code in codes_to_match:
    for idx, text in sheet1_col1.items():
        if code in text:
            matched_indices.add(idx)

# Extract matched rows
matched_df = sheet1_df.loc[list(matched_indices)]

# Save to output Excel file
matched_df.to_excel(output_file, index=False)

print(f"Matched data saved to {output_file}")
