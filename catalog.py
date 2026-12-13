"""Local, versioned action packs. Packages only describe keyboard shortcuts."""
CATALOG = {
    'Coding desk': {'version':1,'description':'VS Code navigation and editing on Windows',
        'actions':{'Search files':'Ctrl+Shift+F','Toggle sidebar':'Ctrl+B','Jump to line':'Ctrl+G',
                   'Next problem':'Alt+F8','Select occurrences':'Ctrl+F2','Commands':'Ctrl+Shift+P',
                   'Switch editor':'Ctrl+Tab','Go to file':'Ctrl+P','Format code':'Shift+Alt+F'}},

    'Browser essentials': {'version':1, 'description':'Tab navigation and bookmarks',
        'actions':{'Next tab':'Ctrl+Tab','Previous tab':'Ctrl+Shift+Tab','Bookmark':'Ctrl+D'}},
    'Document tools': {'version':1,'description':'Formatting and review',
        'actions':{'Underline':'Ctrl+U','Insert link':'Ctrl+K','Replace text':'Ctrl+H'}},
    'VS Code tools': {'version':1,'description':'Editor commands for Visual Studio Code',
        'actions':{'Command palette':'Ctrl+Shift+P','Quick open':'Ctrl+P','Format document':'Shift+Alt+F'}},
}


def shortcuts(style):
    installed=style['installed']
    recorded=style['recorded']
    if not isinstance(installed,list) or len(installed)>len(CATALOG) or len(set(installed))!=len(installed):
        raise ValueError()
    if not isinstance(recorded,dict) or len(recorded)>32:
        raise ValueError()
    output=dict(recorded)
    for name in installed:
        if name not in CATALOG:
            raise ValueError()
        for label,chord in CATALOG[name]['actions'].items():
            if label in output:
                raise ValueError()
            output[label]=chord
    return output


def guarded(name,description,apps,actions):
    CATALOG[name]=dict(version=1,description=description,apps=apps,actions=actions)


guarded('Excel desk','Navigation and formatting in Excel',['excel.exe'],{
    'Excel table':'Ctrl+T','Excel filters':'Ctrl+Shift+L','Excel format':'Ctrl+1',
    'Excel fill down':'Ctrl+D','Excel fill right':'Ctrl+R','Excel bold':'Ctrl+B',
    'Excel find':'Ctrl+F','Excel replace':'Ctrl+H','Excel save':'Ctrl+S'})
guarded('Slide desk','Build and review PowerPoint slides',['powerpnt.exe'],{
    'New slide':'Ctrl+M','Duplicate object':'Ctrl+D','Group objects':'Ctrl+G',
    'Ungroup objects':'Ctrl+Shift+G','Start here':'Shift+F5','Slide print':'Ctrl+P',
    'Slide find':'Ctrl+F','Slide save':'Ctrl+S','Slide undo':'Ctrl+Z'})
guarded('Tab desk','Windows browser tab controls',['chrome.exe','msedge.exe','firefox.exe'],{
    'Tab back':'Ctrl+Shift+Tab','Tab forward':'Ctrl+Tab','Tab create':'Ctrl+T',
    'Tab reopen':'Ctrl+Shift+T','First tab':'Ctrl+1','Last tab':'Ctrl+9',
    'Focus address':'Ctrl+L','Tab reload':'Ctrl+R','Tab search text':'Ctrl+F'})
guarded('Code navigation','VS Code navigation and refactoring',['code.exe'],{
    'Code symbol':'Ctrl+Shift+O','Code references':'Shift+F12','Code implementation':'Ctrl+F12',
    'Code duplicate line':'Shift+Alt+Down','Code move up':'Alt+Up','Code move down':'Alt+Down',
    'Code select matches':'Ctrl+Shift+L','Code explorer':'Ctrl+Shift+E','Code save':'Ctrl+S'})
guarded('Teams meeting','Toggle microphone, camera or hand in the focused Teams meeting',['ms-teams.exe','teams.exe'],{
    'Teams mic':'Ctrl+Shift+M','Teams camera':'Ctrl+Shift+O','Teams hand':'Ctrl+Shift+K'})
guarded('Zoom meeting','Toggle microphone, camera or hand in the focused Zoom meeting',['zoom.exe'],{
    'Zoom mic':'Alt+A','Zoom camera':'Alt+V','Zoom hand':'Alt+Y'})


def guards(style):
    return {action:tuple(CATALOG[key]['apps']) for key in style['installed']
            if 'apps' in CATALOG[key] for action in CATALOG[key]['actions']}

guarded('Explorer navigation','Navigate File Explorer windows and tabs',['explorer.exe'],{
    'Explorer back':'Alt+Left','Explorer parent':'Alt+Up','Explorer forward':'Alt+Right',
    'Explorer address':'Ctrl+L','Explorer search':'Ctrl+F','Explorer refresh':'Ctrl+R',
    'Explorer window':'Ctrl+N','Explorer folder':'Ctrl+Shift+N','Explorer preview':'Alt+P'})
guarded('Notepad editing','Editing shortcuts for Windows Notepad',['notepad.exe'],{
    'Note find':'Ctrl+F','Note replace':'Ctrl+H','Note go to':'Ctrl+G',
    'Note copy':'Ctrl+C','Note paste':'Ctrl+V','Note select all':'Ctrl+A',
    'Note undo':'Ctrl+Z','Note save':'Ctrl+S','Note open':'Ctrl+O'})
