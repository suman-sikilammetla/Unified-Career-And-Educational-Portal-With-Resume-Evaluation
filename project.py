import torch
import cv2
import numpy as np
from ultralytics import YOLO

# Load YOLOv8 model for object detection
model = YOLO("yolov8n.pt")  # YOLOv8 Nano (Fast & lightweight)

# Load MiDaS model for depth estimation
midas = torch.hub.load("intel-isl/MiDaS", "MiDaS_small")
midas.eval()
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
midas.to(device)

# Load MiDaS transformation
transform = torch.hub.load("intel-isl/MiDaS", "transforms").small_transform

# Open video source (0 = webcam, or provide video file path)
cap = cv2.VideoCapture(0)  # Change to "video.mp4" if using a file

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Resize frame for consistency
    frame = cv2.resize(frame, (640, 480))

    # Convert BGR to RGB for MiDaS
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Convert frame to tensor and apply transformation
    input_tensor = transform(rgb_frame)  # Shape: (3, H, W)

    # Ensure the correct shape for MiDaS (batch, channels, height, width)
    input_tensor = input_tensor.unsqueeze(0).to(device)  # Shape: (1, 3, H, W)

    # Perform object detection with YOLOv8
    results = model(frame)

    # Estimate depth
    with torch.no_grad():
        depth_map = midas(input_tensor).squeeze(0).cpu().numpy()

    # Normalize depth map for visualization
    depth_map = cv2.normalize(depth_map, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    # Convert grayscale depth map to colormap for better visualization
    depth_colormap = cv2.applyColorMap(depth_map, cv2.COLORMAP_MAGMA)

    # Draw detected objects with depth-based color coding
    for result in results:
        for obj in result.boxes.data:
            x1, y1, x2, y2, conf, cls = obj.tolist()
            label = model.names[int(cls)]

            # Get depth value of the detected object
            depth_value = np.mean(depth_map[int(y1):int(y2), int(x1):int(x2)])

            # Set color based on depth value
            if depth_value < 50:
                color = (0, 0, 255)  # Red - Danger
                print(f"⚠️ ALERT: {label} too close!")
            elif depth_value < 100:
                color = (0, 255, 255)  # Yellow - Caution
            else:
                color = (0, 255, 0)  # Green - Safe

            # Draw bounding box with color
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
            cv2.putText(frame, f"{label} {int(depth_value)}", (int(x1), int(y1)-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # Combine original frame with depth visualization
    combined_display = np.hstack((frame, depth_colormap))

    # Show the processed frame
    cv2.imshow("Vehicle Surrounding Detection", combined_display)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
