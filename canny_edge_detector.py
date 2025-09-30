import numpy as np
from PIL import Image, ImageOps
import matplotlib.pyplot as plt
import sys

def gaussian_kernel(size, sigma):
    """
    Generate a Gaussian kernel.
    size: The size of the kernel (must be odd).
    sigma: Standard deviation of the Gaussian.
    """
    kernel = np.zeros((size, size), dtype=np.float64)
    center = size // 2
    for x in range(size):
        for y in range(size):
            x_dist = (x - center) ** 2
            y_dist = (y - center) ** 2
            kernel[x, y] = np.exp(-(x_dist + y_dist) / (2 * sigma**2))
    kernel /= kernel.sum()  # Normalize the kernel
    return kernel

def calculate_kernel_size_from_image(kernel_size):
    if kernel_size % 2 == 0:  # Make sure it's odd
        kernel_size += 1
    return kernel_size

def gaussian_filter(image):
    """
    Apply Gaussian filter to an image.
    image: 2D numpy array representing the image.
    """
    height, width = image.shape
    sigma = int(min(height, width) * 0.005)
    kernel_size = calculate_kernel_size_from_image(sigma * 6 + 1)
    kernel = gaussian_kernel(kernel_size, sigma)
    offset = kernel_size // 2

    smoothed_image = np.zeros_like(image, dtype=np.float64)

    # Convolution with Gaussian kernel
    for i in range(offset, height - offset):
        for j in range(offset, width - offset):
            region = image[i-offset:i+offset+1, j-offset:j+offset+1]
            smoothed_image[i, j] = np.sum(region * kernel)

    # Clip values to valid range
    smoothed_image = np.clip(smoothed_image, 0, 255).astype(np.uint8)
    return smoothed_image



def compute_gradient(image):
    Kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    Ky = np.array([[1, 2, 1], [0, 0, 0], [-1, -2, -1]])

    height, width = image.shape
    gradient_x = np.zeros_like(image, dtype=np.float32)
    gradient_y = np.zeros_like(image, dtype=np.float32)

    for i in range(1, height - 1):
        for j in range(1, width - 1):
            gradient_x[i, j] = np.sum(Kx * image[i-1:i+2, j-1:j+2])
            gradient_y[i, j] = np.sum(Ky * image[i-1:i+2, j-1:j+2])

    magnitude = np.sqrt(gradient_x**2 + gradient_y**2)
    magnitude = (magnitude / np.max(magnitude)) * 255  # Normalize to 0-255
    angle = np.arctan2(gradient_y, gradient_x) * (180 / np.pi)
    angle[angle < 0] += 180

    return magnitude, angle


def non_maximum_suppression(magnitude, angle):
    height, width = magnitude.shape
    suppressed_image = np.zeros_like(magnitude, dtype=np.float32)

    angle = angle % 180
    for i in range(1, height - 1):
        for j in range(1, width - 1):
            q = r = 255
            if (0 <= angle[i, j] < 22.5) or (157.5 <= angle[i, j] <= 180):
                q = magnitude[i, j + 1]
                r = magnitude[i, j - 1]
            elif 22.5 <= angle[i, j] < 67.5:
                q = magnitude[i + 1, j - 1]
                r = magnitude[i - 1, j + 1]
            elif 67.5 <= angle[i, j] < 112.5:
                q = magnitude[i + 1, j]
                r = magnitude[i - 1, j]
            elif 112.5 <= angle[i, j] < 157.5:
                q = magnitude[i - 1, j - 1]
                r = magnitude[i + 1, j + 1]

            if (magnitude[i, j] >= q) and (magnitude[i, j] >= r):
                suppressed_image[i, j] = magnitude[i, j]
            else:
                suppressed_image[i, j] = 0

    return suppressed_image


def hysteresis_thresholding(image, low_threshold, high_threshold):
    strong = 255
    weak = 128
    output = np.zeros_like(image, dtype=np.uint8)

    strong_i, strong_j = np.where(image >= high_threshold)
    weak_i, weak_j = np.where((image <= high_threshold) & (image >= low_threshold))

    output[strong_i, strong_j] = strong
    output[weak_i, weak_j] = weak

    return output


def edge_linking(image):
    height, width = image.shape
    strong = 255
    weak = 128

    for i in range(1, height - 1):
        for j in range(1, width - 1):
            if image[i, j] == weak:
                if strong in image[i-1:i+2, j-1:j+2]:
                    image[i, j] = strong
                else:
                    image[i, j] = 0

    return image


def calculate_thresholds(magnitude):
    # Flatten the image to 1D for thresholding
    pixel_values = magnitude.flatten()

    # Compute Otsu's threshold
    hist, bin_edges = np.histogram(pixel_values, bins=256, range=(0, 255))
    total_pixels = len(pixel_values)
    sum_total = np.sum(bin_edges[:-1] * hist)

    sum_foreground = 0
    weight_background = 0
    max_variance = 0
    threshold = 0

    for i in range(256):
        weight_background += hist[i]
        if weight_background == 0:
            continue

        weight_foreground = total_pixels - weight_background
        if weight_foreground == 0:
            break

        sum_foreground += bin_edges[i] * hist[i]
        mean_background = sum_foreground / weight_background
        mean_foreground = (sum_total - sum_foreground) / weight_foreground

        between_class_variance = (
            weight_background
            * weight_foreground
            * (mean_background - mean_foreground) ** 2
        )

        if between_class_variance > max_variance:
            max_variance = between_class_variance
            threshold = bin_edges[i]

    # High threshold: Otsu's result
    high_thresh = threshold
    # Low threshold: Scale the high threshold
    low_thresh = 0.5 * high_thresh

    return low_thresh, high_thresh



def process_image(image_path):
    img = Image.open(image_path)
    img_gray = ImageOps.grayscale(img)
    img_array = np.array(img_gray)
    # 1. step: Apply Gaussian filter to smooth the image
    smoothed_image = gaussian_filter(img_array)

    # 2. step: Compute gradient magnitude and angle
    gradient_magnitude, gradient_angle = compute_gradient(smoothed_image)

    # 3. step: Apply non-maximum suppression
    thinned_edges = non_maximum_suppression(gradient_magnitude, gradient_angle)

    # calcualte thresholds
    low_threshold, high_threshold = calculate_thresholds(thinned_edges)
    
    # 4. step: Apply hysteresis thresholding
    thresholded_edges = hysteresis_thresholding(thinned_edges, low_threshold, high_threshold)

    # 5. step: Edge linking by hysteresis
    final_edges = edge_linking(thresholded_edges)

    plt.figure(figsize=(10, 5))

    # First subplot - Original Image
    plt.subplot(1, 3, 1)
    plt.imshow(smoothed_image, cmap='gray')
    plt.title('Original Image')

    # Second subplot - Non-Maximum Suppression
    plt.subplot(1, 3, 2)
    plt.imshow(thinned_edges, cmap='gray')
    plt.title('Non-Maximum Suppression')


    # Third subplot - Final Edge-Linked Image
    plt.subplot(1, 3, 3)
    plt.imshow(final_edges, cmap='gray')
    plt.title('Final Edge-Linked Image')

    plt.show()
    

    return final_edges, low_threshold, high_threshold


process_image(sys.argv[1])