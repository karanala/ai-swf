"""Install or remove the signed-in Mac user's local workspace LaunchAgent."""
import os,plistlib,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LABEL='local.teamingneers.workspace'
DOMAIN='gui/'+str(os.getuid())
SERVICE=DOMAIN+'/'+LABEL
PLIST=Path.home()/'Library/LaunchAgents'/(LABEL+'.plist')

HELPER=Path.home()/'Library/Application Support/Teamingneers/Teamingneers Sync.app/Contents/MacOS/TeamingneersSync'
DIRECT=['/usr/bin/python3','-I','-B',str(ROOT/'prototype/local.py')]

def config():
    return dict(Label=LABEL,ProgramArguments=[str(HELPER),*DIRECT,'--watch'],
                RunAtLoad=True,KeepAlive=True,ThrottleInterval=15,ExitTimeOut=30,
                ProcessType='Background',StandardErrorPath=str(Path.home()/'Library/Logs/Teamingneers-workspace.log'),
                EnvironmentVariables=dict(PATH='/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin'))

def install(remove=False):
    if not remove and not HELPER.is_file():
        raise SystemExit('Register the local sync login helper before the workspace.')
    launch='/bin/launchctl'
    if PLIST.exists():
        if plistlib.loads(PLIST.read_bytes())['ProgramArguments'] not in (DIRECT,config()['ProgramArguments']):
            raise SystemExit('Another workspace owns this registration.')
        subprocess.run([launch,'bootout',SERVICE],stderr=subprocess.DEVNULL)
    if remove:
        PLIST.unlink(missing_ok=True)
        return
    PLIST.parent.mkdir(parents=True,exist_ok=True)
    PLIST.write_bytes(plistlib.dumps(config()))
    subprocess.run([launch,'bootstrap',DOMAIN,str(PLIST)],check=True)
    print('Registered '+SERVICE)

if __name__=='__main__':
    if sys.argv[1:] not in (['install'],['remove']):raise SystemExit('Use install or remove')
    install(sys.argv[1]=='remove')
