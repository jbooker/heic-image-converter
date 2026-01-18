# HEIC to JPG Converter

A web application that converts HEIC (High Efficiency Image Coding) files to JPG format.

## Features

- Web interface for easy file upload
- Converts all HEIC files in a ZIP archive to JPG
- Batch processing of multiple images
- Drag and drop file upload support

## Requirements

- Python 3.6+
- Flask
- Pillow (PIL)
- python-magic

## Installation

1. Clone the repository
2. Create a virtual environment:
```bash
python -m venv venv
```
3. Activate the virtual environment:
```bash
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```
4. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python app.py
```
2. Open your web browser and go to `http://localhost:5000`
3. Upload a ZIP file containing HEIC images
4. Download the converted JPG files when processing is complete

## How it Works

1. The user uploads a ZIP file containing HEIC images
2. The application extracts the ZIP file
3. HEIC files are converted to JPG using Pillow
4. The converted JPG files are packaged back into a ZIP file
5. The user can download the converted ZIP file

## License

This project is licensed under the MIT License.
