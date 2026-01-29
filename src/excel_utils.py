import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

def save_to_excel(df, path):
    df.to_excel(path, index=False)

def apply_styles(file_path, style_type="api"):
    wb = load_workbook(file_path)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    
    red_fill = PatternFill(start_color="FFFF0000", end_color="FFFF0000", fill_type="solid")
    yellow_fill = PatternFill(start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid")
    orange_fill = PatternFill(start_color="FFFFA500", end_color="FFFFA500", fill_type="solid")

    for row in range(2, ws.max_row + 1):
        is_error = False
        
        new_addr_idx = headers.index('new_address') + 1 if 'new_address' in headers else None
        status_idx = headers.index('status') + 1 if 'status' in headers else None
        resp_idx = headers.index('response_time') + 1 if 'response_time' in headers else None
        
        val_check = ""
        if new_addr_idx: val_check += str(ws.cell(row=row, column=new_addr_idx).value)
        if status_idx: val_check += str(ws.cell(row=row, column=status_idx).value)
        
        if "Error" in val_check or "Exception" in val_check:
            is_error = True

        if is_error:
            for cell in ws[row]:
                cell.fill = red_fill
        
        elif style_type == "comparison":
            for col_idx, header in enumerate(headers, 1):
                if header and 'Match' in header:
                    if ws.cell(row=row, column=col_idx).value == False:
                        ws.cell(row=row, column=col_idx).fill = yellow_fill

        if resp_idx:
            resp_val = ws.cell(row=row, column=resp_idx).value
            try:
                if resp_val is not None and float(resp_val) > 5:
                    ws.cell(row=row, column=resp_idx).fill = orange_fill
            except (ValueError, TypeError):
                pass
                        
    wb.save(file_path)