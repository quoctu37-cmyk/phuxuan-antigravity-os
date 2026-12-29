Attribute VB_Name = "VNDHelper"

Option Explicit

' =====================================================================
' Module: VNDHelper
' Chuc nang: Doc so thanh chu tieng Viet co dau (VND)
' Hoat dong doc lap, khong yeu cau lien ket den file ngoai
' Su dung ChrW de tranh loi font chu hoac ma hoa khi copy/import
' =====================================================================

Public Function VND(ByVal MyNumber As Double) As String
    Dim strNumber As String
    Dim result As String
    Dim i As Integer
    Dim lenNum As Integer
    
    On Error GoTo ErrorHandler
    
    ' Lay gia tri tuyet doi va lam tron so
    MyNumber = Round(Abs(MyNumber), 0)
    
    If MyNumber = 0 Then
        VND = "Kh" & ChrW(244) & "ng " & ChrW(273) & "ng"
        Exit Function
    End If
    
    strNumber = Format(MyNumber, "0")
    lenNum = Len(strNumber)
    
    ' Them cac ky tu "0" phia truoc de chia het cho 3
    Dim padLen As Integer
    padLen = (3 - (lenNum Mod 3)) Mod 3
    strNumber = String(padLen, "0") & strNumber
    lenNum = Len(strNumber)
    
    Dim numGroups As Integer
    numGroups = lenNum / 3
    
    result = ""
    
    For i = 1 To numGroups
        Dim groupStr As String
        groupStr = Mid(strNumber, (i - 1) * 3 + 1, 3)
        
        If groupStr <> "000" Then
            Dim groupWords As String
            ' Nhom dau tien khong can doc chu "Khong Tram" neu digit1 = 0
            groupWords = ReadGroup3Digits(groupStr, (i = 1))
            
            ' Them don vi nghin, trieu, ty
            Dim unitWord As String
            Dim unitIdx As Integer
            unitIdx = numGroups - i + 1
            
            Select Case unitIdx
                Case 2
                    unitWord = " ngh" & ChrW(236) & "n" ' nghìn
                Case 3
                    unitWord = " tri" & ChrW(7879) & "u" ' triệu
                Case 4
                    unitWord = " t" & ChrW(7927) ' tỷ
                Case 5
                    unitWord = " ngh" & ChrW(236) & "n t" & ChrW(7927) ' nghìn tỷ
                Case Else
                    unitWord = ""
            End Select
            
            result = result & groupWords & unitWord
        End If
    Next i
    
    ' Don dep khoang trang du thua
    result = Trim(result)
    
    ' Viet hoa chu cai dau tien cua ket qua
    If Len(result) > 0 Then
        result = UCase(Left(result, 1)) & Mid(result, 2)
    End If
    
    VND = result
    Exit Function
    
ErrorHandler:
    VND = "Loi doc so: " & Err.Description
End Function

Private Function ReadGroup3Digits(ByVal group As String, ByVal isFirstGroup As Boolean) As String
    Dim digit1 As Integer, digit2 As Integer, digit3 As Integer
    digit1 = Val(Mid(group, 1, 1))
    digit2 = Val(Mid(group, 2, 1))
    digit3 = Val(Mid(group, 3, 1))
    
    Dim words(0 To 9) As String
    words(0) = " kh" & ChrW(244) & "ng" ' không
    words(1) = " m" & ChrW(7897) & "t" ' một
    words(2) = " hai"
    words(3) = " ba"
    words(4) = " b" & ChrW(7889) & "n" ' bốn
    words(5) = " n" & ChrW(259) & "m" ' năm
    words(6) = " s" & ChrW(225) & "u" ' sáu
    words(7) = " b" & ChrW(7843) & "y" ' bảy
    words(8) = " t" & ChrW(225) & "m" ' tám
    words(9) = " ch" & ChrW(237) & "n" ' chín
    
    Dim res As String
    res = ""
    
    ' 1. Hang tram
    If Not (isFirstGroup And digit1 = 0) Then
        res = res & words(digit1) & " tr" & ChrW(259) & "m" ' trăm
    End If
    
    ' 2. Hang chuc
    If digit2 = 0 Then
        If digit3 <> 0 And Not (isFirstGroup And digit1 = 0) Then
            res = res & " l" & ChrW(7867) ' lẻ
        End If
    ElseIf digit2 = 1 Then
        res = res & " m" & ChrW(432) & ChrW(7901) & "i" ' mười
    Else
        res = res & words(digit2) & " m" & ChrW(432) & ChrW(417) & "i" ' mươi
    End If
    
    ' 3. Hang don vi
    If digit3 <> 0 Then
        If digit3 = 1 And digit2 > 1 Then
            res = res & " m" & ChrW(7889) & "t" ' mốt (ví dụ: hai mươi mốt)
        ElseIf digit3 = 5 And digit2 > 0 Then
            res = res & " l" & ChrW(259) & "m" ' lăm (ví dụ: mười lăm)
        Else
            res = res & words(digit3)
        End If
    End If
    
    ReadGroup3Digits = res
End Function
