try:
    import face_recognition
    FACE_REC_AVAILABLE = True
except ImportError:
    print("Warning: face_recognition not found. Falling back to basic OpenCV matching.")
    FACE_REC_AVAILABLE = False

import cv2
import os
import numpy as np

# Directory for storing database images
DATABASE_DIR = "database"

def get_face_encodings(image_path):
    """
    Returns the face encoding for the first face found in the image.
    If face_recognition is unavailable, returns a basic OpenCV histogram as a fallback.
    """
    if not FACE_REC_AVAILABLE:
        # Fallback: Simple color histogram matching (very basic, but works as a dummy)
        try:
            img = cv2.imread(image_path)
            if img is None: return None
            # Resize for consistency
            img = cv2.resize(img, (128, 128))
            # Get color histogram as encoding
            hist = cv2.calcHist([img], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
            return cv2.normalize(hist, hist).flatten()
        except Exception as e:
            print(f"Error in fallback encoding for {image_path}: {str(e)}")
            return None

    try:
        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)
        if encodings:
            return encodings[0]
        return None
    except Exception as e:
        print(f"Error encoding face in {image_path}: {str(e)}")
        return None

def find_matches(generated_image_path, threshold=0.6):
    """
    Compares the generated image with images in the database directory.
    """
    # 1. Encode the generated image
    gen_encoding = get_face_encodings(generated_image_path)
    if gen_encoding is None:
        print("No face detected in the generated image.")
        return False, []

    # 2. Iterate through database images
    db_images = [f for f in os.listdir(DATABASE_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    results = []

    for filename in db_images:
        db_image_path = os.path.join(DATABASE_DIR, filename)
        db_encoding = get_face_encodings(db_image_path)
        
        if db_encoding is not None:
            if FACE_REC_AVAILABLE:
                # Proper face recognition comparison
                distance = face_recognition.face_distance([db_encoding], gen_encoding)[0]
                similarity_score = round(1.0 - distance, 2)
            else:
                # Fallback: Correlation between histograms
                # Higher correlation = more similar
                correlation = cv2.compareHist(db_encoding, gen_encoding, cv2.HISTCMP_CORREL)
                similarity_score = round(correlation, 2)
                # In correlation, 1.0 is a match, let's map it to something comparable
                distance = 1.0 - correlation

            results.append({
                'filename': filename,
                'score': similarity_score,
                'distance': distance
            })

    # 3. Determine match found
    match_found = any(res['distance'] <= threshold for res in results)
    
    # 4. Sort and get top 3
    results.sort(key=lambda x: x['score'], reverse=True)
    top_matches = results[:3]

    return match_found, top_matches

if __name__ == "__main__":
    # Test matching if run directly
    # Assumes you have images in database/ and a generated image in generated/
    pass
