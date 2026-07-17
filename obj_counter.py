import cv2
import numpy as np

def count_objects(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not load image.")
        return
    
    img = cv2.resize(img, (800, 600))
    output = img.copy()

    # 1. Grayscale & Blur
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (9, 9), 0)

    # 2. Local Adaptive Thresholding
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY_INV, 51, 7
    )

    # 3. Morphological Operations
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=1)

    # 4. Find Contours with Hierarchy
    contours, hierarchy = cv2.findContours(cleaned.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    raw_boxes = []
    
    if hierarchy is not None:
        hierarchy = hierarchy[0]
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            
            if area < 350: 
                continue
                
            x, y, w, h = cv2.boundingRect(contour)
            if w > 750 or h > 550:
                continue

            # Skip child contours (labels inside bottles)
            parent_idx = hierarchy[i][3]
            if parent_idx != -1 and cv2.contourArea(contours[parent_idx]) > 350:
                continue

            raw_boxes.append([x, y, w, h])

    # 5. Overlap / Shadow Filter (Keeps only unique bounding boxes)
    final_boxes = []
    # Sort boxes by area (largest first) so we always prioritize the main object over its shadow
    raw_boxes = sorted(raw_boxes, key=lambda b: b[2] * b[3], reverse=True)

    for box in raw_boxes:
        x1, y1, w1, h1 = box
        keep = True
        
        for f_box in final_boxes:
            x2, y2, w2, h2 = f_box
            
            # Find the overlapping region
            int_x1 = max(x1, x2)
            int_y1 = max(y1, y2)
            int_x2 = min(x1 + w1, x2 + w2)
            int_y2 = min(y1 + h1, y2 + h2)
            
            int_w = max(0, int_x2 - int_x1)
            int_h = max(0, int_y2 - int_y1)
            intersection = int_w * int_h
            
            # Calculate how much of the smaller box is overlapping
            box_area = w1 * h1
            if box_area > 0 and (intersection / box_area) > 0.40:
                keep = False  # Overlaps by more than 40% with an existing large box; drop it!
                break
                
        if keep:
            final_boxes.append(box)

    # 6. Draw the cleaned-up boxes
    object_count = 0
    for box in final_boxes:
        x, y, w, h = box
        object_count += 1
        cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(output, f"#{object_count}", (x, y - 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Optimized Binary Mask", cleaned)
    cv2.imshow("Final Unique Count", output)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    count_objects("obs2.jpeg")
