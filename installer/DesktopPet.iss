; Installateur de Desktop Pet (Inno Setup 6) - construit par construire.py
; Installation pour l'utilisateur seulement (pas de droits administrateur), desinstallable depuis
; Parametres > Applications. Rien ne se lance avec Windows sans la case a cocher.

#ifndef AppVer
  #define AppVer "0.0.0"
#endif

[Setup]
AppId={{8C2B6C51-3D7A-4E1F-9B57-6A1D2F0C9E31}
AppName=Desktop Pet
AppVersion={#AppVer}
AppVerName=Desktop Pet {#AppVer}
AppPublisher=ethilbalde
AppPublisherURL=https://github.com/ethilbalde/desktop-pet
AppSupportURL=https://github.com/ethilbalde/desktop-pet
AppUpdatesURL=https://github.com/ethilbalde/desktop-pet/releases
DefaultDirName={localappdata}\Programs\DesktopPet
DefaultGroupName=Desktop Pet
DisableProgramGroupPage=yes
DisableDirPage=auto
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=DesktopPet-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=Desktop Pet
UninstallDisplayIcon={app}\DesktopPet.exe
VersionInfoVersion={#AppVer}
VersionInfoProductName=Desktop Pet
VersionInfoDescription=Installateur de Desktop Pet
CloseApplications=no
SetupMutex=DesktopPetSetup

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"
Name: "autostart"; Description: "Lancer Desktop Pet au démarrage de Windows"; Flags: unchecked

[Files]
Source: "..\dist\DesktopPet\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{autoprograms}\Desktop Pet"; Filename: "{app}\DesktopPet.exe"
Name: "{autodesktop}\Desktop Pet"; Filename: "{app}\DesktopPet.exe"; Tasks: desktopicon

[Registry]
; la case « Lancer au demarrage » : la meme cle que le reglage du programme
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "DesktopPet"; ValueData: """{app}\DesktopPet.exe"" --direct"; Tasks: autostart
; a la desinstallation, on retire ce lancement automatique (meme s'il a ete active depuis le programme)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "DesktopPet"; Flags: dontcreatekey uninsdeletevalue

[Run]
Filename: "{app}\DesktopPet.exe"; Description: "Lancer Desktop Pet"; Flags: nowait postinstall

[Code]
const
  PetMutexes = 'Local\AraigneeBureauPet,Local\AraigneeBureauPet_2,Local\AraigneeBureauPet_3';

{ Attend que Desktop Pet soit ferme (mise a jour : il se ferme juste apres avoir lance l'installateur). }
function WaitPetClosed(): Boolean;
var
  i: Integer;
begin
  i := 0;
  while CheckForMutexes(PetMutexes) and (i < 60) do
  begin
    Sleep(250);
    i := i + 1;
  end;
  while CheckForMutexes(PetMutexes) do
  begin
    if SuppressibleMsgBox('Desktop Pet est encore ouvert.' + #13#10 + #13#10 +
       'Ferme-le (clic droit sur l''animal > Quitter, ou Ctrl+Alt+Q), puis clique sur OK.',
       mbInformation, MB_OKCANCEL, IDCANCEL) = IDCANCEL then
    begin
      Result := False;
      exit;
    end;
  end;
  Result := True;
end;

function InitializeSetup(): Boolean;
begin
  Result := WaitPetClosed();
end;

function InitializeUninstall(): Boolean;
begin
  Result := WaitPetClosed();
end;
