[Setup]
AppId={{7D0B5C0E-9B44-4D2A-A7F1-5A0C5B0B2A91}
AppName=JARVIS AI
AppVersion=1.3.0
DefaultDirName={autopf}\JARVIS AI
DefaultGroupName=JARVIS AI
OutputDir=installer_output
OutputBaseFilename=JARVIS_AI_Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest

[Files]
Source: "dist\JARVIS_AI\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\JARVIS AI"; Filename: "{app}\JARVIS_AI.exe"
Name: "{commondesktop}\JARVIS AI"; Filename: "{app}\JARVIS_AI.exe"

[Run]
Filename: "{app}\JARVIS_AI.exe"; Description: "Launch JARVIS AI"; Flags: postinstall nowait skipifsilent
