"""Read Windows playback metadata only while a Now playing tile is configured."""
import asyncio
import base64
import io
import threading
import time
from PIL import Image


def cover(raw):
    if not 0<len(raw)<=2_000_000:
        return ''
    with Image.open(io.BytesIO(raw),formats=['JPEG','PNG']) as image:
        if image.width*image.height>8_000_000:
            return ''
        image.thumbnail((128,128))
        out=io.BytesIO()
        image.convert('RGB').save(out,'JPEG',quality=78)
        return base64.b64encode(out.getvalue()).decode()


async def current():
    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as Manager
    from winrt.windows.storage.streams import DataReader
    session=(await Manager.request_async()).get_current_session()
    if not session:
        return {}
    props=await session.try_get_media_properties_async()
    info=dict(title=(props.title or '')[:96],artist=(props.artist or '')[:80])
    try:
        if props.thumbnail:
            stream=await props.thumbnail.open_read_async()
            try:
                n=stream.size
                if 0<n<=2_000_000:
                    reader=DataReader(stream.get_input_stream_at(0))
                    try:
                        raw=bytearray(await reader.load_async(n))
                        reader.read_bytes(raw)
                        info['cover']=cover(raw)
                    finally:
                        reader.close()
            finally:
                stream.close()
    except Exception:
        pass
    return info


class Playback:
    def __init__(self,demo):
        self.demo=demo
        self.info={}
        self.next=0
        self.thread=None

    def refresh(self):
        try:
            self.info=asyncio.run(asyncio.wait_for(current(),3))
        except Exception:
            self.info={}

    def read(self):
        if self.demo:
            return dict(title='Demo track',artist='Pulse Deck')
        now=time.monotonic()
        if now>=self.next and (not self.thread or not self.thread.is_alive()):
            self.next=now+5
            self.thread=threading.Thread(target=self.refresh,daemon=True)
            self.thread.start()
        return self.info
