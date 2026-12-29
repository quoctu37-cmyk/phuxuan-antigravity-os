Attribute VB_Name = "GeminiClient"

' =====================================================================
' Module: GeminiClient
' Chuc nang: Gui du lieu anh va Prompt toi Gemini API va nhan ket qua
' Su dung MSXML2.ServerXMLHTTP.6.0 co san trong Windows (Late Binding)
' Viet bang tieng Viet khong dau de tranh loi font chu (Unicode/ANSI)
' =====================================================================

Option Explicit

' Ham gui anh va prompt den Gemini API va nhan chuoi ket qua
Public Function QueryGeminiAPI(ByVal apiKey As String, ByVal base64Image As String, ByVal mimeType As String, ByVal customPrompt As String) As String
    Dim http As Object
    Dim url As String
    Dim payload As String
    Dim responseText As String
    Dim cleanPrompt As String
    
    On Error GoTo ErrorHandler
    
    ' 1. Khoi tao doi tuong HTTP (su dung ServerXMLHTTP de on dinh)
    Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
    
    ' 2. Dinh nghia endpoint API (Su dung model gemini-2.5-flash)
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=" & apiKey
    
    ' 3. Chuan bi prompt gui kem
    If Trim(customPrompt) = "" Then
        cleanPrompt = GetDefaultPrompt()
    Else
        cleanPrompt = customPrompt
    End If
    
    ' 4. Xay dung chuoi JSON Payload thu cong de tranh thu vien ngoai
    payload = "{""contents"":[{""parts"":[" & _
              "{""text"":""" & EscapeJson(cleanPrompt) & """}," & _
              "{""inlineData"":{""mimeType"":""" & mimeType & """,""data"":""" & base64Image & """}}" & _
              "]}]}"
              
    ' 5. Thiet lap Request
    http.Open "POST", url, False ' Dong bo
    http.setRequestHeader "Content-Type", "application/json"
    
    ' 6. Gui Request
    Application.StatusBar = "Dang gui du lieu anh den Gemini AI (Vui long doi)..."
    http.send payload
    
    ' 7. Kiem tra trang thai phan hoi
    If http.Status <> 200 Then
        QueryGeminiAPI = "ERROR: API tra ve ma loi " & http.Status & " - " & http.responseText
        Application.StatusBar = False
        Set http = Nothing
        Exit Function
    End If
    
    ' 8. Phan tich van ban phan hoi JSON va trich xuat noi dung
    responseText = http.responseText
    QueryGeminiAPI = ExtractTextFromJson(responseText)
    
    Application.StatusBar = False
    Set http = Nothing
    Exit Function

ErrorHandler:
    QueryGeminiAPI = "ERROR: Loi ket noi API: " & Err.Description
    Application.StatusBar = False
    Set http = Nothing
End Function

' Ham ma hoa chuoi an toan cho JSON (escape cac ky tu dac biet)
Private Function EscapeJson(ByVal text As String) As String
    Dim s As String
    s = text
    s = Replace(s, "\", "\\")
    s = Replace(s, """", "\""")
    s = Replace(s, vbCrLf, "\n")
    s = Replace(s, vbLf, "\n")
    s = Replace(s, vbCr, "\n")
    s = Replace(s, vbTab, "\t")
    EscapeJson = s
End Function

' Ham tu thiet ke boc tach chuoi JSON sieu nhe va chinh xac
Public Function ExtractTextFromJson(ByVal json As String) As String
    Dim searchStr As String
    searchStr = """text"": """
    
    Dim startPos As Long
    startPos = InStr(json, searchStr)
    If startPos = 0 Then
        ' Thu tim kiem voi khoang trang khac
        searchStr = """text"" : """
        startPos = InStr(json, searchStr)
    End If
    
    If startPos = 0 Then
        ExtractTextFromJson = json
        Exit Function
    End If
    
    startPos = startPos + Len(searchStr)
    
    ' Tim vi tri dau nhay kep dong (bo qua cac dau nhay bi escape dang \")
    Dim endPos As Long
    endPos = startPos
    
    Do While endPos <= Len(json)
        Dim char As String
        char = Mid(json, endPos, 1)
        If char = """" Then
            ' Kiem tra ky tu truoc do co phai la gach cheo nguoc (\) khong
            If Mid(json, endPos - 1, 1) <> "\" Then
                Exit Do
            End If
        End If
        endPos = endPos + 1
    Loop
    
    If endPos > Len(json) Then
        ExtractTextFromJson = json
        Exit Function
    End If
    
    Dim extractedText As String
    extractedText = Mid(json, startPos, endPos - startPos)
    
    ' Giai ma (Unescape) chuoi van ban nhan duoc
    extractedText = Replace(extractedText, "\n", vbCrLf)
    extractedText = Replace(extractedText, "\""", """")
    extractedText = Replace(extractedText, "\\", "\")
    extractedText = Replace(extractedText, "\t", vbTab)
    
    ' Don dep ky tu thua neu co (Gemini boc code block trong markdown ```text)
    extractedText = Replace(extractedText, "```text", "")
    extractedText = Replace(extractedText, "```", "")
    
    ExtractTextFromJson = Trim(extractedText)
End Function

' Prompt mac dinh duoc thiet ke rieng toi uu hoa cho Nhap Xuat Ton Vat Tu (Viet bang tieng Viet khong dau tranh loi font)
Public Function GetDefaultPrompt() As String
    Dim prompt As String
    prompt = "Ban la tro ly ao trich xuat du lieu vat tu chuyen nghiep." & vbCrLf & _
             "Nhiem vu: Hay doc ky anh chup phieu (nhap kho, xuat kho, giao hang, hoa don...) duoc gui kem va trich xuat du lieu cua phieu nay thanh cau truc van ban thuan tuy theo dinh dang chinh xac ben duoi." & vbCrLf & vbCrLf & _
             "Yeu cau dinh dang dau ra PHAI dung 100% cau truc nay:" & vbCrLf & _
             "[VOUCHER]" & vbCrLf & _
             "SoPhieu: [So chung tu trich xuat tu anh, vi du: N0012 hoac X0256. Neu khong thay so chung tu, hay tu danh ma theo dang N_YYYYMMDD_HHMM hoac X_YYYYMMDD_HHMM tuy theo loai phieu nhap hay xuat]" & vbCrLf & _
             "Ngay: [Ngay thang chung tu dang YYYY-MM-DD, vi du: 2025-01-06. Neu khong co nam, gia dinh nam hien tai 2025]" & vbCrLf & _
             "NguoiGiaoNhan: [Ten nguoi hoac don vi giao nhan hang hoa, vi du: Nguyen Quoc Viet]" & vbCrLf & _
             "DienGiai: [Tom tat noi dung giao dich ngan gon, vi du: Nhap kho vat tu, Xuat cho doi sua chua...]" & vbCrLf & _
             "MaHangMuc: [Ma hang muc neu co, vi du: HM002. Neu khong co de trong]" & vbCrLf & _
             "TenHangMuc: [Ten hang muc neu co, vi du: Vat tu sua chua. Neu khong co de trong]" & vbCrLf & _
             "[ITEMS]" & vbCrLf & _
             "MaVatTu: [Ma hang hoa tu anh, vi du: t30, loc1183, P8813. Neu khong co ma thi hay de trong] | TenVatTu: [Ten hang hoa chinh xac, vi du: Dau cau t30] | DonViTinh: [DVT, vi du: Lit, Cai, Bo, Kg...] | SoLuong: [Chi ghi so luong dang so, vi du: 20] | GhiChu: [Mo ta them neu co]" & vbCrLf & _
             "[END]" & vbCrLf & vbCrLf & _
             "Chu y:" & vbCrLf & _
             "- Khong them bat ky loi binh luan, markdown (nhu ```text), hay van ban giai thich nao khac ngoai cau truc tren." & vbCrLf & _
             "- Neu phieu co nhieu dong vat tu, hay liet ke day du tung dong duoi the [ITEMS]. Moi vat tu tren 1 dong." & vbCrLf & _
             "- Dam bao so luong chi chua so thuan tuy (vi du: ghi '20', khong ghi '20 Lit')." & vbCrLf & _
             "- Hay tu phan tich tinh chat cua phieu: neu la phieu nhap kho, phieu giao hang cua NCC giao cho don vi thi SoPhieu co tien to N. Neu la phieu xuat kho, phieu cap phat vat tu cho doi sua chua thi SoPhieu co tien to X."
             
    GetDefaultPrompt = prompt
End Function
