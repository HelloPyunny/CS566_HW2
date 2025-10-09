import numpy as np
import matplotlib.pyplot as plt
from skimage import io
from skimage.color import gray2rgb
from tqdm import tqdm


def line_finder(orig_img, hough_img, hough_threshold):
    """
    Detect lines from Hough accumulator and overlay them on the original image.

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
    line_detected_img : ndarray
        Annotated image with detected lines.
    """

    # Ensure image is RGB for drawing
    if orig_img.ndim == 2:
        img_rgb = gray2rgb(orig_img)
    else:
        img_rgb = orig_img.copy()

    fig, ax = plt.subplots()
    ax.imshow(img_rgb)
    ax.set_axis_off()

    # --------------------------------------
    # TODO: START ADDING YOUR CODE HERE
    # --------------------------------------

    #(H, W) = orig_img.shape
    (H, W) = img_rgb.shape[:2]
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
    
    # Convert peak indices to line parameters and draw lines
    # Use only red color as shown in the reference image
    
    for idx in top_indices:
        rho_idx = peak_indices[0][idx]
        theta_idx = peak_indices[1][idx]
        
        # Convert bin indices back to parameter values
        theta = theta_min + (theta_idx + 0.5) * theta_range / N_theta
        rho = rho_min + (rho_idx + 0.5) * rho_range / N_rho
        
        # Generate points for the line
        # Line equation: x*sin(theta) - y*cos(theta) + rho = 0
        # Rearranged: y = (x*sin(theta) + rho) / cos(theta)
        
        if abs(np.cos(theta)) > 1e-6:  # Avoid division by zero
            # Generate x coordinates
            x_coords = np.linspace(0, W-1, 100)
            y_coords = (x_coords * np.sin(theta) + rho) / np.cos(theta)
            
            # Filter points that are within image bounds
            valid_mask = (y_coords >= 0) & (y_coords < H)
            x_valid = x_coords[valid_mask]
            y_valid = y_coords[valid_mask]
            
            if len(x_valid) > 0:
                # Draw line on the figure - use red color only
                ax.plot(x_valid, y_valid, color='red', linewidth=2, alpha=0.8)
        else:
            # Handle vertical lines (cos(theta) ≈ 0)
            # Line equation becomes: x*sin(theta) + rho = 0
            # So x = -rho / sin(theta)
            if abs(np.sin(theta)) > 1e-6:
                x_val = -rho / np.sin(theta)
                if 0 <= x_val < W:
                    ax.axvline(x=x_val, color='red', linewidth=2, alpha=0.8)

    # ---------------------------
    # END YOUR CODE HERE
    # ---------------------------

    # Convert figure to image array
    fig.canvas.draw()
    line_detected_img = np.array(fig.canvas.buffer_rgba())[..., 0:3]
    plt.close(fig)

    return line_detected_img