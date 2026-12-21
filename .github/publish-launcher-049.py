import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
import zlib

REPO = 'Felsoria/felsoria-legion-downloads'
RELEASE_ID = 489905911
TAG = 'repack-v1.1-localization'
R3 = 'Felsoria-Repack-V1.1-Developer-Data-R3.zip'
R4 = 'Felsoria-Repack-V1.1-Developer-Data-R4.zip'
SMALL = 'Felsoria-Legion-V1.1-Launcher-V0.5.49.zip'
FULL = 'Felsoria-Legion-V1.1-Launcher-V0.5.49-Full.zip'
CORE = 'Felsoria-Launcher-V0.5.49.exe'
MARKER = 'Felsoria-Launcher-V0.5.49-publication-ready.json'
EXPECTED = {
    R3: '9ba1ebfd575065af68283cd64ae225b203da5a2582eecf09e924192fade0fae2',
    R4: '1a8150b8634f3bc1308785e4f9b7a808a5b5de6853923c4e1a6cc5f04bbeed24',
    SMALL: '0d5ec75b4a2ba245b70b7cae9f5a2292cc771056972d6154c9ebe59a50d97ccd',
    FULL: 'c0021c7112cfd4af3927e61923910d64761c96e1721af9e45fddfab5d2026082',
    CORE: '1e321fae61ef0c3cf9a468cb556f09750a872a48e7387c47ca6739094e75247b',
}
OLD_ASSETS = {
    914876885: 'Felsoria-Legion-V1.1-Launcher-V0.5.47-Full.zip',
    915227465: 'Felsoria-Legion-V1.1-Launcher-V0.5.48-Full.zip',
    915227398: 'Felsoria-Legion-V1.1-Launcher-V0.5.48.zip',
}
LAYOUT = {'header': 'UEsDBBQAAAAAAIJglV1BsoS4LW4ZES1uGRFEAAAARmVsc29yaWEtTGF1bmNoZXItVjAuNS40OS9GZWxzb3JpYS1SZXBhY2stVjEuMS1EZXZlbG9wZXItRGF0YS1SNC56aXA=', 'tail': 'UEsBAhQDFAAAAAgA9mCVXRcQMCCsYkIAAK5CAC8AAAAAAAAAAAAAAKSBAAAAAEZlbHNvcmlhLUxhdW5jaGVyLVYwLjUuNDkvRmVsc29yaWEtTGF1bmNoZXIuZXhlUEsBAhQDFAAAAAgA9mCVXcWL8nxfAQAAWAIAACMAAAAAAAAAAAAAAIAB+WJCAEZlbHNvcmlhLUxhdW5jaGVyLVYwLjUuNDkvUkVBRE1FLm1kUEsBAhQDFAAAAAAAgmCVXUGyhLgtbhkRLW4ZEUQAAAAAAAAAAAAAAKSBmWRCAEZlbHNvcmlhLUxhdW5jaGVyLVYwLjUuNDkvRmVsc29yaWEtUmVwYWNrLVYxLjEtRGV2ZWxvcGVyLURhdGEtUjQuemlwUEsFBgAAAAADAAMAIAEAACjTWxEAAA=='}
ROOT = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / 'felsoria-publish-049'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def api(path, method='GET', value=None):
    request = urllib.request.Request('https://api.github.com/repos/' + REPO + '/' + path,
        data=None if value is None else json.dumps(value).encode(), method=method,
        headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                 'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
        return json.loads(body) if body else None


def download(url, name, destination=None):
    for attempt in range(5):
        try:
            h = hashlib.sha256()
            with urllib.request.urlopen(url, timeout=120) as response:
                output = destination.open('wb') if destination else None
                try:
                    while block := response.read(1 << 20):
                        h.update(block)
                        if output:
                            output.write(block)
                finally:
                    if output:
                        output.close()
            assert h.hexdigest() == EXPECTED[name], (name, h.hexdigest())
            print('PUBLIC_SHA256_VERIFIED', name, h.hexdigest(), flush=True)
            return
        except (urllib.error.HTTPError, urllib.error.URLError):
            if attempt == 4:
                raise
            time.sleep(3)


def build_r4():
    changes = []
    for table, base, column, english, count in [
        ('quest_offer_reward_locale', 'quest_offer_reward', 'OfferRewardText', 'RewardText', 43),
        ('quest_request_items_locale', 'quest_request_items', 'CompletionText', 'CompletionText', 12),
    ]:
        before = f'BINARY `{column}` = (SELECT BINARY `{english}` FROM `{base}` WHERE `{base}`.`ID` = `{table}`.`ID`)'.encode()
        after = f'(`{table}`.`ID`, BINARY `{column}`) IN (SELECT `ID`, BINARY `{english}` FROM `{base}`)'.encode()
        changes.append([before, after, count, 0])
    with zipfile.ZipFile(ROOT / R3) as original, zipfile.ZipFile(ROOT / R4, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as result:
        for entry in original.infolist():
            with original.open(entry) as source, result.open(entry.filename, 'w') as destination:
                if entry.filename == 'SQL/World.sql':
                    for line in source:
                        for change in changes:
                            before, after, expected, actual = change
                            change[3] += line.count(before)
                            line = line.replace(before, after)
                        destination.write(line)
                else:
                    shutil.copyfileobj(source, destination)
    assert all(expected == actual for before, after, expected, actual in changes)
    assert digest(ROOT / R4) == EXPECTED[R4]


def build_full():
    with zipfile.ZipFile(ROOT / SMALL) as archive:
        prefix_length = archive.start_dir
    with (ROOT / FULL).open('wb') as destination:
        with (ROOT / SMALL).open('rb') as source:
            destination.write(source.read(prefix_length))
        destination.write(base64.b64decode(LAYOUT['header']))
        with (ROOT / R4).open('rb') as source:
            shutil.copyfileobj(source, destination)
        destination.write(base64.b64decode(LAYOUT['tail']))
    assert digest(ROOT / FULL) == EXPECTED[FULL]
    with zipfile.ZipFile(ROOT / FULL) as archive:
        assert len(archive.infolist()) == 3 and archive.testzip() is None


def upload(path, expected):
    for asset in api(f'releases/{RELEASE_ID}/assets?per_page=100'):
        if asset['name'] == path.name:
            assert asset.get('digest') == 'sha256:' + expected and asset['size'] == path.stat().st_size
            return asset
    url = f'https://uploads.github.com/repos/{REPO}/releases/{RELEASE_ID}/assets?name={path.name}'
    with path.open('rb') as source:
        request = urllib.request.Request(url, data=source, method='POST',
            headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                     'Content-Type': 'application/octet-stream', 'Content-Length': str(path.stat().st_size)})
        with urllib.request.urlopen(request, timeout=300) as response:
            asset = json.load(response)
    assert asset['name'] == path.name and asset.get('digest') == 'sha256:' + expected
    print('UPLOADED', path.name, asset['id'], flush=True)
    return asset


def main():
    assert zlib.ZLIB_RUNTIME_VERSION == '1.4', zlib.ZLIB_RUNTIME_VERSION
    ROOT.mkdir(exist_ok=True)
    commit = os.environ['GITHUB_SHA']
    base = f'https://raw.githubusercontent.com/{REPO}/{commit}/'
    download(base + SMALL, SMALL, ROOT / SMALL)
    download(base + CORE, CORE)
    download(f'https://github.com/{REPO}/releases/download/{TAG}/{R3}', R3, ROOT / R3)
    build_r4()
    build_full()
    for name in (R4, SMALL, FULL):
        asset = upload(ROOT / name, EXPECTED[name])
        download(asset['browser_download_url'], name)
    marker = ROOT / MARKER
    marker.write_text(json.dumps({'version': '0.5.49.0', 'source_commit': commit,
        'verified': {name: EXPECTED[name] for name in (CORE, SMALL, R4, FULL)}}, indent=2) + '\n')
    ready = upload(marker, digest(marker))
    print('ASSETS_VERIFIED_READY_FOR_FEED', flush=True)
    for _ in range(150):
        manifest = api('contents/launcher-manifest.json?ref=main')
        value = json.loads(base64.b64decode(manifest['content']))
        if value.get('version') == '0.5.49.0' and value.get('sha256') == EXPECTED[CORE]:
            break
        time.sleep(4)
    else:
        raise RuntimeError('Feed was not switched; old release assets were preserved.')
    for asset in api(f'releases/{RELEASE_ID}/assets?per_page=100'):
        if asset['id'] in OLD_ASSETS:
            assert asset['name'] == OLD_ASSETS[asset['id']]
            api('releases/assets/' + str(asset['id']), 'DELETE')
            print('REMOVED_OLD_LAUNCHER', asset['name'], flush=True)
    release = api('releases/' + str(RELEASE_ID))
    body = release.get('body', '').replace('V0.5.48', 'V0.5.49').replace('Data R3', 'Data R4').replace('R3 localization', 'R4 localization')
    if 'MySQL 5.7.44' not in body:
        body += '\n\nIncludes the verified MySQL 5.7.44 localization import fix.\n'
    api('releases/' + str(RELEASE_ID), 'PATCH', {'name': 'Felsoria Launcher V0.5.49 / Repack V1.1', 'body': body})
    api('releases/assets/' + str(ready['id']), 'DELETE')
    remaining = api(f'releases/{RELEASE_ID}/assets?per_page=100')
    assert not any(asset['id'] in OLD_ASSETS for asset in remaining)
    assert {R4, SMALL, FULL}.issubset({asset['name'] for asset in remaining})
    print('PUBLICATION_AND_OLD_LAUNCHER_CLEANUP_COMPLETE', flush=True)


if __name__ == '__main__':
    main()
