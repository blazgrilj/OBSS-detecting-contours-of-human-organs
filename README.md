# Detecting Contours of Human Organs in CT Images using the Canny Edge Detector

This project evaluates the **Canny edge detection algorithm** for detecting contours of human organs in CT images. We compare a custom implementation with OpenCV’s `cv2.Canny` method, using metrics such as Precision, Recall, F1 Score, and IoU. Results demonstrate strong performance, particularly in Recall and F1 Score, and suggest potential improvements with threshold adjustments and preprocessing.

---

## 📚 Overview

The pipeline for custom Canny edge detection consists of the following steps:

1. **Gaussian Smoothing**

   * Kernel size selected dynamically based on image dimensions.
   * Reduces noise to preserve meaningful edges.

2. **Gradient Computation**

   * Sobel filters applied to compute horizontal and vertical gradients.
   * Gradient magnitude and direction calculated.

3. **Non-Maximum Suppression**

   * Thins edges by retaining only local maxima along the gradient direction.

4. **Threshold Selection (Otsu’s Method)**

   * High threshold set automatically; low threshold = 0.5 × high threshold.

5. **Hysteresis Thresholding**

   * Classifies edges into strong, weak, and non-edges.

6. **Edge Linking (8-connectivity)**

   * Connects weak edges to strong edges for continuous contours.

---

## ⚙️ Methodology

* **Dataset**: 50 CT images from the [CTMRI DB](https://lbcsi.fri.uni-lj.si/#).
* **Comparison**:

  * Custom implementation vs. OpenCV’s `cv2.Canny`.
* **Evaluation Metrics**: Precision, Recall, F1 Score, and Intersection over Union (IoU).

---

## 📊 Results

### Custom Canny Edge Detection Performance

| Metric    | Value [%] |
| --------- | --------- |
| Precision | 85.6      |
| Recall    | 88.9      |
| F1 Score  | 87.2      |
| IoU       | 78.6      |

* High Recall indicates strong ability to detect true edges.
* Slightly lower Precision shows presence of false positives.

---

## 🔎 Discussion

* **Strengths**:

  * High Recall (88.9%) and F1 Score (87.2%) demonstrate effectiveness in detecting organ boundaries.
  * Edges closely follow anatomical structures in CT images (brain, lungs, liver).

* **Limitations**:

  * Precision impacted by false positives due to threshold sensitivity.
  * Dataset image quality contributed to noisy or unclear edges.

* **Comparison with OpenCV Canny**:

  * Results were similar overall.
  * Differences mainly due to threshold tuning and preprocessing.

* **Future Improvements**:

  * Refined thresholding strategy.
  * Enhanced preprocessing for noise and contrast.
  * Adaptive parameter selection based on image characteristics.

---

## 🏆 Conclusion

The custom Canny edge detector successfully delineates organ contours in CT images, with performance comparable to OpenCV’s implementation. With further refinements in thresholding and preprocessing, the method has strong potential for medical image analysis tasks.

---

## 📂 References

1. CTMRI DB. [Online]. Available: [https://lbcsi.fri.uni-lj.si/#](https://lbcsi.fri.uni-lj.si/#)
2. OpenCV Canny Edge Detector. [Online]. Available: [https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html](https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html)

---

## 👤 Author

* **Blaž Grilj**
* OBSS 2024/25, Faculty of Computer and Information Science, University of Ljubljana
* 📧 [bg8634@student.uni-lj.si](mailto:bg8634@student.uni-lj.si)

---
