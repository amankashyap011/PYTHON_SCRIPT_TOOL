import pandas as pd

# Path to your Excel file
file_path = r"C:\Users\abhis\Aman\Ebay_product_excelsheet_for_automobiles\Jeep_product_keyword"

# Read the Excel file
df = pd.read_excel(file_path)

# Drop columns that are completely empty
cleaned_df = df.dropna(axis=1, how='all')

# Save the cleaned dataframe back to a new Excel file
cleaned_file_path = r"C:\Users\abhis\Aman\Ebay_product_excelsheet_for_automobiles\Jeep_product_keyword.xlsx"
cleaned_df.to_excel(cleaned_file_path, index=False)

print("Empty columns removed and new file saved at:", cleaned_file_path)
