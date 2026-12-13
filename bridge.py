"""Optional wired path. Only used when the user selects Auto USB + Wi-Fi."""
import asyncio
import subprocess


class Bridge:
    def __init__(self):
        self.owned=False
        self.status='Waiting for USB'

    def tick(self):
        try:
            result=subprocess.run(['adb','-d','reverse','--list'],capture_output=True,
                text=True,timeout=4,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if result.returncode:
                self.status='Waiting for one authorized USB device'
                self.owned=False
                return
            mappings=[line.split()[-2:] for line in result.stdout.splitlines()]
            if ['tcp:8766','tcp:8766'] in mappings:
                self.status='USB bridge ready'
                return
            self.owned=False
            result=subprocess.run(['adb','-d','reverse','--no-rebind','tcp:8766','tcp:8766'],
                timeout=4,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            self.owned=result.returncode==0
            self.status='USB bridge ready' if self.owned else 'Port 8766 unavailable'
        except FileNotFoundError:
            self.status='Platform Tools missing · Wi-Fi only'
        except (OSError,subprocess.TimeoutExpired):
            self.status='USB unavailable · retrying'

    async def run(self, stop):
        while not stop.is_set():
            await asyncio.to_thread(self.tick)
            try:
                await asyncio.wait_for(stop.wait(),timeout=5)
            except asyncio.TimeoutError:
                pass
        if self.owned:
            try:
                await asyncio.to_thread(subprocess.run,['adb','-d','reverse','--remove','tcp:8766'],
                    timeout=5,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            except (OSError,subprocess.TimeoutExpired):
                pass
