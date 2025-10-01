import numpy as np
import cv2
import os

def open_image(path: str):
    """
    Open an image from the specified file path.

    Args:
        path (str): The path to the image file.

    Returns:
        img: The image in BGR format.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("Invalid file path provided.")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"No file found at the specified path: {path}")
    return cv2.imread(path)

def count_raindrops(img, min_size: int = 10, blur_level: int = 5, contour_thickness: int = 2):
    """
    Detect and count raindrops in an image.
    
    Args:
        img: Input BGR image.
        min_size: Minimum pixel area for a raindrop to be counted.
        blur_level: Kernel size for Gaussian blur (odd integer).
        contour_thickness: Thickness of drawn contour lines.

    Returns:
        num_drops: Number of raindrops detected (after filtering).
        overlay: BGR image with filtered raindrops highlighted in red.
    """
    
    if img is None:
        raise ValueError("Invalid image provided.")
    
    if blur_level % 2 == 0 or blur_level < 1:
        raise ValueError("blur_level must be a positive odd integer.")
    
    if min_size < 1:
        raise ValueError("min_size must be a positive integer.")
    
    if contour_thickness < 1:
        raise ValueError("contour_thickness must be a positive integer.")
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Smooth image
    blurred = cv2.GaussianBlur(gray, (blur_level, blur_level), 0)
    
    # Canny thresholds via Otsu
    otsu_thresh, _ = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    low = int(0.5 * otsu_thresh)
    high = int(1.5 * otsu_thresh)
    
    # Edge detection
    edges = cv2.Canny(blurred, low, high)
    
    # Close small gaps
    kernel = np.ones((2, 2), np.uint8)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
    
    # Connected components
    num_labels, labels = cv2.connectedComponents(closed)
    
    # Filter small components
    counts = []
    for i in range(1, num_labels):
        component = (labels == i).astype(np.uint8)
        if cv2.countNonZero(component) >= min_size:
            counts.append(i)
    
    # Draw contours directly from filtered components
    overlay = img.copy()
    for i in counts:
        component_mask = (labels == i).astype(np.uint8) * 255
        contours, _ = cv2.findContours(component_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(overlay, contours, -1, (0, 0, 255), contour_thickness)
    
    return len(counts), cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)