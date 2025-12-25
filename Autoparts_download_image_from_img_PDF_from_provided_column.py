import pandas as pd
import requests
import os

# File paths
excel_path = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\autoparts24_sensor_radar_5.xlsx'
save_dir = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\Radar_sensor_product_image'

# Make sure the output directory exists
os.makedirs(save_dir, exist_ok=True)

# Read Excel
df = pd.read_excel(excel_path)

# Check column exists
if 'ImageURL' not in df.columns:
    print("'ImageURL' column not found!")
else:
    for idx, url in df['ImageURL'].dropna().items():
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # Use index for filename, or customize as needed
                ext = url.split('.')[-1].split('?')[0]
                filename = f"image_{idx}.{ext}"
                path = os.path.join(save_dir, filename)
                with open(path, 'wb') as f:
                    f.write(response.content)
                print(f"Saved {filename}")
            else:
                print(f"Failed to download: {url}")
        except Exception as e:
            print(f"Error with {url}: {e}")
