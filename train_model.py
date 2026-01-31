from ultralytics import YOLO
import torch

if __name__ == '__main__':  # ← КРИТИЧНО для Windows!
    print("🐘 ОБУЧЕНИЕ МОДЕЛИ ДЕТЕКЦИИ СЛОНОВ")
    print("="*60)

    # Проверка CUDA (GPU)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"💻 Устройство: {device}")
    if device == 'cuda':
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   Память: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    else:
        print("   ⚠️  GPU не обнаружен, используется CPU (будет медленнее)")
    print()

    # Загрузка предобученной модели YOLOv8
    print("📥 Загрузка YOLOv8n (nano - быстрая модель)...")
    model = YOLO('yolov8n.pt')

    # Обучение
    print("\n🚀 Начало обучения...")
    print("⏱️  Это займет 20-40 минут на GTX 1650\n")

    results = model.train(
        data='datasets/data.yaml',      # Путь к конфигурации датасета
        epochs=50,                       # Количество эпох
        imgsz=640,                       # Размер изображений
        batch=16,                        # Batch size 
        device=device,                   # CPU или CUDA
        project='runs/detect',           # Папка для сохранения
        name='elephant_detector',        # Имя эксперимента
        patience=10,                     # Early stopping
        save=True,                       # Сохранять чекпоинты
        plots=True,                      # Создавать графики
        verbose=True,                    # Подробный вывод
        workers=0,                       # Отключает multiprocessing
        task='detect'                    # Явно указываем задачу детекции
    )

    print("\n" + "="*60)
    print("✅ ОБУЧЕНИЕ ЗАВЕРШЕНО!")
    print(f"📊 Результаты сохранены в: runs/detect/elephant_detector")
    print(f"🎯 Лучшая модель: runs/detect/elephant_detector/weights/best.pt")
    print("="*60)