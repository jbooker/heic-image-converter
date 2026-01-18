// Global variables
let uploadedFiles = [];

// DOM elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const browseBtn = document.getElementById('browse-btn');
const fileList = document.getElementById('file-list');
const convertBtn = document.getElementById('convert-btn');
const progressSection = document.getElementById('progress-section');
const progressBarFill = document.getElementById('progress-bar-fill');
const progressText = document.getElementById('progress-text');
const outputFolder = document.getElementById('output-folder');
const errorMessage = document.getElementById('error-message');

// Event listeners
browseBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleFileSelect);
dropZone.addEventListener('dragover', handleDragOver);
dropZone.addEventListener('drop', handleDrop);
convertBtn.addEventListener('click', startConversion);

// Prevent default drag behaviors
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, preventDefaults, false);
});

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// Handle drag events
function handleDragOver(e) {
    e.dataTransfer.dropEffect = 'copy';
    dropZone.style.backgroundColor = '#e3f2fd';
    dropZone.style.borderColor = '#2980b9';
}

dropZone.addEventListener('dragleave', function() {
    dropZone.style.backgroundColor = '#f8f9fa';
    dropZone.style.borderColor = '#3498db';
});

// Handle file drop
function handleDrop(e) {
    dropZone.style.backgroundColor = '#f8f9fa';
    dropZone.style.borderColor = '#3498db';
    
    const dt = e.dataTransfer;
    const files = dt.files;
    
    addFiles(files);
}

// Handle file selection
function handleFileSelect(e) {
    const files = e.target.files;
    addFiles(files);
}

// Add files to the upload list
function addFiles(files) {
    // Validate file types
    const validFiles = [];
    const invalidFiles = [];
    
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const fileExtension = file.name.split('.').pop().toLowerCase();
        
        if (fileExtension === 'heic' || fileExtension === 'zip') {
            validFiles.push(file);
        } else {
            invalidFiles.push(file.name);
        }
    }
    
    if (invalidFiles.length > 0) {
        showError(`Invalid file types: ${invalidFiles.join(', ')}. Only HEIC and ZIP files are accepted.`);
        return;
    }
    
    // Add valid files to the list
    for (let i = 0; i < validFiles.length; i++) {
        const file = validFiles[i];
        
        // Check if file is already in the list
        if (!uploadedFiles.some(f => f.name === file.name && f.size === file.size)) {
            uploadedFiles.push(file);
            displayFile(file);
        }
    }
    
    updateConvertButton();
}

// Display uploaded file in the list
function displayFile(file) {
    const fileItem = document.createElement('div');
    fileItem.className = 'file-item';
    fileItem.innerHTML = `
        <span class="file-name">${file.name}</span>
        <button class="remove-btn" onclick="removeFile('${file.name}', ${file.size})">Remove</button>
    `;
    
    fileList.appendChild(fileItem);
}

// Remove file from the list
function removeFile(fileName, fileSize) {
    uploadedFiles = uploadedFiles.filter(file => !(file.name === fileName && file.size === fileSize));
    updateFileList();
    updateConvertButton();
}

// Update file list display
function updateFileList() {
    fileList.innerHTML = '';
    uploadedFiles.forEach(file => displayFile(file));
}

// Update convert button state
function updateConvertButton() {
    convertBtn.disabled = uploadedFiles.length === 0;
}

// Start conversion process
async function startConversion() {
    if (uploadedFiles.length === 0) return;
    
    // Hide error message and show progress section
    errorMessage.classList.remove('show');
    progressSection.style.display = 'block';
    
    try {
        // Reset progress
        progressBarFill.style.width = '0%';
        progressText.textContent = '0% complete';
        outputFolder.innerHTML = '';
        
        // Create formData and send to backend
        const formData = new FormData();
        
        // Add file data to form
        uploadedFiles.forEach(file => {
            formData.append('files', file);
        });
        
        // Send request to backend endpoint
        const response = await fetch('/convert', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }
        
        const result = await response.json();
        updateProgress(100, 'Conversion complete!');
        displayOutputFolder(result.outputFolder);
        showSuccess('All files converted successfully!');
        
        // Reset file input
        fileInput.value = '';
        uploadedFiles = [];
        updateFileList();
        updateConvertButton();
        
    } catch (error) {
        showError(`Error during conversion: ${error.message}`);
        updateProgress(0, 'Error occurred');
        console.error('Conversion error:', error);
    }
}

// Update progress bar
function updateProgress(percentage, message) {
    progressBarFill.style.width = `${percentage}%`;
    progressText.textContent = `${percentage}% complete`;
}

// Display output folder information
function displayOutputFolder(folderPath) {
    outputFolder.innerHTML = `
        <p>Converted files saved in:</p>
        <p><strong>${folderPath}</strong></p>
    `;
    
    // Add download button if needed
    const downloadBtn = document.createElement('button');
    downloadBtn.textContent = 'Download All Converted Files';
    downloadBtn.className = 'convert-btn';
    downloadBtn.style.marginTop = '15px';
    downloadBtn.onclick = () => downloadConvertedFiles(folderPath);
    outputFolder.appendChild(downloadBtn);
}

// Function to download converted files
function downloadConvertedFiles(folderPath) {
    // This would be implemented on the backend
    alert('Please implement the backend endpoint to download converted files');
}

// Show error message
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.add('show');
}

// Show success message
function showSuccess(message) {
    showError(message);
    errorMessage.style.backgroundColor = '#e8f5e9';
    errorMessage.style.borderColor = '#2e7d32';
    errorMessage.style.color = '#2e7d32';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorMessage.classList.remove('show');
        errorMessage.style.backgroundColor = '#ffebee';
        errorMessage.style.borderColor = '#c62828';
        errorMessage.style.color = '#c62828';
    }, 5000);
}