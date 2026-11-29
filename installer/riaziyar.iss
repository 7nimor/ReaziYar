#define MyAppName "Riaziyar"
#define MyAppNameFa "ریاضی‌یار ششم"
#define MyAppVersion "1.0"
#define MyAppPublisher "Nima Orangui"
#define MyAppExeName "Riaziyar.exe"

[Setup]
AppId={{A7C3E2F1-9B4D-4E8A-91C2-6D5F0B8A1E33}
AppName={#MyAppNameFa}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/7nimor/ReaziYar
DefaultDirName={localappdata}\Riaziyar
DefaultGroupName={#MyAppNameFa}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=Riaziyar-Setup
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
WizardSizePercent=120
InfoBeforeFile=about-fa.txt
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
DisableWelcomePage=no
AllowNoIcons=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: checkedonce

[Files]
Source: "..\dist\Riaziyar\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\assets\fonts\Vazirmatn-Regular.ttf"; DestDir: "{app}\fonts"; Flags: ignoreversion
Source: "..\assets\fonts\Vazirmatn-Bold.ttf"; DestDir: "{app}\fonts"; Flags: ignoreversion
Source: "..\assets\fonts\Vazirmatn.ttf"; DestDir: "{app}\fonts"; Flags: ignoreversion
Source: "..\assets\fonts\Vazirmatn-Regular.ttf"; DestDir: "{userfonts}"; FontInstall: "Vazirmatn Regular"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "..\assets\fonts\Vazirmatn-Bold.ttf"; DestDir: "{userfonts}"; FontInstall: "Vazirmatn Bold"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "..\assets\fonts\Vazirmatn.ttf"; DestDir: "{userfonts}"; FontInstall: "Vazirmatn"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "..\assets\stickers\*"; DestDir: "{app}\assets\stickers"; Flags: ignoreversion
Source: "..\assets\logo.png"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "..\assets\app.ico"; DestDir: "{app}\assets"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppNameFa}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppNameFa}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppNameFa}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Riaziyar"; Flags: nowait postinstall skipifsilent

[Code]
function InitializeSetup(): Boolean;
begin
  MsgBox(
    'این محصول حاصل تلاش معلم کلاس ششم مدرسه شهید نیک‌نژاد ناحیه ۴ کرج، نیما اورنگی تهیه شده است.',
    mbInformation, MB_OK);
  Result := True;
end;
