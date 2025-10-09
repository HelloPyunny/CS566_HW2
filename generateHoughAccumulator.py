import numpy as np
from tqdm import tqdm


def generate_hough_accumulator(img, theta_num_bins, rho_num_bins):
    """
    Generate a Hough accumulator array for an edge image.

    Parameters
    ----------
    img : ndarray (H, W)
        Edge image (nonzero pixels are treated as edges).
    theta_num_bins : int
        Number of bins for theta.
    rho_num_bins : int
        Number of bins for rho.

    Returns
    -------
    hough_img : ndarray (rho_num_bins, theta_num_bins)
        Hough accumulator normalized to 0-255.
    """

    # ---------------------------
    # START ADDING YOUR CODE HERE
    # ---------------------------

    # Get image dimensions
    H, W = img.shape
    
    # Initialize accumulator
    hough_img = np.zeros((rho_num_bins, theta_num_bins), dtype=np.float64)
    
    # Define parameter ranges
    # theta: 0 to π (0 to 180 degrees)
    theta_max = np.pi
    theta_min = 0
    theta_range = theta_max - theta_min
    
    # rho: -max_rho to max_rho (diagonal distance)
    max_rho = np.sqrt(H**2 + W**2)
    rho_min = -max_rho
    rho_max = max_rho
    rho_range = rho_max - rho_min
    
    # Find edge pixels
    row_idxs, col_idxs = np.nonzero(img)
    
    # For each edge pixel, vote for all possible lines passing through it
    for y, x in zip(row_idxs, col_idxs):
        # For each theta bin
        for theta_idx in range(theta_num_bins):
            # Calculate theta value
            theta = theta_min + (theta_idx + 0.5) * theta_range / theta_num_bins
            
            # Calculate rho using the line equation: x*sin(theta) - y*cos(theta) + rho = 0
            rho = y * np.cos(theta) - x * np.sin(theta)
            
            # Map rho to bin index
            rho_idx = int((rho - rho_min) * rho_num_bins / rho_range)
            
            # Check if rho is within valid range
            if 0 <= rho_idx < rho_num_bins:
                hough_img[rho_idx, theta_idx] += 1
    
    # Normalize to 0-255 range
    if np.max(hough_img) > 0:
        hough_img = (hough_img / np.max(hough_img)) * 255

    # ---------------------------
    # END YOUR CODE HERE
    # ---------------------------

    return hough_img