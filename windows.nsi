Unicode True
Name "Pulse Deck 2.3"
OutFile "PulseDeck-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Pulse Deck 2.3"
RequestExecutionLevel user
SetCompressor /SOLID lzma
ShowInstDetails show
Page components
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section "Pulse Deck"
 SectionIn RO
 SetOutPath "$INSTDIR"
 File /r "bundle\*"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateDirectory "$SMPROGRAMS\Pulse Deck"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Pulse Deck.lnk" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\launch.py"'
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Auto USB + Wi-Fi.lnk" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\launch.py" --hybrid'
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Direct USB.lnk" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\launch.py" --usb'
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Instructions.lnk" "$INSTDIR\README.txt"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck23" "DisplayName" "Pulse Deck 2.3"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck23" "UninstallString" '"$INSTDIR\Uninstall.exe"'
 Exec '"$INSTDIR\runtime\pythonw.exe" "$INSTDIR\launch.py"'
SectionEnd
Section /o "Start Pulse in the tray when I sign in"
 CreateShortcut "$SMSTARTUP\Pulse Deck.lnk" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\launch.py" --tray'
SectionEnd
Section "Uninstall"
 Delete "$SMSTARTUP\Pulse Deck.lnk"
 !include "remove.nsh"
 Delete "$SMPROGRAMS\Pulse Deck\Pulse Deck.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Auto USB + Wi-Fi.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Direct USB.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Instructions.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Uninstall.lnk"
 RMDir "$SMPROGRAMS\Pulse Deck"
 DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck23"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
SectionEnd
