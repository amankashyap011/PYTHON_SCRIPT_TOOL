import os
import pandas as pd

# Folder path containing Excel files
folder_path = r"C:\Users\abhis\Desktop\movies\nokia_excelsheet"

# List to hold all dataframes
all_dfs = []

# Loop through all files in the folder
for file in os.listdir(folder_path):
    if file.endswith('.xlsx') or file.endswith('.xls'):
        file_path = os.path.join(folder_path, file)
        # Read each excel file (assuming first sheet)
        df = pd.read_excel(file_path)
        all_dfs.append(df)

# Concatenate all dataframes
merged_df = pd.concat(all_dfs, ignore_index=True)

# Output file path
output_file = os.path.join(folder_path, 'all_nokia_product.code.xlsx')

# Save merged dataframe to a single excel file
merged_df.to_excel(output_file, index=False)

print(f"Merged Excel saved to {output_file}")
