from ultralytics import YOLO
import cv2
from pathlib import Path
import numpy as np

class ElephantDetector:
    def __init__(self, model_path='models/best.pt'):
        self.model = YOLO(model_path)
        print(f"✅ Модель загружена: {model_path}")
    
    def detect_image(self, image_path, conf_threshold=0.6, iou_threshold=0.4):
        """
        Детекция слонов на изображении
        
        Args:
            conf_threshold: Порог уверенности (0.5-0.9). Выше = меньше ложных срабатываний
            iou_threshold: Порог IoU для NMS (0.3-0.7). Ниже = больше bbox сохраняется
        """
        results = self.model(
            image_path, 
            conf=conf_threshold,
            iou=iou_threshold,
            verbose=False
        )
        result = results[0]
        
        # Количество слонов
        elephant_count = len(result.boxes)
        
        # Средняя уверенность
        if elephant_count > 0:
            confidences = result.boxes.conf.cpu().numpy()
            avg_confidence = float(np.mean(confidences))
        else:
            avg_confidence = 0.0
        
        # Сохранение результата
        output_path = f"results/{Path(image_path).stem}_result.jpg"
        result.save(filename=output_path)
        
        return {
            'count': elephant_count,
            'avg_confidence': round(avg_confidence, 3),
            'output_path': output_path,
            'boxes': result.boxes.xyxy.cpu().numpy().tolist() if elephant_count > 0 else []
        }
    
    def detect_video(self, video_path, conf_threshold=0.6, iou_threshold=0.4):
        """Детекция слонов на видео"""
        cap = cv2.VideoCapture(video_path)
        
        # Параметры видео
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        # Выходное видео
        output_path = f"results/{Path(video_path).stem}_result.mp4"
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        total_elephants = 0
        confidences_list = []
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Детекция на каждом 5-м кадре (для скорости)
            if frame_count % 5 == 0:
                results = self.model(
                    frame, 
                    conf=conf_threshold,
                    iou=iou_threshold,
                    verbose=False
                )
                annotated_frame = results[0].plot()
                
                # Подсчёт
                elephant_count = len(results[0].boxes)
                total_elephants = max(total_elephants, elephant_count)
                
                if elephant_count > 0:
                    confidences = results[0].boxes.conf.cpu().numpy()
                    confidences_list.extend(confidences)
            else:
                annotated_frame = frame
            
            out.write(annotated_frame)
            frame_count += 1
        
        cap.release()
        out.release()
        
        avg_confidence = float(np.mean(confidences_list)) if confidences_list else 0.0
        
        return {
            'count': total_elephants,
            'avg_confidence': round(avg_confidence, 3),
            'output_path': output_path,
            'frames_processed': frame_count
        }