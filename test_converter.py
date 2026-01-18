#!/usr/bin/env python3
"""
Test script for HEIC converter
Creates a sample zip file with test HEIC data for testing
"""

import zipfile
import os
from pathlib import Path

def create_test_zip():
    """Create a test zip file with dummy HEIC data"""
    # Create a test zip file
    test_zip = "test_images.zip"
    
    # Create temporary directory for test files
    test_dir = "test_temp"
    Path(test_dir).mkdir(exist_ok=True)
    
    # Create some dummy files (simulating HEIC files)
    # In a real scenario, these would be actual HEIC files
    dummy_files = [
        "image1.heic",
        "image2.heic", 
        "photo3.heic"
    ]
    
    for filename in dummy_files:
        file_path = os.path.join(test_dir, filename)
        # Create a dummy file with some content
        with open(file_path, 'w') as f:
            f.write(f"Dummy HEIC content for {filename}\n")
    
    # Create zip file
    with zipfile.ZipFile(test_zip, 'w') as zipf:
        for filename in dummy_files:
            file_path = os.path.join(test_dir, filename)
            zipf.write(file_path, filename)
    
    # Clean up temp directory
    for filename in dummy_files:
        os.remove(os.path.join(test_dir, filename))
    os.rmdir(test_dir)
    
    print(f"Created test zip file: {test_zip}")
    return test_zip

if __name__ == "__main__":
    create_test_zip()