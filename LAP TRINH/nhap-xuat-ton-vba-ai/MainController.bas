Attribute VB_Name = "MainController"

' =====================================================================
' Module: MainController
' Chuc nang: Dieu khien luong chinh - Chon anh, Goi API & Nhap du lieu
' Toi uu hoa 100% cho file XNT_Vat tu.xlsx (Sheet NHAP LIEU)
' Viet bang tieng Viet khong dau de tranh loi compiler va loi font chu
' =====================================================================

Option Explicit

' Ham chinh duoc gan vao Nut bam tren man hinh
Public Sub BatDauNhapLieuTuAnh()
    Dim wsNHAPLIEU As Worksheet
    Dim wsCauHinh As Worksheet
    Dim apiKey As String
    Dim customPrompt As String
    Dim imagePath As String
    Dim base64Image As String
    Dim mimeType As String
    Dim resultText As String
    
    On Error GoTo ErrorHandler
    
    ' 1. Tu dong tim kiem Sheets thong minh de tranh loi font chu hoac đổi ten
    Set wsNHAPLIEU = FindNhapLieuSheet()
    Set wsCauHinh = FindCauHinhSheet()
    
    If wsNHAPLIEU Is Nothing Then
        MsgBox "Khong tim thay sheet NHAP LIEU! Vui long kiem tra lai ten trang tinh.", vbCritical, "Thieu Trang Tinh"
        Exit Sub
    End If
    
    If wsCauHinh Is Nothing Then
        MsgBox "Khong tim thay sheet CauHinh! Vui long kiem tra lai ten trang tinh.", vbCritical, "Thieu Trang Tinh"
        Exit Sub
    End If
    
    ' 2. Doc cau hinh tu sheet CauHinh (API Key o C5, Prompt o C6)
    apiKey = Trim(wsCauHinh.Range("C5").Value)
    customPrompt = Trim(wsCauHinh.Range("C6").Value)
    
    ' Kiem tra neu chua nhap API Key
    If apiKey = "" Or apiKey = "Nhap_API_Key_Cua_Ban_Vao_Day" Or apiKey = "Nh\u1eadp_API_Key_C\u1ee7a_B\u1ea1n_V\u00e0o_\u0110\u00e2y" Then
        MsgBox "Vui long nhap Google Gemini API Key vao o C5 o sheet 'CauHinh' truoc khi thuc hien!", vbExclamation, "Thieu Cau Hinh"
        wsCauHinh.Activate
        wsCauHinh.Range("C5").Select
        Exit Sub
    End If
    
    ' 3. Chon file anh tu may tinh
    imagePath = Application.GetOpenFilename( _
        FileFilter:="Hinh anh (*.jpg;*.jpeg;*.png), *.jpg;*.jpeg;*.png", _
        Title:="Chon hinh anh Phieu Vat Tu (Nhap/Xuat/Giao nhan)" _
    )
    
    ' Nguoi dung huy chon anh
    If imagePath = "False" Then Exit Sub
    
    ' Xac dinh MimeType cua anh dua tren duoi file
    mimeType = GetMimeType(imagePath)
    
    ' 4. Chuyen anh sang Base64
    Application.ScreenUpdating = False
    Application.StatusBar = "Dang chuyen hoa hinh anh sang Base64..."
    
    base64Image = Base64Helper.FileToBase64(imagePath)
    If base64Image = "" Then
        MsgBox "Khong the chuyen hoa file anh nay. Vui long kiem tra lai file anh cua ban!", vbCritical, "Loi Doc File"
        GoTo CleanUp
    End If
    
    ' 5. Goi API Gemini
    Application.StatusBar = "Dang gui du lieu anh den Gemini AI va phan tich..."
    resultText = GeminiClient.QueryGeminiAPI(apiKey, base64Image, mimeType, customPrompt)
    
    ' Kiem tra neu API loi
    If Left(resultText, 6) = "ERROR:" Then
        MsgBox "Da xay ra loi khi gui yeu cau den Gemini AI:" & vbCrLf & Mid(resultText, 8), vbCritical, "Loi API"
        GoTo CleanUp
    End If
    
    ' 6. Phan tich ket qua va ghi vao Excel
    Application.StatusBar = "Dang phan tich du lieu trich xuat va nhap vao bang tinh..."
    
    Dim lines() As String
    Dim i As Long
    Dim inVoucherSection As Boolean: inVoucherSection = False
    Dim inItemsSection As Boolean: inItemsSection = False
    
    Dim soPhieu As String
    Dim ngayPhieu As String
    Dim nguoiGiaoNhan As String
    Dim tenNCC As String
    Dim dienGiai As String
    Dim maHangMuc As String
    Dim tenHangMuc As String
    Dim itemCount As Long
    
    ' Khoi tao gia tri mac dinh phong ho
    soPhieu = "PNK_" & Format(Now, "yyyymmdd_hhnn")
    ngayPhieu = Format(Now, "yyyy-mm-dd")
    nguoiGiaoNhan = ""
    tenNCC = ""
    dienGiai = ""
    maHangMuc = "HM002" ' Mac dinh nhu du lieu mau
    tenHangMuc = "Vat tu sua chua"
    itemCount = 0
    
    ' Cat dong
    lines = Split(resultText, vbCrLf)
    If UBound(lines) < 0 Then lines = Split(resultText, vbLf)
    
    For i = 0 To UBound(lines)
        Dim line As String
        line = Trim(lines(i))
        
        If line = "" Then GoTo NextLine
        
        ' Chuyen doi cac khoi thong tin
        If line = "[VOUCHER]" Then
            inVoucherSection = True
            inItemsSection = False
            GoTo NextLine
        ElseIf line = "[ITEMS]" Then
            inVoucherSection = False
            inItemsSection = True
            GoTo NextLine
        ElseIf line = "[END]" Then
            inVoucherSection = False
            inItemsSection = False
            GoTo NextLine
        End If
        
        ' Doc thong tin phieu chung
        If inVoucherSection Then
            If InStr(line, "SoPhieu:") > 0 Then
                soPhieu = Trim(Mid(line, InStr(line, "SoPhieu:") + 8))
            ElseIf InStr(line, "Ngay:") > 0 Then
                ngayPhieu = Trim(Mid(line, InStr(line, "Ngay:") + 5))
            ElseIf InStr(line, "NguoiGiaoNhan:") > 0 Then
                nguoiGiaoNhan = Trim(Mid(line, InStr(line, "NguoiGiaoNhan:") + 14))
            ElseIf InStr(line, "TenNCC:") > 0 Then
                tenNCC = Trim(Mid(line, InStr(line, "TenNCC:") + 7))
            ElseIf InStr(line, "DienGiai:") > 0 Then
                dienGiai = Trim(Mid(line, InStr(line, "DienGiai:") + 9))
            ElseIf InStr(line, "MaHangMuc:") > 0 Then
                Dim tmpHM As String
                tmpHM = Trim(Mid(line, InStr(line, "MaHangMuc:") + 10))
                If tmpHM <> "" Then maHangMuc = tmpHM
            ElseIf InStr(line, "TenHangMuc:") > 0 Then
                Dim tmpTenHM As String
                tmpTenHM = Trim(Mid(line, InStr(line, "TenHangMuc:") + 11))
                If tmpTenHM <> "" Then tenHangMuc = tmpTenHM
            End If
        ' Doc thong tin vat tu va ghi vao Excel
        ElseIf inItemsSection Then
            If InStr(line, ":") > 0 Then
                Call WriteItemToNHAPLIEU(wsNHAPLIEU, soPhieu, ngayPhieu, nguoiGiaoNhan, tenNCC, dienGiai, maHangMuc, tenHangMuc, line, imagePath)
                itemCount = itemCount + 1
            End If
        End If
        
NextLine:
    Next i
    
    ' 7. Hoan thanh
    wsNHAPLIEU.Activate
    Application.ScreenUpdating = True
    Application.StatusBar = False
    
    If itemCount > 0 Then
        MsgBox "Chuc mung! Da trich xuat va nhap thanh cong " & itemCount & " dong vat tu tu anh chup vao sheet 'NHAP LIEU'.", vbInformation, "Nhap Lieu Thanh Cong"
    Else
        MsgBox "AI khong tim thay hoac khong trich xuat duoc thong tin vat tu nao tu hinh anh nay. Noi dung phan hoi: " & vbCrLf & resultText, vbExclamation, "Khong Tim Thay Vat Tu"
    End If
    
    Exit Sub

ErrorHandler:
    MsgBox "Loi he thong: " & Err.Description, vbCritical, "Loi Chuong Trinh"
    
CleanUp:
    Application.ScreenUpdating = True
    Application.StatusBar = False
End Sub

' Ham xac dinh dinh dang anh dua tren duoi file
Private Function GetMimeType(ByVal filePath As String) As String
    Dim ext As String
    ext = LCase(Mid(filePath, InStrRev(filePath, ".") + 1))
    
    Select Case ext
        Case "png"
            GetMimeType = "image/png"
        Case "jpg", "jpeg"
            GetMimeType = "image/jpeg"
        Case "gif"
            GetMimeType = "image/gif"
        Case Else
            GetMimeType = "image/jpeg" ' Fallback mac dinh
    End Select
End Function

' Ham trich xuat vat tu tu mot dong text va ghi vao cac cot chinh xac cua sheet NHAP LIEU
Private Sub WriteItemToNHAPLIEU(ByVal ws As Worksheet, _
                                ByVal soPhieu As String, _
                                ByVal ngayPhieu As String, _
                                ByVal nguoiGiaoNhan As String, _
                                ByVal tenNCC As String, _
                                ByVal dienGiai As String, _
                                ByVal maHangMuc As String, _
                                ByVal tenHangMuc As String, _
                                ByVal itemLine As String, _
                                ByVal imagePath As String)
    Dim parts() As String
    Dim j As Long
    
    Dim maVatTu As String
    Dim tenVatTu As String
    Dim dvt As String
    Dim soLuong As Double
    Dim ghiChu As String
    
    maVatTu = ""
    tenVatTu = ""
    dvt = ""
    soLuong = 0
    ghiChu = ""
    
    ' Tach dong vat tu bang ky tu "|"
    parts = Split(itemLine, "|")
    
    For j = 0 To UBound(parts)
        Dim part As String
        part = Trim(parts(j))
        Dim colonPos As Long
        colonPos = InStr(part, ":")
        
        If colonPos > 0 Then
            Dim key As String
            Dim val As String
            key = Trim(Left(part, colonPos - 1))
            val = Trim(Mid(part, colonPos + 1))
            
            Select Case LCase(key)
                Case "mavattu"
                    maVatTu = val
                Case "tenvattu"
                    tenVatTu = val
                Case "donvitinh"
                    dvt = val
                Case "soluong"
                    val = CleanNumberStr(val)
                    If IsNumeric(val) Then soLuong = CDbl(val)
                Case "ghichu"
                    ghiChu = val
            End Select
        End If
    Next j
    
    ' Tim dong trong dau tien o bang NHAP LIEU (bat dau kiem tra tu dong 8, dong 6-7 la tieu de)
    Dim nextRow As Long
    nextRow = ws.Cells(ws.Rows.Count, "B").End(xlUp).Row + 1
    If nextRow < 8 Then nextRow = 8
    
    ' Ghi thong tin khop 100% voi cac cot cua sheet NHAP LIEU (A -> V)
    
    ' Cot A (1): STT - Lay dong hien tai tru di dong tieu de
    ws.Cells(nextRow, 1).Value = nextRow - 7
    
    ' Cot B (2): So chung tu (Ma phieu nhap/xuat do AI trich xuat)
    ws.Cells(nextRow, 2).Value = soPhieu
    
    ' Cot C (3): Ma kho (Trong)
    ws.Cells(nextRow, 3).Value = ""
    
    ' Cot D (4): Ten kho (Trong)
    ws.Cells(nextRow, 4).Value = ""
    
    ' Cot E (5): Ngay thang CT
    If IsDate(ngayPhieu) Then
        ws.Cells(nextRow, 5).Value = CDate(ngayPhieu)
    Else
        ws.Cells(nextRow, 5).Value = ngayPhieu
    End If
    
    ' Cot F (6): Ten nguoi/Don vi giao nhan
    ws.Cells(nextRow, 6).Value = nguoiGiaoNhan
    
    ' Cot G (7): Ma doi tuong (Trong)
    ws.Cells(nextRow, 7).Value = ""
    
    ' Cot H (8): Ma don vi (Trong)
    ws.Cells(nextRow, 8).Value = ""
    
    ' Cot I (9): Ten NCC/Thau phu/To doi giao nhan
    ws.Cells(nextRow, 9).Value = tenNCC
    
    ' Cot J (10): Dien giai noi dung
    If dienGiai = "" Then
        If Left(UCase(soPhieu), 1) = "X" Then
            ws.Cells(nextRow, 10).Value = "Xuat cho doi sua chua"
        Else
            ws.Cells(nextRow, 10).Value = "Nhap kho vat tu"
        End If
    Else
        ws.Cells(nextRow, 10).Value = dienGiai
    End If
    
    ' Cot K (11): Ma hang muc
    ws.Cells(nextRow, 11).Value = maHangMuc
    
    ' Cot L (12): Ten hang muc
    ws.Cells(nextRow, 12).Value = tenHangMuc
    
    ' Cot M (13): Ma hang hoa (Ma Vat Tu)
    ws.Cells(nextRow, 13).Value = maVatTu
    
    ' Cot N (14): Ten hang hoa (Ten Vat Tu)
    ws.Cells(nextRow, 14).Value = tenVatTu
    
    ' Cot O (15): DVT
    ws.Cells(nextRow, 15).Value = dvt
    
    ' Cot P (16): So luong
    ws.Cells(nextRow, 16).Value = soLuong
    
    ' Cot Q, R, S, T, U: Cac cot phu khac de trong
    ws.Cells(nextRow, 17).Value = ""
    ws.Cells(nextRow, 18).Value = ""
    ws.Cells(nextRow, 19).Value = ""
    ws.Cells(nextRow, 20).Value = ""
    ws.Cells(nextRow, 21).Value = ""
    
    ' Cot V (22): Ghi chu (Ghi chu tu AI + Luu duong dan anh goc de doi chieu)
    Dim noteText As String
    noteText = ""
    If ghiChu <> "" Then noteText = ghiChu & " | "
    noteText = noteText & "Anh goc: " & imagePath
    ws.Cells(nextRow, 22).Value = noteText
    
    ' Ap dung vien khung nhat tham my cho dong vua ghi
    Dim cellRange As Range
    Set cellRange = ws.Range(ws.Cells(nextRow, 1), ws.Cells(nextRow, 22))
    With cellRange.Borders
        .LineStyle = xlContinuous
        .Weight = xlThin
        .Color = RGB(226, 232, 240)
    End With
    
    ' Can le cho cot du lieu
    ws.Cells(nextRow, 1).HorizontalAlignment = xlCenter
    ws.Cells(nextRow, 2).HorizontalAlignment = xlCenter
    ws.Cells(nextRow, 5).HorizontalAlignment = xlCenter
    ws.Cells(nextRow, 11).HorizontalAlignment = xlCenter
    ws.Cells(nextRow, 13).HorizontalAlignment = xlCenter
    ws.Cells(nextRow, 15).HorizontalAlignment = xlCenter
    
    ' Dinh dang so luong va ngay thang
    ws.Cells(nextRow, 5).NumberFormat = "yyyy-mm-dd"
    ws.Cells(nextRow, 16).NumberFormat = "#,##0"
End Sub

' Ham don dep chuoi so chi giu lai so va dau cham thap phan
Private Function CleanNumberStr(ByVal val As String) As String
    Dim i As Long
    Dim res As String
    Dim c As String
    
    val = Replace(val, ",", "") ' Xoa dau phay phan cach hang nghin (neu co)
    
    For i = 1 To Len(val)
        c = Mid(val, i, 1)
        If IsNumeric(c) Or c = "." Or c = "-" Then
            res = res & c
        End If
    Next i
    
    CleanNumberStr = res
End Function

' Ham tim kiem Sheet Nhap Lieu thong minh khong phu thuoc font chu Unicode
Private Function FindNhapLieuSheet() As Worksheet
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Sheets
        Dim nameLower As String
        nameLower = LCase(ws.Name)
        ' Kiem tra neu ten sheet chua "nh" va "li" (phu hop voi "nhap lieu" hoac "NHAP LIEU" ke ca bi loi font)
        If InStr(nameLower, "nh") > 0 And InStr(nameLower, "li") > 0 Then
            Set FindNhapLieuSheet = ws
            Exit Function
        End If
    Next ws
    ' Lay mac dinh theo CodeName Sheet11 neu khong tim thay
    On Error Resume Next
    Set FindNhapLieuSheet = Sheet11
End Function

' Ham tim kiem Sheet CauHinh thong minh khong phu thuoc font chu Unicode
Private Function FindCauHinhSheet() As Worksheet
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Sheets
        Dim nameLower As String
        nameLower = LCase(ws.Name)
        ' Kiem tra neu chua "cauhinh" hoac "cau hinh"
        If InStr(nameLower, "cauhinh") > 0 Or InStr(nameLower, "cau hinh") > 0 Then
            Set FindCauHinhSheet = ws
            Exit Function
        End If
    Next ws
    ' Lay mac dinh theo CodeName Sheet1 neu khong tim thay
    On Error Resume Next
    Set FindCauHinhSheet = Sheet1
End Function
