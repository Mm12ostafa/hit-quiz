import os
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

class ExcelManager:
    def __init__(self):
        self.filepath = "data/students.xlsx"
        # Ensure data folder exists
        os.makedirs("data", exist_ok=True)
        
        self.header_fill = PatternFill(start_color="1A46D4", end_color="1A46D4", fill_type="solid")
        self.light_blue_fill = PatternFill(start_color="EEF2FF", end_color="EEF2FF", fill_type="solid")
        self.white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
        
        self.header_font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
        self.data_font = Font(name="Calibri", size=12)
        
        thin = Side(border_style="thin", color="000000")
        self.border = Border(top=thin, left=thin, right=thin, bottom=thin)
        self.center_alignment = Alignment(horizontal="center", vertical="center")
        
        if not os.path.exists(self.filepath):
            self._create_file()

    def _create_file(self):
        wb = Workbook()
        ws = wb.active
        ws.title = "المشتركين"
        ws.sheet_view.rightToLeft = True
        
        headers = ["الرقم", "الاسم", "رقم الهاتف", "النقاط", "المرتبة", "تاريخ التسجيل"]
        ws.append(headers)
        
        # Apply header styling
        for cell in ws[1]:
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.border = self.border
            cell.alignment = self.center_alignment
            
        # Freeze top row
        ws.freeze_panes = "A2"
        
        # Set column widths
        widths = {'A': 8, 'B': 25, 'C': 20, 'D': 12, 'E': 12, 'F': 22}
        for col_letter, width in widths.items():
            ws.column_dimensions[col_letter].width = width
            
        wb.save(self.filepath)

    def _get_next_number(self, ws):
        # Subtract 1 for header
        return ws.max_row

    def _apply_data_row_styling(self, ws, row_idx):
        fill = self.white_fill if (row_idx % 2 == 0) else self.light_blue_fill
        for col_idx in range(1, 7):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = self.data_font
            cell.border = self.border
            cell.alignment = self.center_alignment
            cell.fill = fill

    def append_student(self, name, phone):
        wb = load_workbook(self.filepath)
        ws = wb["المشتركين"]
        
        # Check if phone already exists
        exists = False
        for row_idx in range(2, ws.max_row + 1):
            cell_phone = ws.cell(row=row_idx, column=3).value
            if cell_phone and str(cell_phone).strip() == str(phone).strip():
                # Update existing
                ws.cell(row=row_idx, column=2).value = name
                ws.cell(row=row_idx, column=6).value = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                exists = True
                break
                
        if not exists:
            next_num = self._get_next_number(ws)
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_row_idx = ws.max_row + 1
            
            ws.cell(row=new_row_idx, column=1).value = next_num
            ws.cell(row=new_row_idx, column=2).value = name
            ws.cell(row=new_row_idx, column=3).value = str(phone)
            ws.cell(row=new_row_idx, column=4).value = 0
            ws.cell(row=new_row_idx, column=5).value = "—"
            ws.cell(row=new_row_idx, column=6).value = current_time
            
            self._apply_data_row_styling(ws, new_row_idx)

        wb.save(self.filepath)

    def update_scores(self, leaderboard):
        wb = load_workbook(self.filepath)
        ws = wb["المشتركين"]
        
        phone_to_data = {str(p.get("phone", "")).strip(): p for p in leaderboard}
        
        for row_idx in range(2, ws.max_row + 1):
            cell_phone = ws.cell(row=row_idx, column=3).value
            if cell_phone:
                str_phone = str(cell_phone).strip()
                if str_phone in phone_to_data:
                    data = phone_to_data[str_phone]
                    ws.cell(row=row_idx, column=4).value = data.get("score", 0)
                    ws.cell(row=row_idx, column=5).value = f"#{data.get('rank')}"
                    
        wb.save(self.filepath)
