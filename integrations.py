"""Optional local integrations, limited to named playback and OBS operations."""
import asyncio
import base64
import hashlib
import secrets

from aiohttp import ClientSession

SPOTIFY = {'Spotify play/pause': 'try_toggle_play_pause_async',
           'Spotify next': 'try_skip_next_async', 'Spotify previous': 'try_skip_previous_async'}
OBS = {'OBS start recording':'StartRecord', 'OBS stop recording':'StopRecord',
       'OBS pause recording':'PauseRecord', 'OBS resume recording':'ResumeRecord',
       'OBS transition':'TriggerStudioModeTransition', 'OBS replay':'SaveReplayBuffer'}


async def spotify(action, manager=None):
    if manager is None:
        from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager
        manager = await GlobalSystemMediaTransportControlsSessionManager.request_async()
    for session in manager.get_sessions():
        if 'spotify' in session.source_app_user_model_id.lower():
            if await getattr(session, SPOTIFY[action])():
                return
    raise ValueError('Start playback in Spotify for Windows')


def digest(text):
    return base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()


async def obs(action, password, port=4455):
    async with ClientSession() as client:
        async with client.ws_connect(f'ws://127.0.0.1:{port}', max_msg_size=65536) as ws:
            hello = await ws.receive_json()
            if hello['op'] != 0:
                raise ValueError()
            identify = dict(rpcVersion=1, eventSubscriptions=0)
            challenge = hello['d'].get('authentication')
            if challenge:
                secret = digest(password + challenge['salt'])
                identify['authentication'] = digest(secret + challenge['challenge'])
            await ws.send_json(dict(op=1, d=identify))
            if (await ws.receive_json())['op'] != 2:
                raise ValueError()
            uid = secrets.token_hex(8)
            await ws.send_json(dict(op=6, d=dict(requestId=uid, requestType=OBS[action])))
            response = await ws.receive_json()
            if (response['op'] != 7 or response['d']['requestId'] != uid
                    or not response['d']['requestStatus']['result']):
                raise ValueError()


def dispatch(action, password):
    if action in OBS and password is None:
        raise ValueError('Enable OBS in Studio')
    async def perform():
        return await asyncio.wait_for(obs(action, password) if action in OBS else spotify(action), 3)
    try:
        asyncio.run(perform())
    except Exception as exc:
        raise ValueError('Check OBS settings' if action in OBS else 'Start Spotify playback') from exc
