import cv2
import mediapipe as mp
import numpy as np
from queue import Queue
import threading
import math
import tomllib
from .models import FaceMotionData
from scipy.spatial.transform import Rotation
from concurrent.futures import ThreadPoolExecutor
from .metrics.ipc_client import IPCClient

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

class Facelooker:
    def __init__(self, camera_index: int | str = 0, collect_stats=False, config_path=None, show_window=False, send_metrics=False):
        self.camera_index = camera_index
        self.queue: Queue[FaceMotionData] = Queue(maxsize=100)  # Limit queue size
        self.running = False
        self.thread = None
        self.show_window = show_window
        self.send_metrics = send_metrics

        self.face_landmarker_options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='data/face_landmarker.task'),
            running_mode=VisionRunningMode.VIDEO,
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=True,
            num_faces=1,
        )
        self.face_landmarker = FaceLandmarker.create_from_options(self.face_landmarker_options)

        self.pose_landmarker_options = PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='data/pose_landmarker_lite.task'),
            running_mode=VisionRunningMode.VIDEO,
            output_segmentation_masks=True,
            num_poses=1,
        )
        self.pose_landmarker = PoseLandmarker.create_from_options(self.pose_landmarker_options)

        # Load configuration
        self.config = self._load_config(config_path)

        # Collect stats for tuning
        self.collect_stats = collect_stats
        if self.collect_stats:
            self.stats = {
                'ear_left': [], 'ear_right': [], 'mar': [],
                'yaw': [], 'pitch': [], 'roll': []
            }

    def _load_config(self, config_path):
        # Default configuration
        default_config = {
            'thresholds': {
                'eye_blink_threshold': 0.5,
                'smile_threshold': 0.7,
                'left_yaw_threshold': 9.0,
                'right_yaw_threshold': 9.0,
                'upside_pitch_threshold': 5.0,
                'downside_pitch_threshold': 5.0,
            },
            'angles': {
                'left_yaw_angle': 27.0,
                'right_yaw_angle': 27.0,
                'up_pitch_angle': 2.0,
                'down_pitch_angle': 2.0,
            },
            'custom_events': {},
        }

        if config_path:
            try:
                with open(config_path, 'rb') as f:
                    loaded_config = tomllib.load(f)
                # Merge with defaults
                for section, values in loaded_config.items():
                    if section in default_config:
                        default_config[section].update(values)
                    else:
                        default_config[section] = values
            except FileNotFoundError:
                print(f"Config file {config_path} not found, using defaults.")
            except Exception as e:
                print(f"Error loading config: {e}, using defaults.")

        print(default_config)

        return default_config

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._capture)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=3.0)

    def get_data(self):
        if not self.queue.empty():
            return self.queue.get()
        return None

    def print_stats(self):
        if not self.collect_stats or not self.stats:
            print("Stats not collected.")
            return
        for key, values in self.stats.items():
            if values:
                print(f"{key}: min={min(values):.3f}, max={max(values):.3f}, avg={sum(values)/len(values):.3f}, count={len(values)}")
            else:
                print(f"{key}: no data")

    def _capture(self):
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            print("Cannot open camera")
            return

        while self.running:
            ret, frame = cap.read()
            if not ret:
                continue

            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            # Process frame
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            timestamp = int(cap.get(cv2.CAP_PROP_POS_MSEC))

            with ThreadPoolExecutor(max_workers=2) as executor:
                face_result_list = []
                pose_result_list = []

                # Define functions for parallel execution
                def detect_face(face_results):
                    face_results = self.face_landmarker.detect_for_video(mp_image, timestamp)
                    return face_results

                def detect_pose(pose_results):
                    pose_results = self.pose_landmarker.detect_for_video(mp_image, timestamp)
                    return pose_results
                
                face_future = executor.submit(detect_face, face_result_list)
                pose_future = executor.submit(detect_pose, pose_result_list)

                face_results = face_future.result()
                pose_results = pose_future.result()

                if face_results and pose_results and face_results.face_blendshapes and pose_results.pose_landmarks:
                    with ThreadPoolExecutor(max_workers=2) as executor:
                        face_blendshapes = face_results.face_blendshapes[0]
                        facial_transformation_matrix = face_results.facial_transformation_matrixes[0]

                        # Detect movements and position
                        detect_face_motions_future = executor.submit(self._detect_face_motions, face_blendshapes)
                        detect_face_pose_future = executor.submit(self._detect_face_pose, facial_transformation_matrix)

                        movements, metadata = detect_face_motions_future.result()
                        position = detect_face_pose_future.result()

                        motion_data = FaceMotionData(position=position or "unknown", motions=list(movements), metadata=metadata)
                        self.queue.put(motion_data)

            # Show window with landmarks if enabled
            if self.show_window:
                # Draw landmarks manually on the frame
                if face_results and face_results.face_landmarks:
                    for landmark in face_results.face_landmarks[0]:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

                if pose_results and pose_results.pose_landmarks:
                    for landmark in pose_results.pose_landmarks[0]:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 1, (255, 0, 0), -1)

                cv2.imshow('Facelooker', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    self.running = False

        cap.release()
        cv2.destroyAllWindows()

    def _detect_face_motions(self, face_blendshapes):
        movements: set = set({})
        metadata: dict = {"precision": {}}

        if face_blendshapes is not None:
            # Get the smile blendshape score
            for category in face_blendshapes:
                if category.category_name in ['mouthSmileLeft', 'mouthSmileRight']:
                    # print(f"smile score: {category.score}")
                    if category.score is not None:
                        metadata['precision']['smile'] = category.score

                        if category.score > self.config["thresholds"]["smile_threshold"]:
                            movements.add('smile')

                elif category.category_name in ['eyeBlinkLeft', 'eyeBlinkRight']:
                    # print(f"blink score: {category.score}")
                    if category.score is not None:
                        metadata['precision']['blink'] = category.score

                        if category.score > self.config["thresholds"]["eye_blink_threshold"]:
                            movements.add('blink')
        
        return movements, metadata
    
    def _detect_face_pose(self, facial_transformation_matrix):
        """
        Detect face pose based on rotation matrix.
        Returns: "straight", directional ("left", "right", "up", "down"), or compound ("left_up", etc.)
        """
        rotation_matrix = Rotation.from_matrix(facial_transformation_matrix[:3, :3])
        euler_angles = rotation_matrix.as_euler('xyz', degrees=True)
        _, yaw, pitch = euler_angles

        if self.send_metrics: IPCClient.send_update(yaw=yaw, pitch=pitch)
        
        # Extract angle thresholds
        left_yaw_threshold = -self.config["angles"]["left_yaw_angle"]
        right_yaw_threshold = self.config["angles"]["right_yaw_angle"]
        up_pitch_threshold = self.config["angles"]["up_pitch_angle"]
        down_pitch_threshold = -self.config["angles"]["down_pitch_angle"]
        
        # Determine horizontal position (yaw)
        if yaw <= left_yaw_threshold:
            h_position = "left"
        elif yaw >= right_yaw_threshold:
            h_position = "right"
        else:
            h_position = None
        
        # Determine vertical position (pitch)
        if pitch >= up_pitch_threshold:
            v_position = "up"
        elif pitch <= down_pitch_threshold:
            v_position = "down"
        else:
            v_position = None

        if self.send_metrics: IPCClient.send_update(face_pose=f"h({h_position or "unknown"}) v({v_position or "unknown"})")
        
        # Combine positions intelligently
        if h_position is None and v_position is None:
            return "straight"
        elif h_position is None:
            return v_position
        elif v_position is None:
            return h_position
        else:
            return f"{h_position}_{v_position}"

    def _eye_aspect_ratio(self, eye_points):
        # Calculate eye aspect ratio
        A = np.linalg.norm(np.array([eye_points[1].x, eye_points[1].y]) - np.array([eye_points[5].x, eye_points[5].y]))
        B = np.linalg.norm(np.array([eye_points[2].x, eye_points[2].y]) - np.array([eye_points[4].x, eye_points[4].y]))
        C = np.linalg.norm(np.array([eye_points[0].x, eye_points[0].y]) - np.array([eye_points[3].x, eye_points[3].y]))
        ear = (A + B) / (2.0 * C)
        return ear

    def _mouth_aspect_ratio(self, mouth_points):
        # Mouth aspect ratio: height / width
        # mouth_points: [left_corner, right_corner, upper_lip, lower_lip]
        height = np.linalg.norm(np.array([mouth_points[2].x, mouth_points[2].y]) - np.array([mouth_points[3].x, mouth_points[3].y]))
        width = np.linalg.norm(np.array([mouth_points[0].x, mouth_points[0].y]) - np.array([mouth_points[1].x, mouth_points[1].y]))
        mar = height / width if width != 0 else 0
        return mar

    def _rotation_matrix_to_euler_angles(self, R):
        # Calculate Euler angles from rotation matrix
        sy = math.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
        singular = sy < 1e-6
        if not singular:
            x = math.atan2(R[2, 1], R[2, 2])
            y = math.atan2(-R[2, 0], sy)
            z = math.atan2(R[1, 0], R[0, 0])
        else:
            x = math.atan2(-R[1, 2], R[1, 1])
            y = math.atan2(-R[2, 0], sy)
            z = 0
        return np.array([x, y, z]) * 180 / math.pi  # Convert to degrees
        # Calculate Euler angles from rotation matrix
        # sy = math.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
        # singular = sy < 1e-6
        # if not singular:
        #     x = math.atan2(R[2, 1], R[2, 2])
        #     y = math.atan2(-R[2, 0], sy)
        #     z = math.atan2(R[1, 0], R[0, 0])
        # else:
        #     x = math.atan2(-R[1, 2], R[1, 1])
        #     y = math.atan2(-R[2, 0], sy)
        #     z = 0
        # return np.array([x, y, z]) * 180 / math.pi  # Convert to degrees