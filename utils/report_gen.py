from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import os

def generate_pdf_report(data, output_folder):
    """Генерация PDF отчёта - упрощенная версия"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"report_{timestamp}.pdf"
        filepath = os.path.join(output_folder, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        # Заголовок
        title = Paragraph("<b>Elephant Detection Report</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Таблица с данными
        data_table = [
            ['Parameter', 'Value'],
            ['File', str(data['filename'])],
            ['Type', str(data['file_type'])],
            ['Elephants Found', str(data['elephant_count'])],
            ['Confidence', f"{float(data['confidence']) * 100:.1f}%"],
            ['Date', datetime.fromisoformat(data['timestamp']).strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        table = Table(data_table, colWidths=[2.5*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.5*inch))
        
        # Изображение результата
        if os.path.exists(data['result_path']):
            try:
                elements.append(Paragraph("<b>Detection Result:</b>", styles['Heading2']))
                elements.append(Spacer(1, 0.2*inch))
                
                img = RLImage(data['result_path'], width=5*inch, height=4*inch)
                elements.append(img)
            except Exception as img_error:
                print(f"⚠️  Ошибка добавления изображения: {img_error}")
                elements.append(Paragraph(f"<i>Image load error</i>", styles['Normal']))
        
        doc.build(elements)
        print(f"✅ PDF создан: {filepath}")
        return filepath
        
    except Exception as e:
        print(f"❌ Ошибка создания PDF: {e}")
        import traceback
        traceback.print_exc()
        raise

def generate_excel_report(data, output_folder):
    """Генерация Excel отчёта - ИСПРАВЛЕННАЯ версия"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"report_{timestamp}.xlsx"
        filepath = os.path.join(output_folder, filename)
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Detection Report"
        
        # Заголовок
        ws['A1'] = 'Elephant Detection Report'
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].alignment = Alignment(horizontal='center')
        ws.merge_cells('A1:B1')
        
        # Заголовки столбцов
        ws.append([])
        ws.append(['Parameter', 'Value'])
        
        for cell in ws[3]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Данные
        rows = [
            ['File', str(data['filename'])],
            ['Type', str(data['file_type'])],
            ['Elephants Found', int(data['elephant_count'])],
            ['Confidence', f"{float(data['confidence']) * 100:.1f}%"],
            ['Date', datetime.fromisoformat(data['timestamp']).strftime('%Y-%m-%d %H:%M:%S')],
            ['Result Path', str(data['result_path'])]
        ]
        
        for row in rows:
            ws.append(row)
        
        # ИСПРАВЛЕННАЯ автоширина столбцов
        # Используем get_column_letter вместо column[0].column_letter
        for col_idx in range(1, ws.max_column + 1):
            column_letter = get_column_letter(col_idx)
            max_length = 0
            
            for row in ws.iter_rows(min_col=col_idx, max_col=col_idx):
                cell = row[0]
                try:
                    if cell.value and not isinstance(cell, openpyxl.cell.cell.MergedCell):
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            
            adjusted_width = (max_length + 2) * 1.2
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Добавляем изображение результата в Excel (если это картинка)
        if os.path.exists(data['result_path']) and data['file_type'] == 'image':
            try:
                from openpyxl.drawing.image import Image as XLImage
                
                # Добавляем заголовок для изображения
                ws.append([])
                ws.append(['Detection Result:'])
                ws[f'A{ws.max_row}'].font = Font(bold=True, size=12)
                
                # Добавляем изображение
                img = XLImage(data['result_path'])
                
                # Масштабируем изображение
                img.width = 400
                img.height = 300
                
                # Вставляем изображение
                ws.add_image(img, f'A{ws.max_row + 1}')
                
            except Exception as img_error:
                print(f"⚠️  Не удалось добавить изображение в Excel: {img_error}")
        
        wb.save(filepath)
        print(f"✅ Excel создан: {filepath}")
        return filepath
        
    except Exception as e:
        print(f"❌ Ошибка создания Excel: {e}")
        import traceback
        traceback.print_exc()
        raise