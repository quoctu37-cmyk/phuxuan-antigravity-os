' ============================================================
' MODULE: GOM_SHEET_THD
' Mục đích: Gom dữ liệu từ các sheet điểm tẹc (file PVO & VCL)
'           vào sheet THD theo khoảng ngày lọc
' Tác giả : AI Antigravity
' Ngày    : 22/05/2026
' ============================================================

Option Explicit

' ===========================================================
' SUB CHÍNH: GọI từ nút bấm hoặc chạy trực tiếp
' ===========================================================
Sub GomDuLieu_THD()

    Dim sFolder     As String
    Dim dtStart     As Date
    Dim dtEnd       As Date
    Dim wsOutput    As Worksheet
    Dim wbThis      As Workbook
    Dim sInput      As String

    Set wbThis = ThisWorkbook

    ' -------------------------------------------------------
    ' BƯỚC 1: Chọn thư mục chứa 2 file PVO & VCL
    ' -------------------------------------------------------
    sFolder = ChonThuMuc()
    If sFolder = "" Then
        MsgBox "Bạn chưa chọn thư mục! Dừng thực hiện.", vbExclamation, "Thông báo"
        Exit Sub
    End If

    ' -------------------------------------------------------
    ' BƯỚC 2: Nhập ngày bắt đầu
    ' -------------------------------------------------------
    sInput = InputBox("Nhập NGÀY BẮT ĐẦU (định dạng: dd/mm/yyyy):", "Lọc theo ngày", Format(Date - 30, "dd/mm/yyyy"))
    If sInput = "" Then Exit Sub
    If Not IsDate(sInput) Then
        MsgBox "Ngày bắt đầu không hợp lệ!", vbCritical
        Exit Sub
    End If
    dtStart = CDate(sInput)

    ' -------------------------------------------------------
    ' BƯỚC 3: Nhập ngày kết thúc
    ' -------------------------------------------------------
    sInput = InputBox("Nhập NGÀY KẾT THÚC (định dạng: dd/mm/yyyy):", "Lọc theo ngày", Format(Date, "dd/mm/yyyy"))
    If sInput = "" Then Exit Sub
    If Not IsDate(sInput) Then
        MsgBox "Ngày kết thúc không hợp lệ!", vbCritical
        Exit Sub
    End If
    dtEnd = CDate(sInput)

    If dtEnd < dtStart Then
        MsgBox "Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu!", vbCritical
        Exit Sub
    End If

    ' -------------------------------------------------------
    ' BƯỚC 4: Chuẩn bị sheet THD (xóa cũ, tạo mới)
    ' -------------------------------------------------------
    Set wsOutput = LaySheet_THD(wbThis)

    ' -------------------------------------------------------
    ' BƯỚC 5: Xử lý từng file trong thư mục
    ' -------------------------------------------------------
    Dim sFile As String
    Dim dem As Long
    dem = 0

    Application.ScreenUpdating = False
    Application.DisplayAlerts = False

    sFile = Dir(sFolder & "\*.xls*")
    Do While sFile <> ""
        Dim sTenFile As String
        sTenFile = UCase(sFile)

        ' Chỉ xử lý file có chữ PVO hoặc VCL
        If InStr(sTenFile, "PVO") > 0 Or InStr(sTenFile, "VCL") > 0 Then
            XuLyFile sFolder & "\" & sFile, wsOutput, dtStart, dtEnd
            dem = dem + 1
        End If

        sFile = Dir()
    Loop

    ' -------------------------------------------------------
    ' BƯỚC 6: Định dạng sheet THD
    ' -------------------------------------------------------
    DinhDangSheet wsOutput

    Application.ScreenUpdating = True
    Application.DisplayAlerts = True

    If dem = 0 Then
        MsgBox "Không tìm thấy file nào có tên chứa PVO hoặc VCL trong thư mục!" & vbCrLf & sFolder, vbExclamation
    Else
        MsgBox "✅ Hoàn tất! Đã xử lý " & dem & " file." & vbCrLf & _
               "Từ ngày: " & Format(dtStart, "dd/mm/yyyy") & vbCrLf & _
               "Đến ngày: " & Format(dtEnd, "dd/mm/yyyy") & vbCrLf & _
               "Dữ liệu đã gom vào sheet THD.", vbInformation, "Thành công"
    End If

End Sub

' ===========================================================
' HÀM: Chọn thư mục
' ===========================================================
Function ChonThuMuc() As String
    Dim objShell    As Object
    Dim objFolder   As Object

    Set objShell = CreateObject("Shell.Application")
    Set objFolder = objShell.BrowseForFolder(0, "Chọn thư mục chứa file PVO và VCL:", 0)

    If Not objFolder Is Nothing Then
        ChonThuMuc = objFolder.Self.Path
    Else
        ChonThuMuc = ""
    End If
End Function

' ===========================================================
' HÀM: Lấy hoặc tạo sheet THD
' ===========================================================
Function LaySheet_THD(wbTarget As Workbook) As Worksheet
    Dim ws As Worksheet

    ' Xóa sheet THD cũ nếu có
    For Each ws In wbTarget.Worksheets
        If UCase(ws.Name) = "THD" Then
            ws.Cells.Clear
            Set LaySheet_THD = ws
            Exit Function
        End If
    Next ws

    ' Tạo mới sheet THD
    Set ws = wbTarget.Worksheets.Add(After:=wbTarget.Worksheets(wbTarget.Worksheets.Count))
    ws.Name = "THD"
    Set LaySheet_THD = ws
End Function

' ===========================================================
' SUB: Xử lý từng file Excel (PVO hoặc VCL)
' ===========================================================
Sub XuLyFile(sFilePath As String, wsOut As Worksheet, dtStart As Date, dtEnd As Date)

    Dim wbSrc   As Workbook
    Dim wsSrc   As Worksheet
    Dim sTenFile As String

    ' Lấy tên file (không có đường dẫn và đuôi)
    sTenFile = LayTenFile(sFilePath)

    ' Mở file nguồn ở chế độ ReadOnly
    On Error Resume Next
    Set wbSrc = Workbooks.Open(Filename:=sFilePath, ReadOnly:=True, UpdateLinks:=False)
    On Error GoTo 0

    If wbSrc Is Nothing Then
        MsgBox "Không mở được file: " & sFilePath, vbExclamation
        Exit Sub
    End If

    ' Duyệt qua tất cả sheet (trừ sheet THD nếu có)
    For Each wsSrc In wbSrc.Worksheets
        If UCase(wsSrc.Name) <> "THD" Then
            DocSheet wsSrc, wsOut, sTenFile, wsSrc.Name, dtStart, dtEnd
        End If
    Next wsSrc

    ' Đóng file nguồn không lưu
    wbSrc.Close SaveChanges:=False

End Sub

' ===========================================================
' SUB: Đọc dữ liệu từ 1 sheet và lọc theo ngày
' ===========================================================
Sub DocSheet(wsSrc As Worksheet, wsOut As Worksheet, _
             sTenFile As String, sTenSheet As String, _
             dtStart As Date, dtEnd As Date)

    Dim lastRow     As Long
    Dim lastCol     As Long
    Dim headerRow   As Long
    Dim dataRow     As Long
    Dim outRow      As Long
    Dim iCol        As Long
    Dim cellVal     As Variant
    Dim ngay        As Date
    Dim bDaGhiHeader As Boolean

    ' Tìm hàng header (hàng đầu tiên có dữ liệu)
    headerRow = TimHangHeader(wsSrc)
    If headerRow = 0 Then Exit Sub  ' Sheet trống, bỏ qua

    lastRow = wsSrc.Cells(wsSrc.Rows.Count, 1).End(xlUp).Row
    lastCol = wsSrc.Cells(headerRow, wsSrc.Columns.Count).End(xlToLeft).Column

    If lastRow <= headerRow Then Exit Sub  ' Không có dữ liệu

    ' Tìm hàng cuối cùng của sheet THD để ghi tiếp
    If wsOut.Cells(1, 1).Value = "" Then
        outRow = 1
        bDaGhiHeader = False
    Else
        outRow = wsOut.Cells(wsOut.Rows.Count, 1).End(xlUp).Row + 1
        bDaGhiHeader = True
    End If

    ' Ghi header lần đầu (có thêm cột Tên File & Tên Sheet ở đầu)
    If Not bDaGhiHeader Then
        wsOut.Cells(outRow, 1).Value = "Tên File"
        wsOut.Cells(outRow, 2).Value = "Tên Sheet (Điểm Tẹc)"
        ' Copy header gốc từ cột 3 trở đi
        For iCol = 1 To lastCol
            wsOut.Cells(outRow, iCol + 2).Value = wsSrc.Cells(headerRow, iCol).Value
        Next iCol
        outRow = outRow + 1
    End If

    ' Duyệt từng dòng dữ liệu
    For dataRow = headerRow + 1 To lastRow

        cellVal = wsSrc.Cells(dataRow, 1).Value  ' Cột A = Ngày

        ' Bỏ qua dòng trống hoặc không phải ngày
        If IsEmpty(cellVal) Or cellVal = "" Then GoTo TiepTuc
        If Not IsDate(cellVal) Then GoTo TiepTuc

        ngay = CDate(cellVal)

        ' Lọc theo khoảng ngày
        If ngay >= dtStart And ngay <= dtEnd Then

            ' Ghi tên file và tên sheet vào 2 cột đầu
            wsOut.Cells(outRow, 1).Value = sTenFile
            wsOut.Cells(outRow, 2).Value = sTenSheet

            ' Copy toàn bộ dòng dữ liệu từ cột 3 trở đi
            For iCol = 1 To lastCol
                wsOut.Cells(outRow, iCol + 2).Value = wsSrc.Cells(dataRow, iCol).Value
            Next iCol

            outRow = outRow + 1
        End If

TiepTuc:
    Next dataRow

End Sub

' ===========================================================
' HÀM: Tìm hàng header (dòng đầu tiên có ngày ở cột A)
'       Trả về dòng TRƯỚC dòng có ngày (tức là dòng header)
' ===========================================================
Function TimHangHeader(ws As Worksheet) As Long
    Dim i As Long
    Dim lastRow As Long

    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row

    For i = 1 To lastRow
        If IsDate(ws.Cells(i, 1).Value) Then
            ' Dòng có ngày -> dòng header là dòng trước đó
            If i > 1 Then
                TimHangHeader = i - 1
            Else
                TimHangHeader = 0  ' Không có header, dữ liệu từ dòng 1
            End If
            Exit Function
        End If
    Next i

    TimHangHeader = 0  ' Không tìm thấy dữ liệu ngày
End Function

' ===========================================================
' HÀM: Lấy tên file không có đường dẫn và đuôi
' ===========================================================
Function LayTenFile(sPath As String) As String
    Dim sTen As String
    sTen = Mid(sPath, InStrRev(sPath, "\") + 1)
    ' Bỏ đuôi .xlsx, .xlsm, .xls
    sTen = Left(sTen, InStrRev(sTen, ".") - 1)
    LayTenFile = sTen
End Function

' ===========================================================
' SUB: Định dạng sheet THD sau khi gom xong
' ===========================================================
Sub DinhDangSheet(ws As Worksheet)

    If ws.Cells(1, 1).Value = "" Then Exit Sub

    Dim lastRow As Long
    Dim lastCol As Long
    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    lastCol = ws.Cells(1, ws.Columns.Count).End(xlToLeft).Column

    ' Định dạng dòng header
    With ws.Rows(1)
        .Font.Bold = True
        .Interior.Color = RGB(0, 70, 127)       ' Màu xanh đậm
        .Font.Color = RGB(255, 255, 255)         ' Chữ trắng
        .HorizontalAlignment = xlCenter
        .RowHeight = 22
    Next

    ' Kẻ border toàn bộ dữ liệu
    With ws.Range(ws.Cells(1, 1), ws.Cells(lastRow, lastCol)).Borders
        .LineStyle = xlContinuous
        .Weight = xlThin
        .Color = RGB(180, 180, 180)
    End With

    ' Tô màu xen kẽ các dòng dữ liệu
    Dim i As Long
    For i = 2 To lastRow
        If i Mod 2 = 0 Then
            ws.Rows(i).Interior.Color = RGB(235, 243, 255)  ' Xanh nhạt
        Else
            ws.Rows(i).Interior.Color = RGB(255, 255, 255)  ' Trắng
        End If
    Next i

    ' Tô đậm 2 cột đầu (Tên File & Tên Sheet)
    ws.Columns(1).ColumnWidth = 20
    ws.Columns(2).ColumnWidth = 25
    ws.Columns(1).Font.Bold = True
    ws.Columns(2).Font.Bold = True

    ' AutoFilter
    ws.Rows(1).AutoFilter

    ' AutoFit các cột còn lại
    ws.Columns.AutoFit

    ' Freeze pane (đóng băng dòng header)
    ws.Activate
    ws.Rows(2).Select
    ActiveWindow.FreezePanes = True
    ws.Cells(1, 1).Select

End Sub
