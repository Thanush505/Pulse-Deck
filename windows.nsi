Unicode True
Icon "bundle\PulseDeck.ico"
UninstallIcon "bundle\PulseDeck.ico"
Name "Pulse Deck 2.5.2"
OutFile "PulseDeck-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Pulse Deck"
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
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Pulse Deck.lnk" "$INSTDIR\PulseDeck.exe" "" "$INSTDIR\PulseDeck.ico"
 CreateShortcut "$DESKTOP\Pulse Deck.lnk" "$INSTDIR\PulseDeck.exe" "" "$INSTDIR\PulseDeck.ico"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Auto USB + Wi-Fi.lnk" "$INSTDIR\PulseDeck.exe" "--hybrid" "$INSTDIR\PulseDeck.ico"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Direct USB.lnk" "$INSTDIR\PulseDeck.exe" "--usb" "$INSTDIR\PulseDeck.ico"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Instructions.lnk" "$INSTDIR\README.txt" "" "$INSTDIR\PulseDeck.ico"
 CreateShortcut "$SMPROGRAMS\Pulse Deck\Uninstall.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\PulseDeck.ico"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck" "DisplayIcon" "$INSTDIR\PulseDeck.exe"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck" "DisplayName" "Pulse Deck 2.5.2"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck" "UninstallString" '"$INSTDIR\Uninstall.exe"'
 Exec '"$INSTDIR\PulseDeck.exe"'
SectionEnd
Section /o "Start Pulse in the tray when I sign in"
 CreateShortcut "$SMSTARTUP\Pulse Deck.lnk" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\launch.py" --tray' "$INSTDIR\PulseDeck.ico"
SectionEnd
Section "Uninstall"
 Delete "$SMSTARTUP\Pulse Deck.lnk"
 Delete "$DESKTOP\Pulse Deck.lnk"
 !include "remove.nsh"
 Delete "$SMPROGRAMS\Pulse Deck\Pulse Deck.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Auto USB + Wi-Fi.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Direct USB.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Instructions.lnk"
 Delete "$SMPROGRAMS\Pulse Deck\Uninstall.lnk"
 RMDir "$SMPROGRAMS\Pulse Deck"
 DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PulseDeck"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
SectionEnd
