import os
import re

# Set your folder path here
folder_path = r"G:\My Drive\COURT_LISTENER\QUALCOMM\trail_for_extraction_of_pages_with_image"

# Characters to replace
chars_to_replace = r'<>: /\\|?*,()'
# Create a regex pattern to match these characters
pattern = r'[<>: /\\|?*,()]'

for filename in os.listdir(folder_path):
    # Check if filename contains any of the special characters
    if re.search(pattern, filename):
        new_filename = re.sub(pattern, "_", filename)
        # Get full paths
        old_file = os.path.join(folder_path, filename)
        new_file = os.path.join(folder_path, new_filename)
        # Rename the file
        os.rename(old_file, new_file)
        print(f'Renamed "{filename}" to "{new_filename}"')

print("Renaming completed.")
