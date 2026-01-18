#!/usr/bin/env python3
"""
Flask web application for HEIC to JPG converter
"""

from flask import Flask, request, render_template, redirect, url_for, flash, send_file
import zipfile
import os
import tempfile
from PIL import Image
from werkzeug.utils import secure_filename
import sys
from pathlib import Path
import pillow_heif

# Register HEIF opener
pillow_heif.register_heif_opener()

app = Flask(__name__)
app.secret_key = 'heic_converter_secret_key'  # Change this to a random secret key in production

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Store conversion progress
conversion_progress = {}

# Create directories if they don't exist
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path(OUTPUT_FOLDER).mkdir(parents=True, exist_ok=True)

def convert_heic_to_jpg(input_zip_path, output_folder, job_id=None, file_prefix=None):
    """
    Convert all HEIC files in a zip archive to JPG format
    
    Args:
        input_zip_path (str): Path to the input zip file containing HEIC files
        output_folder (str): Path to the output folder for JPG files
        job_id (str): Optional job ID for tracking progress
        file_prefix (str): Optional prefix for output filenames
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
                flash("No HEIC files found in the zip archive.")
                return None
            
            total_files = len(heic_files)
            converted_files = []
            
            # Update initial progress
            if job_id:
                conversion_progress[job_id] = {'current': 0, 'total': total_files}
            
            # Process each HEIC file
            for index, heic_file in enumerate(heic_files):
                try:
                    # Extract to a proper temp directory
                    import tempfile
                    temp_dir = tempfile.gettempdir()
                    temp_heic_path = os.path.join(temp_dir, f"heic_temp_{index}_{os.path.basename(heic_file)}")
                    
                    # Extract and write HEIC file
                    with zip_ref.open(heic_file) as heic_data:
                        file_content = heic_data.read()
                    
                    # Verify we got data
                    if len(file_content) == 0:
                        raise Exception("Extracted file is empty")
                    
                    # Write to disk
                    with open(temp_heic_path, 'wb') as f:
                        f.write(file_content)
                    
                    # Verify file was written
                    if not os.path.exists(temp_heic_path):
                        raise Exception("Failed to write temporary file")
                    
                    file_size = os.path.getsize(temp_heic_path)
                    if file_size == 0:
                        raise Exception("Written file is empty")
                    
                    # Check file header
                    with open(temp_heic_path, 'rb') as f:
                        header = f.read(12)
                        if len(header) < 12:
                            raise Exception(f"File too small: {file_size} bytes")
                    
                    # Generate output filename (replace .heic with .jpg)
                    if file_prefix:
                        output_filename = f"{file_prefix}_{index + 1}.jpg"
                    else:
                        output_filename = os.path.splitext(os.path.basename(heic_file))[0] + '.jpg'
                    output_path = os.path.join(output_folder, output_filename)
                    
                    # Check if file is already JPEG (ffd8 magic number)
                    if header[:2] == b'\xff\xd8':
                        # Already a JPEG, just copy it
                        import shutil
                        shutil.copy2(temp_heic_path, output_path)
                    elif b'ftyp' in header:
                        # Valid HEIC file, convert it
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
                    else:
                        raise Exception(f"Unknown file format (header: {header[:12].hex()})")
                    
                    # Update progress
                    if job_id:
                        conversion_progress[job_id] = {'current': index + 1, 'total': total_files}
                    
                    # Clean up temporary file
                    try:
                        if os.path.exists(temp_heic_path):
                            os.remove(temp_heic_path)
                    except:
                        pass
                    
                    converted_files.append(output_filename)
                
                except Exception as e:
                    print(f"  Error converting {heic_file}: {str(e)}")
                    flash(f"Error converting {heic_file}: {str(e)}")
        
        return converted_files
        
    except zipfile.BadZipFile:
        flash("Error: Invalid zip file.")
        return None
    except Exception as e:
        flash(f"Error processing zip file: {str(e)}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/progress/<job_id>')
def progress(job_id):
    """Return the current conversion progress"""
    if job_id in conversion_progress:
        return conversion_progress[job_id]
    return {'current': 0, 'total': 0}

@app.route('/convert', methods=['POST'])
def convert():
    if 'zip_file' not in request.files:
        flash('No file selected')
        return redirect(url_for('index'))
    
    file = request.files['zip_file']
    
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('index'))
    
    if file and file.filename.endswith('.zip'):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Get job ID and file prefix from form data
        job_id = request.form.get('job_id', None)
        file_prefix = request.form.get('file_prefix', None)
        
        # Process the conversion
        output_folder = os.path.join(OUTPUT_FOLDER, os.path.splitext(filename)[0])
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        
        converted_files = convert_heic_to_jpg(file_path, output_folder, job_id, file_prefix)
        
        if converted_files and len(converted_files) > 0:
            # Clean up progress data
            if job_id in conversion_progress:
                del conversion_progress[job_id]
            
            # Create a zip file of all converted files
            zip_filename = f"{os.path.splitext(filename)[0]}_converted.zip"
            zip_path = os.path.join(OUTPUT_FOLDER, zip_filename)
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for converted_file in converted_files:
                    file_path_to_add = os.path.join(output_folder, converted_file)
                    zipf.write(file_path_to_add, converted_file)
            
            # Send the file for download
            return send_file(
                zip_path, 
                as_attachment=True, 
                download_name=zip_filename,
                mimetype='application/zip'
            )
        else:
            flash('No HEIC files were converted. Please check your ZIP file.')
            return redirect(url_for('index'))
    else:
        flash('Please upload a .zip file')
        return redirect(url_for('index'))

@app.route('/download/<folder>')
def download_results(folder):
    # Create a zip file of all converted files
    import zipfile
    import shutil
    
    folder_path = os.path.join(OUTPUT_FOLDER, folder)
    
    if not os.path.exists(folder_path):
        flash('No results found')
        return redirect(url_for('index'))
    
    # Create a temporary zip file
    zip_filename = f"{folder}_converted.zip"
    zip_path = os.path.join(OUTPUT_FOLDER, zip_filename)
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for file in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file)
            zipf.write(file_path, file)
    
    return send_file(zip_path, as_attachment=True, download_name=zip_filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)