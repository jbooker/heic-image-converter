#!/usr/bin/env python3
"""
HEIC to JPG Converter
Converts HEIC images from a zip file to JPG format
"""

import zipfile
import os
from PIL import Image
import sys
from pathlib import Path
import pillow_heif

# Register HEIF opener
pillow_heif.register_heif_opener()

def convert_heic_to_jpg(input_zip_path, output_folder):
    """
    Convert all HEIC files in a zip archive to JPG format
    
    Args:
        input_zip_path (str): Path to the input zip file containing HEIC files
        output_folder (str): Path to the output folder for JPG files
    """
    
    # Create output folder if it doesn't exist
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    
    try:
        # Open the zip file
        with zipfile.ZipFile(input_zip_path, 'r') as zip_ref:
            # Get all files in the zip
            zip_files = zip_ref.namelist()
            
            # Filter for HEIC files (case insensitive)
            heic_files = [f for f in zip_files if f.lower().endswith('.heic')]
            
            if not heic_files:
                print("No HEIC files found in the zip archive.")
                return
            
            print(f"Found {len(heic_files)} HEIC files to convert.")
            
            # Process each HEIC file
            for heic_file in heic_files:
                try:
                    print(f"Converting: {heic_file}")
                    
                    # Extract the HEIC file to a temporary location
                    with zip_ref.open(heic_file) as heic_data:
                        # Create temporary file path
                        temp_heic_path = os.path.join(output_folder, f"temp_{os.path.basename(heic_file)}")
                        
                        # Write HEIC data to temporary file
                        with open(temp_heic_path, 'wb') as f:
                            f.write(heic_data.read())
                    
                    # Generate output filename (replace .heic with .jpg)
                    output_filename = os.path.splitext(os.path.basename(heic_file))[0] + '.jpg'
                    output_path = os.path.join(output_folder, output_filename)
                    
                    # Read HEIC and convert to PIL Image
                    heif_file = pillow_heif.read_heif(temp_heic_path)
                    
                    # Convert to PIL Image from bytes
                    img = Image.frombytes(
                        heif_file.mode,
                        heif_file.size,
                        heif_file.data,
                        "raw"
                    )
                    
                    # Convert to RGB if needed
                    if img.mode in ('RGBA', 'LA', 'P'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Save as JPG
                    img.save(output_path, 'JPEG', quality=95)
                    
                    # Clean up temporary file
                    if os.path.exists(temp_heic_path):
                        os.remove(temp_heic_path)
                    
                    print(f"  Saved as: {output_filename}")
                
                except Exception as e:
                    print(f"  Error converting {heic_file}: {str(e)}")
        
        print(f"\nConversion complete! JPG files saved to: {output_folder}")
        
    except zipfile.BadZipFile:
        print(f"Error: {input_zip_path} is not a valid zip file.")
        sys.exit(1)
    except Exception as e:
        print(f"Error processing zip file: {str(e)}")
        sys.exit(1)



def main():
    """Main function to handle command line arguments"""
    if len(sys.argv) != 3:
        print("Usage: python heic_converter.py <input_zip_file> <output_folder>")
        print("Example: python heic_converter.py images.zip ./output")
        sys.exit(1)
    
    input_zip_path = sys.argv[1]
    output_folder = sys.argv[2]
    
    # Check if input zip file exists
    if not os.path.exists(input_zip_path):
        print(f"Error: Input file {input_zip_path} does not exist.")
        sys.exit(1)
    
    # Check if input file is a zip file
    if not input_zip_path.lower().endswith('.zip'):
        print("Error: Input file must be a .zip file.")
        sys.exit(1)
    
    convert_heic_to_jpg(input_zip_path, output_folder)

if __name__ == "__main__":
    main()