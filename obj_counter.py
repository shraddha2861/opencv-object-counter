"""

import cv2
import numpy as np

def count_objects(image_path):
    # 1. Load the image
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not load image. Check the path!")
        return
    
    # Resize for consistent processing (optional, but good for large images)
    img = cv2.resize(img, (800, 600))
    output = img.copy()

    # 2. Convert to Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 3. Apply Gaussian Blur to reduce noise
    # (11, 11) is the kernel size; higher numbers mean more blur
    blurred = cv2.GaussianBlur(gray, (15, 15), 0)

    # 4. Canny Edge Detection
    # 30 and 150 are the min and max thresholds for edge detection
    edged = cv2.Canny(blurred, 50, 150)

    # 5. Dilate the edges to close any gaps in the object outlines
    dilated = cv2.dilate(edged, (3, 3), iterations=2)

    # 6. Find Contours
    # RETR_EXTERNAL only finds the outermost boundaries (ignores holes inside objects)
    contours, _ = cv2.findContours(dilated.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 7. Loop over the contours and filter/draw them
    object_count = 0
    for contour in contours:
        # Filter out tiny specks of noise by checking the area of the contour
        if cv2.contourArea(contour) < 100:
            continue
        
        object_count += 1
        
        # Draw a green outline around the detected object
        cv2.drawContours(output, [contour], -1, (0, 255, 0), 2)
        
        # Optional: Compute the center of the object to draw a number on it
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
            cv2.putText(output, f"#{object_count}", (cX - 10, cY), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # 8. Display the results side-by-side or individually
    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Original Image", img)
    cv2.imshow("Edges (Canny)", dilated)
    cv2.imshow("Detected Objects", output)
    
    # Keep the windows open until a key is pressed
    cv2.waitKey(0)
    cv2.destroyAllWindows()

# Run the function (Replace with your actual image path)
if __name__ == "__main__":
    count_objects("shelf2.jpeg")

PART 2


import cv2
import numpy as np

def count_objects(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not load image.")
        return
    
    img = cv2.resize(img, (800, 600))
    output = img.copy()

    # 1. Convert to Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 2. Stronger blur to wash out the wood grain texture
    blurred = cv2.GaussianBlur(gray, (15, 15), 0)

    # 3. Use Thresholding instead of Canny to isolate solid objects from the background
    # This creates a solid binary image (black and white)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # 4. Clean up noise using Morphological Operations (closes gaps inside objects)
    kernel = np.ones((5, 5), np.uint8)
    dilated = cv2.dilate(thresh, kernel, iterations=1)
    eroded = cv2.erode(dilated, kernel, iterations=1)

    # 5. Find Contours
    contours, _ = cv2.findContours(eroded.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    object_count = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        
        # Filter 1: Ignore small noise specks
        if area < 400: 
            continue
            
        # Filter 2: Ignore long, thin streaks (like wood grain lines)
        x, y, w, h = cv2.boundingRect(contour)
        aspect_ratio = float(w) / h
        if aspect_ratio > 6 or aspect_ratio < 0.16:
            continue

        object_count += 1
        
        # Draw outlines and labels
        cv2.drawContours(output, [contour], -1, (0, 255, 0), 2)
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
            cv2.putText(output, f"#{object_count}", (cX - 10, cY), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Original Image", img)
    cv2.imshow("Threshold Cleaned", eroded)
    cv2.imshow("Detected Objects", output)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    count_objects("shelf2.jpeg")
    

PART 3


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
    blurred = cv2.GaussianBlur(gray, (13, 13), 0)

    # 2. Otsu's Thresholding (The one that successfully killed the wood grain)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # 3. Use a TALL vertical kernel to merge the top and bottom split halves of the pens/lipsticks
    vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 25))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, vertical_kernel)

    # 4. Use a horizontal kernel slightly to fix any side gaps
    horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    cleaned = cv2.morphologyEx(closed, cv2.MORPH_OPEN, horizontal_kernel)

    # 5. Find Contours
    contours, _ = cv2.findContours(cleaned.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    object_count = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        
        # Filter out minor noise bits
        if area < 350: 
            continue
            
        # Filter out massive background artifacts or extreme edges
        x, y, w, h = cv2.boundingRect(contour)
        if w > 350 or h > 550 or y < 5 or x < 5:
            continue

        object_count += 1
        
        # Draw results
        cv2.drawContours(output, [contour], -1, (0, 255, 0), 2)
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
            cv2.putText(output, f"#{object_count}", (cX - 10, cY), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Cleaned Threshold Map", cleaned)
    cv2.imshow("Final Count", output)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    count_objects("coins2.jpeg")
    

PART 4


import cv2
import numpy as np

def count_objects(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not load image.")
        return
    
    img = cv2.resize(img, (800, 600))
    output = img.copy()

    # 1. Grayscale & Moderate Blur
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (9, 9), 0)

    # 2. Local Adaptive Thresholding (Destroys shadows seamlessly)
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY_INV, 51, 7
    )

    # 3. Clean up microscopic background artifacts
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel, iterations=1)

    # 4. Find Contours
    contours, _ = cv2.findContours(cleaned.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    object_count = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        
        # FILTER 1: Ignore tiny specks of noise
        if area < 400: 
            continue
            
        # FILTER 2: Ignore massive background blocks (like the huge shadow corner)
        if area > 45000:
            continue
            
        # FILTER 3: Bounding Box check (Allows any shape, but rejects huge streaks)
        x, y, w, h = cv2.boundingRect(contour)
        
        # If a detected edge takes up almost the entire width or height of the image, 
        # it's a background shadow boundary, not an object.
        if w > 700 or h > 500:
            continue

        object_count += 1
        
        # Draw bounding boxes or contours (Let's draw a neat box for all shapes!)
        cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(output, f"#{object_count}", (x, y - 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Adaptive Locally Filtered Map", cleaned)
    cv2.imshow("Final Any-Shape Count", output)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    count_objects("obs2.jpeg")  # Replace with whichever image you want to test!
    
PART 5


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

    # 3. Use a slightly larger morphological close to bridge the currency note gap
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=1)

    # 4. Find Contours with HIERARCHY (RETR_TREE retrieves all structural relations)
    contours, hierarchy = cv2.findContours(cleaned.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    object_count = 0
    
    if hierarchy is not None:
        hierarchy = hierarchy[0] # Flatten hierarchy array
        
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            
            # FILTER 1: Ignore microscopic spots
            if area < 350: 
                continue
                
            # FILTER 2: Ignore massive edge cuts
            x, y, w, h = cv2.boundingRect(contour)
            if w > 750 or h > 550:
                continue

            # FILTER 3: HIERARCHY CHECK
            # hierarchy[i][3] returns the index of the parent contour. 
            # If it is not -1, it means this contour lives inside another contour (like a label inside a bottle).
            parent_idx = hierarchy[i][3]
            if parent_idx != -1:
                # Double-check if the parent contour itself is a valid size object. 
                # If the parent is valid, we skip this child to prevent double counting!
                if cv2.contourArea(contours[parent_idx]) > 350:
                    continue

            object_count += 1
            
            # Draw final clean bounding boxes
            cv2.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(output, f"#{object_count}", (x, y - 5), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    print(f"Total objects detected: {object_count}")
    
    cv2.imshow("Optimized Binary Mask", cleaned)
    cv2.imshow("Final Hierarchical Count", output)
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    count_objects("obs2.jpeg")
    """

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