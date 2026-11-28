"""
OsteoXAI Radiograph Validator
Validates image file integrity, pixel format, dimensions, and computes cryptographic hashes.
"""
import os
import sys
import hashlib
from PIL import Image
import numpy as np

def compute_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def compute_dhash(image, hash_size=8):
    # Convert to grayscale and resize to (hash_size + 1, hash_size)
    img_gray = image.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = np.array(img_gray)
    # Compute horizontal gradient
    diff = pixels[:, 1:] > pixels[:, :-1]
    # Convert boolean array to hex string
    decimal_val = 0
    hex_str = []
    for index, val in enumerate(diff.flatten()):
        if val:
            decimal_val += 2**(index % 8)
        if (index % 8) == 7:
            hex_str.append(hex(decimal_val)[2:].rjust(2, '0'))
            decimal_val = 0
    return ''.join(hex_str)

def validate_image_file(file_path, min_dim=512):
    results = {
        'file_path': file_path,
        'valid': False,
        'readable': False,
        'file_size_bytes': 0,
        'format': None,
        'width': 0,
        'height': 0,
        'mode': None,
        'sha256': None,
        'dhash': None,
        'is_grayscale_or_replicated': False,
        'min_dimension_met': False,
        'errors': [],
        'warnings': []
    }
    
    if not os.path.exists(file_path):
        results['errors'].append("File does not exist.")
        return results

    try:
        results['file_size_bytes'] = os.path.getsize(file_path)
        results['sha256'] = compute_sha256(file_path)
        
        with Image.open(file_path) as img:
            results['readable'] = True
            results['format'] = img.format
            results['width'], results['height'] = img.size
            results['mode'] = img.mode
            results['dhash'] = compute_dhash(img)
            
            # Check dimensions
            if min(results['width'], results['height']) >= min_dim:
                results['min_dimension_met'] = True
            else:
                results['warnings'].append(f"Image dimension ({results['width']}x{results['height']}) below recommended {min_dim}px.")
            
            # Check grayscale representation
            if img.mode in ['L', 'I', 'I;16']:
                results['is_grayscale_or_replicated'] = True
            elif img.mode == 'RGB':
                # Check if R==G==B
                arr = np.array(img)
                if np.array_equal(arr[:, :, 0], arr[:, :, 1]) and np.array_equal(arr[:, :, 1], arr[:, :, 2]):
                    results['is_grayscale_or_replicated'] = True
                else:
                    results['warnings'].append("Image is multi-channel RGB with color differences (expected grayscale radiograph).")
            else:
                results['warnings'].append(f"Uncommon image mode: {img.mode}")
                
        results['valid'] = results['readable'] and len(results['errors']) == 0
    except Exception as e:
        results['errors'].append(f"Read failure: {str(e)}")
        
    return results

if __name__ == '__main__':
    if len(sys.argv) > 1:
        res = validate_image_file(sys.argv[1])
        print(f"Validation result for {sys.argv[1]}:")
        for k, v in res.items():
            print(f"  {k}: {v}")
    else:
        print("Usage: python validate_radiograph.py <path_to_image>")
