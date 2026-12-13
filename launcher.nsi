Unicode True
Name "Pulse Deck"
OutFile "bundle\PulseDeck.exe"
Icon "bundle\PulseDeck.ico"
RequestExecutionLevel user
SilentInstall silent
!include "FileFunc.nsh"
Section
 SetOutPath "$EXEDIR"
 ${GetParameters} $0
 Exec '"$EXEDIR\runtime\pythonw.exe" "$EXEDIR\launch.py" $0'
 IfErrors 0 +2
 MessageBox MB_ICONSTOP "Pulse Deck could not start. Reinstall Pulse Deck and try again."
SectionEnd
