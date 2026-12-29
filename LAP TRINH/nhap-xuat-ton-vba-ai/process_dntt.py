import sys
import os
import time
import win32com.client

sys.stdout.reconfigure(encoding='utf-8')

def process_dntt():
    try:
        # Get active Excel instance
        print("Connecting to running Excel instance...")
        xl = win32com.client.GetObject(Class="Excel.Application")
    except Exception as e:
        print(f"Error: Excel is not running or COM access failed. {e}")
        return

    # Look for the workbook "ĐNTT CHO NCC1.xlsx" or "ĐNTT CHO NCC1.xlsm"
    wb = None
    target_names = ["ĐNTT CHO NCC1.xlsx", "ĐNTT CHO NCC1.xlsm", "ĐNTT CHO NCC1"]
    for w in xl.Workbooks:
        name_lower = w.Name.lower()
        if any(t.lower() in name_lower for t in target_names):
            wb = w
            break
            
    if not wb:
        # If no specific name found, check if there is an active workbook
        wb = xl.ActiveWorkbook
        if not wb:
            print("Error: No workbook is currently open in Excel.")
            return
            
    print(f"Target Workbook identified: {wb.Name}")
    original_name = wb.Name
    
    # Save as .xlsm if it is currently .xlsx
    vba_dir = r"c:\Users\QUOC TU\Documents\antigravity\LAP TRINH\nhap-xuat-ton-vba-ai"
    bas_file = os.path.join(vba_dir, "VNDHelper.bas")
    
    if not os.path.exists(bas_file):
        print(f"Error: Module file not found at {bas_file}")
        return
        
    xlsm_name = "ĐNTT CHO NCC1.xlsm"
    xlsm_path = os.path.join(r"c:\Users\QUOC TU\Documents\antigravity\LAP TRINH", xlsm_name)
    
    # Check if we need to save as macro-enabled
    if original_name.endswith(".xlsx"):
        print(f"Saving workbook as Macro-Enabled: {xlsm_path}...")
        # 52 corresponds to xlOpenXMLWorkbookMacroEnabled (.xlsm)
        try:
            wb.SaveAs(Filename=xlsm_path, FileFormat=52)
            print("Workbook saved as .xlsm successfully!")
        except Exception as save_ex:
            print(f"Error saving as .xlsm: {save_ex}")
            print("Attempting to proceed with active workbook...")
    else:
        print("Workbook is already macro-enabled (.xlsm).")

    # Import VNDHelper module
    try:
        vba_proj = wb.VBProject
        print("VBA Project access is trusted.")
        
        # Remove old VNDHelper if exists
        try:
            comp = vba_proj.VBComponents("VNDHelper")
            print("Removing existing VNDHelper module...")
            vba_proj.VBComponents.Remove(comp)
        except Exception:
            pass
            
        print("Importing VNDHelper.bas...")
        vba_proj.VBComponents.Import(bas_file)
        print("VNDHelper imported successfully!")
        
    except Exception as vba_ex:
        print(f"Could not programmatically access/import VBA: {vba_ex}")
        print("Please import VNDHelper.bas manually using Alt + F11 -> File -> Import File...")

    # Now let's scan all sheets and replace '[1]!VND(' with 'VND(' in formulas
    print("\nScanning sheets to replace broken external link '[1]!VND' in formulas...")
    updated_formulas_count = 0
    
    # Temporarily disable Excel alerts and calculation to speed up
    original_screen_updating = xl.ScreenUpdating
    original_calculation = xl.Calculation
    xl.ScreenUpdating = False
    # xlCalculationManual = -4135
    xl.Calculation = -4135
    
    try:
        for ws in wb.Sheets:
            # We only inspect rows 1 to 40 and columns A to M (1 to 13) since this is where the formulas live
            for row in range(1, 41):
                for col in range(1, 14):
                    cell = ws.Cells(row, col)
                    formula = str(cell.Formula)
                    
                    if formula and "[1]!VND" in formula:
                        new_formula = formula.replace("[1]!VND", "VND")
                        print(f"Sheet '{ws.Name}', Cell {cell.Address}: Replaced '{formula}' with '{new_formula}'")
                        cell.Formula = new_formula
                        updated_formulas_count += 1
                        
        print(f"\nCompleted! Total formulas updated: {updated_formulas_count}")
        
    except Exception as scan_ex:
        print(f"Error during formula scanning: {scan_ex}")
        
    finally:
        # Restore settings
        xl.ScreenUpdating = original_screen_updating
        xl.Calculation = original_calculation
        
    # Save the workbook
    try:
        print("Saving workbook...")
        wb.Save()
        print("Workbook saved successfully!")
    except Exception as save_err:
        print(f"Error saving workbook: {save_err}")

if __name__ == "__main__":
    process_dntt()
