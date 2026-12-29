Attribute VB_Name = "Base64Helper"

' =====================================================================
' Module: Base64Helper
' Chuc nang: Chuyen doi file hinh anh sang chuoi Base64 de gui qua API
' Khong yeu cau thu vien ngoai, su dung cac doi tuong Windows co san
' Viet bang tieng Viet khong dau de tranh loi font chu (Unicode/ANSI)
' =====================================================================

Option Explicit

' Ham chinh chuyen doi file anh sang chuoi Base64
Public Function FileToBase64(ByVal filePath As String) As String
    Dim stream As Object
    Dim xmlDoc As Object
    Dim xmlNode As Object
    Dim bytes() As Byte
    
    On Error GoTo ErrorHandler
    
    ' 1. Khoi tao ADODB.Stream de doc file nhi phan (Binary)
    Set stream = CreateObject("ADODB.Stream")
    stream.Type = 1 ' adTypeBinary
    stream.Open
    stream.LoadFromFile filePath
    bytes = stream.Read
    stream.Close
    
    ' 2. Khoi tao MSXML2.DOMDocument de ma hoa Base64
    Set xmlDoc = CreateObject("MSXML2.DOMDocument.6.0")
    Set xmlNode = xmlDoc.createElement("base64")
    xmlNode.DataType = "bin.base64"
    xmlNode.nodeTypedValue = bytes
    
    ' 3. Lay chuoi Base64 ket qua (don dep cac ky tu xuong dong)
    Dim base64Str As String
    base64Str = xmlNode.Text
    base64Str = Replace(base64Str, vbLf, "")
    base64Str = Replace(base64Str, vbCr, "")
    base64Str = Replace(base64Str, vbTab, "")
    base64Str = Replace(base64Str, " ", "")
    
    FileToBase64 = base64Str
    
    ' Giai phong bo nho
    Set stream = Nothing
    Set xmlNode = Nothing
    Set xmlDoc = Nothing
    Exit Function

ErrorHandler:
    MsgBox "Loi khi chuyen doi anh sang Base64: " & Err.Description, vbCritical, "Loi Ma Hoa Anh"
    FileToBase64 = ""
    On Error Resume Next
    If Not stream Is Nothing Then stream.Close
    Set stream = Nothing
    Set xmlNode = Nothing
    Set xmlDoc = Nothing
End Function
