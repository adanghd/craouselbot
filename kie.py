"""kie.ai client: createTask + poll for gpt-image-2-text-to-image."""
from __future__ import annotations
import os
import time

import requests

KIE_BASE = 'https://api.kie.ai/api/v1/jobs'


def _auth_headers():
    key = os.environ.get('KIE_API_KEY')
    if not key:
        raise RuntimeError('KIE_API_KEY tidak ada di .env')
    return {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}


def create_image_task(prompt: str, aspect_ratio: str = '3:4', resolution: str = '2K') -> str:
    body = {
        'model': 'gpt-image-2-text-to-image',
        'input': {'prompt': prompt, 'aspect_ratio': aspect_ratio, 'resolution': resolution},
    }
    r = requests.post(f'{KIE_BASE}/createTask', headers=_auth_headers(), json=body, timeout=30)
    j = r.json()
    if not r.ok or j.get('code') != 200:
        raise RuntimeError(f'createTask gagal: {r.status_code} {j}')
    return j['data']['taskId']


def get_task(task_id: str) -> dict:
    r = requests.get(f'{KIE_BASE}/recordInfo', params={'taskId': task_id},
                     headers=_auth_headers(), timeout=30)
    j = r.json()
    if not r.ok or j.get('code') != 200:
        raise RuntimeError(f'recordInfo gagal: {r.status_code} {j}')
    return j['data']


def poll_task(task_id: str, interval_s: float = 4.0, timeout_s: float = 8 * 60.0) -> list:
    import json
    start = time.time()
    while time.time() - start < timeout_s:
        data = get_task(task_id)
        state = data.get('state')
        if state == 'success':
            try:
                result = json.loads(data.get('resultJson') or '{}')
            except Exception:
                result = {}
            urls = result.get('resultUrls') or []
            if not urls:
                raise RuntimeError(f'Task {task_id} sukses tapi resultUrls kosong')
            return urls
        if state == 'fail':
            raise RuntimeError(f"Task {task_id} gagal: {data.get('failMsg') or data.get('failCode') or 'unknown'}")
        time.sleep(interval_s)
    raise TimeoutError(f'Task {task_id} timeout setelah {timeout_s}s')


def generate_image(prompt: str, aspect_ratio: str = '3:4', resolution: str = '2K') -> dict:
    task_id = create_image_task(prompt, aspect_ratio, resolution)
    urls = poll_task(task_id)
    return {'task_id': task_id, 'url': urls[0], 'urls': urls}


# Errors yang gak boleh di-retry (auth / config issues, bukan transient)
_PERMANENT_ERROR_HINTS = (
    'unauthorized', 'authentication', '401', '403', 'forbidden',
    'invalid api', 'invalid key', 'api key',
)


def _is_permanent_error(err: Exception) -> bool:
    s = str(err).lower()
    return any(h in s for h in _PERMANENT_ERROR_HINTS)


def generate_image_with_retry(prompt: str, aspect_ratio: str = '3:4', resolution: str = '2K',
                              max_retries: int = 3, on_retry=None) -> dict:
    """Generate image dengan auto-retry buat ngatasin kie.ai 'Internal Error' (~28% rate).

    Backoff exponential: 5s, 10s, 20s. Permanent errors (auth) gak di-retry.
    Returns dict {url, task_id, attempts}. Raises kalau semua retry abis.
    """
    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            task_id = create_image_task(prompt, aspect_ratio, resolution)
            urls = poll_task(task_id)
            return {'url': urls[0], 'task_id': task_id, 'attempts': attempt}
        except Exception as e:
            last_err = e
            if _is_permanent_error(e):
                raise
            if attempt < max_retries:
                if on_retry:
                    try:
                        on_retry(attempt, e)
                    except Exception:
                        pass
                wait = min(5 * (2 ** (attempt - 1)), 30)
                time.sleep(wait)
    raise RuntimeError(f'Gagal setelah {max_retries}× retry. Last error: {last_err}')
