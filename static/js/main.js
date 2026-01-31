let currentFile = null;
let currentDetectionId = null;

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadHistory();
    
    // Обработка выбора файла
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
});

// Обработка выбора файла
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    currentFile = file;
    
    const uploadBox = document.getElementById('uploadBox');
    const filePreview = document.getElementById('filePreview');
    const fileName = document.getElementById('fileName');
    const previewImage = document.getElementById('previewImage');
    const previewVideo = document.getElementById('previewVideo');
    
    // Скрыть upload box, показать preview
    uploadBox.style.display = 'none';
    filePreview.style.display = 'block';
    fileName.textContent = `Файл: ${file.name}`;
    
    // Предпросмотр
    const reader = new FileReader();
    const fileType = file.type.split('/')[0];
    
    if (fileType === 'image') {
        reader.onload = function(e) {
            previewImage.src = e.target.result;
            previewImage.style.display = 'block';
            previewVideo.style.display = 'none';
        };
        reader.readAsDataURL(file);
    } else if (fileType === 'video') {
        reader.onload = function(e) {
            previewVideo.src = e.target.result;
            previewVideo.style.display = 'block';
            previewImage.style.display = 'none';
        };
        reader.readAsDataURL(file);
    }
}

// Сброс загрузки
function resetUpload() {
    currentFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('uploadBox').style.display = 'block';
    document.getElementById('filePreview').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
}

// Загрузка и обработка файла
async function uploadFile() {
    if (!currentFile) {
        alert('Выберите файл!');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', currentFile);
    
    // Показать прогресс
    const progressSection = document.getElementById('progressSection');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const filePreview = document.getElementById('filePreview');
    
    filePreview.style.display = 'none';
    progressSection.style.display = 'block';
    
    // Анимация прогресса
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += 5;
        if (progress > 90) progress = 90;
        progressFill.style.width = progress + '%';
        progressFill.textContent = progress + '%';
    }, 200);
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressFill.style.width = '100%';
        progressFill.textContent = '100%';
        
        if (result.success) {
            currentDetectionId = result.detection_id;
            
            setTimeout(() => {
                progressSection.style.display = 'none';
                displayResults(result);
                loadStats();
                loadHistory();
            }, 500);
        } else {
            throw new Error(result.error || 'Ошибка обработки');
        }
        
    } catch (error) {
        clearInterval(progressInterval);
        progressSection.style.display = 'none';
        alert('Ошибка: ' + error.message);
        resetUpload();
    }
}

// Отображение результатов
function displayResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    const elephantCount = document.getElementById('elephantCount');
    const confidenceValue = document.getElementById('confidenceValue');
    const resultImage = document.getElementById('resultImage');
    const resultVideo = document.getElementById('resultVideo');
    
    resultsSection.style.display = 'block';
    elephantCount.textContent = data.count;
    confidenceValue.textContent = (data.confidence * 100).toFixed(1) + '%';
    
    // Показать результат
    if (data.file_type === 'image') {
        resultImage.src = '/' + data.result_path;
        resultImage.style.display = 'block';
        resultVideo.style.display = 'none';
    } else {
        resultVideo.src = '/' + data.result_path;
        resultVideo.style.display = 'block';
        resultImage.style.display = 'none';
    }
    
    // Прокрутка к результатам
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Загрузка статистики
async function loadStats() {
    try {
        const response = await fetch('/stats');
        const stats = await response.json();
        
        const totalDetections = stats.total_detections || 0;
        const totalElephants = stats.total_elephants || 0;
        const avgConfidence = stats.avg_confidence || 0;
        
        document.getElementById('totalDetections').textContent = totalDetections;
        document.getElementById('totalElephants').textContent = totalElephants;
        document.getElementById('avgConfidence').textContent = 
            (avgConfidence * 100).toFixed(1) + '%';
        
        // Анимация только если есть данные
        if (totalDetections > 0) {
            animateValue('totalDetections', 0, totalDetections, 1000);
            animateValue('totalElephants', 0, totalElephants, 1000);
        }
        
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// Загрузка истории (ОБНОВЛЕННАЯ С ИНТЕРАКТИВНОСТЬЮ)
async function loadHistory() {
    try {
        const response = await fetch('/history');
        const history = await response.json();
        
        const historyContainer = document.getElementById('historyContainer');
        
        if (history.length === 0) {
            historyContainer.innerHTML = '<p class="no-data">История пуста</p>';
            return;
        }
        
        historyContainer.innerHTML = '';
        
        history.forEach(item => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            historyItem.style.cursor = 'pointer';
            
            const timestamp = new Date(item.timestamp).toLocaleString('ru-RU');
            
            historyItem.innerHTML = `
                <div class="history-info">
                    <h4>📁 ${item.filename}</h4>
                    <p>🕒 ${timestamp} | 📊 Тип: ${item.file_type} | 🎯 Точность: ${(item.confidence * 100).toFixed(1)}%</p>
                </div>
                <div class="history-badge">
                    🐘 ${item.elephant_count}
                </div>
            `;
            
            // Клик по элементу истории - показываем детали
            historyItem.addEventListener('click', function() {
                showHistoryDetails(item, historyItem);
            });
            
            historyContainer.appendChild(historyItem);
        });
        
    } catch (error) {
        console.error('Ошибка загрузки истории:', error);
    }
}

// Показать детали из истории (НОВАЯ ФУНКЦИЯ)
function showHistoryDetails(item, clickedElement) {
    currentDetectionId = item.id;
    
    const resultsSection = document.getElementById('resultsSection');
    const elephantCount = document.getElementById('elephantCount');
    const confidenceValue = document.getElementById('confidenceValue');
    const resultImage = document.getElementById('resultImage');
    const resultVideo = document.getElementById('resultVideo');
    
    resultsSection.style.display = 'block';
    elephantCount.textContent = item.elephant_count;
    confidenceValue.textContent = (item.confidence * 100).toFixed(1) + '%';
    
    // Показать результат
    if (item.file_type === 'image') {
        resultImage.src = '/' + item.result_path;
        resultImage.style.display = 'block';
        resultVideo.style.display = 'none';
    } else {
        resultVideo.src = '/' + item.result_path;
        resultVideo.style.display = 'block';
        resultImage.style.display = 'none';
    }
    
    // Прокрутка к результатам
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
    
    // Подсветка выбранного элемента
    document.querySelectorAll('.history-item').forEach(el => {
        el.style.background = '#f8f9fa';
        el.style.borderColor = 'transparent';
    });
    
    if (clickedElement) {
        clickedElement.style.background = '#e3f2fd';
        clickedElement.style.borderColor = '#667eea';
    }
    
    showNotification('📖 Загружена запись из истории');
}

// Скачивание отчёта
async function downloadReport(format) {
    if (!currentDetectionId) {
        alert('Нет данных для создания отчёта');
        return;
    }
    
    try {
        const response = await fetch(`/generate_report/${format}/${currentDetectionId}`);
        
        if (!response.ok) {
            throw new Error('Ошибка генерации отчёта');
        }
        
        // Скачивание файла
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `elephant_report_${currentDetectionId}.${format === 'pdf' ? 'pdf' : 'xlsx'}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        // Уведомление
        showNotification(`Отчёт ${format.toUpperCase()} успешно скачан!`);
        
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

// Анимация чисел
function animateValue(id, start, end, duration) {
    if (end <= 0) return; // Не анимируем нули и отрицательные
    
    const element = document.getElementById(id);
    const range = end - start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(duration / range));
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        element.textContent = current;
        if (current === end) {
            clearInterval(timer);
        }
    }, stepTime);
}

// Уведомления
function showNotification(message) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 15px 25px;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// CSS анимации для уведомлений
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);