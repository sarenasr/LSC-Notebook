import cv2
import mediapipe as mp
import numpy as np
import os
from datetime import datetime

# --- CONFIG ---
# Base directories relative to the script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEOS_BASE = os.path.join(SCRIPT_DIR, 'Videos')
LANDMARKS_BASE = os.path.join(SCRIPT_DIR, 'Landmarks')

# --- MediaPipe Setup ---
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Extract unique landmark indices from FACEMESH_CONTOURS
FACE_LANDMARK_INDICES = sorted(set([idx for connection in mp_holistic.FACEMESH_CONTOURS for idx in connection]))
NUM_FACE_LANDMARKS = len(FACE_LANDMARK_INDICES)

# --- Video Standardization Settings ---
TARGET_FPS = 30  # Target fps for standardization (adjust as needed)
TARGET_WIDTH = 640  # Target width for video processing (set to None to keep original)
TARGET_HEIGHT = 480  # Target height for video processing (set to None to keep original)

# --- Helper to flatten landmarks ---
def flatten_landmarks(landmarks):
    if landmarks is None:
        return np.zeros(33*4)  # 33 pose landmarks, 4 values each (x, y, z, visibility)
    return np.array([[lm.x, lm.y, lm.z, lm.visibility] for lm in landmarks]).flatten()

def flatten_hand_landmarks(landmarks):
    if landmarks is None:
        return np.zeros(21*3)  # 21 hand landmarks, 3 values each (x, y, z)
    return np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()

def flatten_face_landmarks(landmarks):
    """Extract only the face landmarks used in FACEMESH_CONTOURS"""
    if landmarks is None:
        return np.zeros(NUM_FACE_LANDMARKS * 3)  # Only contour landmarks, 3 values each (x, y, z)
    # Extract only the specific landmarks used in contours
    return np.array([[landmarks[idx].x, landmarks[idx].y, landmarks[idx].z] 
                     for idx in FACE_LANDMARK_INDICES]).flatten()

def draw_landmarks_on_image(rgb_image, results):
    """
    Draw all landmarks (pose, face, hands) on the image with proper styling.
    Returns uint8 RGB.
    """
    img = np.copy(rgb_image)
    
    # Draw pose landmarks
    mp_drawing.draw_landmarks(
        img, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
        landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())
    
    # Draw face mesh with contours
    mp_drawing.draw_landmarks(
        img, results.face_landmarks, mp_holistic.FACEMESH_CONTOURS,
        landmark_drawing_spec=None,
        connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_contours_style())
    
    # Draw left hand landmarks
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            img, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style())
    
    # Draw right hand landmarks
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            img, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style())
    
    return img

# --- Batch Processing ---
def process_video(video_path, save_dir):
    basename = os.path.splitext(os.path.basename(video_path))[0]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    # Output file pattern: <basename>_landmarks_*.npy
    output_pattern = f'{basename}_landmarks_'
    # Check if any output file for this video already exists
    already_exists = any(f.startswith(output_pattern) and f.endswith('.npy') for f in os.listdir(save_dir))
    if already_exists:
        print(f'Skipping {video_path} (already processed)')
        return 'skipped', None

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f'Error opening video file: {video_path}')
        return 'error', f'Error opening video file'

    # Get video properties for standardization
    original_fps = cap.get(cv2.CAP_PROP_FPS)
    original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f'  Video info: {original_width}x{original_height} @ {original_fps:.2f} fps, {total_frames} frames')
    
    # Calculate frame sampling rate for fps standardization
    frame_sample_rate = max(1, int(round(original_fps / TARGET_FPS))) if original_fps > 0 else 1
    
    output_file = os.path.join(save_dir, f'{basename}_landmarks_{timestamp}.npy')
    all_landmarks = []
    frame_idx = 0
    
    with mp_holistic.Holistic(
        static_image_mode=False, 
        model_complexity=1,  # 0=lite, 1=full, 2=heavy
        smooth_landmarks=True,
        enable_segmentation=False,
        smooth_segmentation=False,
        refine_face_landmarks=True,  # Enable detailed face landmarks
        min_detection_confidence=0.5, 
        min_tracking_confidence=0.5
    ) as holistic:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Standardize fps by sampling frames
            if frame_idx % frame_sample_rate != 0:
                frame_idx += 1
                continue
            
            # Resize frame if TARGET_WIDTH and TARGET_HEIGHT are set
            if TARGET_WIDTH is not None and TARGET_HEIGHT is not None:
                if original_width != TARGET_WIDTH or original_height != TARGET_HEIGHT:
                    frame = cv2.resize(frame, (TARGET_WIDTH, TARGET_HEIGHT), interpolation=cv2.INTER_LINEAR)
            
            # Convert to RGB for MediaPipe
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = holistic.process(image)
            
            # Extract all landmarks including face
            pose = flatten_landmarks(results.pose_landmarks.landmark if results.pose_landmarks else None)
            face = flatten_face_landmarks(results.face_landmarks.landmark if results.face_landmarks else None)
            left_hand = flatten_hand_landmarks(results.left_hand_landmarks.landmark if results.left_hand_landmarks else None)
            right_hand = flatten_hand_landmarks(results.right_hand_landmarks.landmark if results.right_hand_landmarks else None)
            
            # Concatenate all landmarks: pose (132) + face (NUM_FACE_LANDMARKS*3) + left_hand (63) + right_hand (63)
            frame_landmarks = np.concatenate([pose, face, left_hand, right_hand])
            all_landmarks.append(frame_landmarks)
            
            # Draw landmarks on image for visualization
            annotated_rgb = draw_landmarks_on_image(image, results)
            annotated_bgr = cv2.cvtColor(annotated_rgb, cv2.COLOR_RGB2BGR)
            
            # Optionally, comment out the next lines to disable video display
            #cv2.imshow('Sign Language Landmark Extraction', annotated_bgr) #Display
            #if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit #Display
            #    break #Display
            
            frame_idx += 1
            
    cap.release()
    cv2.destroyAllWindows() #Display
    
    all_landmarks = np.array(all_landmarks)
    np.save(output_file, all_landmarks)
    print(f'  Landmarks saved to {output_file}')
    print(f'  Extracted {len(all_landmarks)} frames (standardized from {total_frames} at {frame_sample_rate}x sampling)')
    return 'processed', None


def main():
    if not os.path.exists(VIDEOS_BASE):
        print(f'Videos base directory not found: {VIDEOS_BASE}')
        return
    
    # Get all sign directories (subdirectories in Videos/)
    sign_dirs = [d for d in os.listdir(VIDEOS_BASE) if os.path.isdir(os.path.join(VIDEOS_BASE, d))]
    
    if not sign_dirs:
        print(f'No sign subdirectories found in {VIDEOS_BASE}')
        return
    
    print(f'Found {len(sign_dirs)} sign directories: {", ".join(sign_dirs)}\n')
    
    total_processed = 0
    total_skipped = 0
    errors = []
    
    for sign_name in sign_dirs:
        sign_video_dir = os.path.join(VIDEOS_BASE, sign_name)
        sign_landmark_dir = os.path.join(LANDMARKS_BASE, sign_name)
        os.makedirs(sign_landmark_dir, exist_ok=True)
        
        video_files = [f for f in os.listdir(sign_video_dir) if f.lower().endswith(('.mp4', '.m4v', '.avi', '.mov'))]
        
        if not video_files:
            print(f'No videos found in {sign_video_dir}')
            continue
        
        print(f'--- Processing sign: {sign_name} ({len(video_files)} videos) ---')
        
        for video_file in video_files:
            video_path = os.path.join(sign_video_dir, video_file)
            print(f'Processing {video_file}...')
            status, err = process_video(video_path, sign_landmark_dir)
            if status == 'processed':
                total_processed += 1
            elif status == 'skipped':
                total_skipped += 1
            elif status == 'error':
                errors.append({'sign': sign_name, 'video': video_file, 'desc': err})
        
        print()  # Empty line between signs
    
    print("--- SUMMARY ---")
    print(f"Total videos processed: {total_processed}")
    print(f"Total videos skipped (already processed): {total_skipped}")
    print(f"Total errors: {len(errors)}")
    if errors:
        print("Errors:")
        for err in errors:
            print(f"  [Sign: {err['sign']}] Video: {err['video']} - {err['desc']}")

if __name__ == '__main__':
    main() 