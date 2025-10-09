import numpy as np
import matplotlib.pyplot as plt
from skimage.color import gray2rgb
from skimage import color, feature


def line_segment_finder(orig_img, hough_img, hough_threshold):
    """
    Detect line segments from Hough accumulator and draw them on the original image.

    Parameters
    ----------
    orig_img : ndarray (H, W) or (H, W, 3)
        Original grayscale or RGB image.
    hough_img : ndarray (rho_bins, theta_bins)
        Hough accumulator.
    hough_threshold : float
        Threshold above which Hough votes are considered strong.

    Returns
    -------
    cropped_line_img : ndarray
        Annotated image with detected line segments.
    """
    # Ensure image is RGB
    if orig_img.ndim == 2:
        img_rgb = gray2rgb(orig_img)
    else:
        img_rgb = orig_img.copy()

    fig, ax = plt.subplots()
    ax.imshow(img_rgb)
    ax.set_axis_off()

    # --------------------------------------
    # START ADDING YOUR CODE HERE
    # --------------------------------------

    (H, W) = orig_img.shape[:2]
    (N_rho, N_theta) = hough_img.shape

    # Define parameter ranges (same as in generateHoughAccumulator)
    theta_max = np.pi
    theta_min = 0
    theta_range = theta_max - theta_min
    
    max_rho = np.sqrt(H**2 + W**2)
    rho_min = -max_rho
    rho_max = max_rho
    rho_range = rho_max - rho_min
    
    # Find peaks in Hough accumulator
    if hough_threshold == 0:
        # Use more strict threshold (top 5% of votes) to get fewer, stronger lines
        threshold = np.percentile(hough_img, 95)
    else:
        threshold = hough_threshold
    
    # Find peaks above threshold
    peak_indices = np.where(hough_img > threshold)
    
    # Sort peaks by vote count and take only the strongest ones
    peak_values = hough_img[peak_indices]
    sorted_indices = np.argsort(peak_values)[::-1]  # Sort in descending order
    
    # Take only top 5 strongest peaks to avoid too many lines
    max_lines = min(5, len(sorted_indices))
    top_indices = sorted_indices[:max_lines]
    
    # Convert peak indices to line parameters and find line segments
    # Use only red color as shown in the reference image
    
    for idx in top_indices:
        rho_idx = peak_indices[0][idx]
        theta_idx = peak_indices[1][idx]
        
        # Convert bin indices back to parameter values
        theta = theta_min + (theta_idx + 0.5) * theta_range / N_theta
        rho = rho_min + (rho_idx + 0.5) * rho_range / N_rho
        
        # Find line segments by projecting edge pixels onto the detected line
        # and finding the extent of the line segment
        
        # Get edge pixels from the original image (convert to grayscale if needed)
        if orig_img.ndim == 3:
            gray_img = color.rgb2gray(orig_img)
        else:
            gray_img = orig_img
            
        # Use Canny edge detection on the original image to get better edge pixels
        edge_pixels = np.column_stack(np.where(feature.canny(gray_img, sigma=1.0) > 0))
        
        if len(edge_pixels) == 0:
            continue
            
        # Project edge pixels onto the line
        # Line equation: x*sin(theta) - y*cos(theta) + rho = 0
        # Distance from point (x,y) to line: |x*sin(theta) - y*cos(theta) + rho|
        
        distances = np.abs(edge_pixels[:, 1] * np.sin(theta) - 
                          edge_pixels[:, 0] * np.cos(theta) + rho)
        
        # Find pixels close to the line (within a threshold)
        line_threshold = 2.0  # pixels
        close_pixels = edge_pixels[distances < line_threshold]
        
        if len(close_pixels) < 5:  # Need minimum number of pixels for a line segment
            continue
        
        # Simple approach: find the actual extent of the line segment
        if abs(np.cos(theta)) > 1e-6:  # Not a vertical line
            # For line y = (x*sin(theta) + rho) / cos(theta)
            x_coords = close_pixels[:, 1]
            y_coords = close_pixels[:, 0]
            
            # Find the bounding box of the line segment
            x_min, x_max = np.min(x_coords), np.max(x_coords)
            y_min, y_max = np.min(y_coords), np.max(y_coords)
            
            # Extend the line segment slightly beyond the actual pixels
            # but keep it within image bounds
            margin = 5  # pixels
            x_start = max(0, x_min - margin)
            x_end = min(W-1, x_max + margin)
            
            # Generate line segment points
            x_segment = np.linspace(x_start, x_end, 100)
            y_segment = (x_segment * np.sin(theta) + rho) / np.cos(theta)
            
            # Filter points within image bounds
            valid_mask = ((y_segment >= 0) & (y_segment < H) & 
                         (x_segment >= 0) & (x_segment < W))
            x_valid = x_segment[valid_mask]
            y_valid = y_segment[valid_mask]
            
            if len(x_valid) > 2:  # Ensure we have enough points
                # Draw line segment - use red color only
                ax.plot(x_valid, y_valid, color='red', linewidth=3, alpha=0.8)
        else:
            # Handle vertical lines
            if abs(np.sin(theta)) > 1e-6:
                x_val = -rho / np.sin(theta)
                if 0 <= x_val < W:
                    # Find y extent of the line segment
                    y_coords = close_pixels[:, 0]
                    y_min, y_max = np.min(y_coords), np.max(y_coords)
                    
                    # Add small margin but keep within bounds
                    margin = 5
                    y_start = max(0, y_min - margin)
                    y_end = min(H-1, y_max + margin)
                    
                    # Draw vertical line segment - use red color only
                    ax.axvline(x=x_val, ymin=y_start/H, ymax=y_end/H, 
                             color='red', linewidth=3, alpha=0.8)

    # ---------------------------
    # END YOUR CODE HERE
    # ---------------------------

    # Convert figure to image array
    fig.canvas.draw()
    line_detected_img = np.array(fig.canvas.buffer_rgba())[..., 0:3]
    plt.close(fig)

    return line_detected_img