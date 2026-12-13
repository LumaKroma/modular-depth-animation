"""Build the static VPM listing from immutable release archives."""
import hashlib, io, json, pathlib, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
ID = 'com.lumakroma.modular-depth-animation-sps'
BASE = 'https://lumakroma.github.io/modular-depth-animation/'
RELEASES = {
    '0.1.0-beta.3.rc.1': '463a768daa455b1a867f3fdf0ae2ee162e1406c8156cc7a0e61ab95ffe36161b',
    '0.1.0-beta.3.rc.2': '7fc33321ba696130526aa06e779994042de5135b1ed540f9a2d818a265da944f',
    '0.1.0-beta.3.rc.3': '077b94593d5b89d8234f4d55f6c18442006a9aab5bb2163796ab2bae6af29b87',
}
DEPENDENCIES = {'com.vrcfury.vrcfury': '1.1470.0', 'com.vrchat.avatars': '3.10.6', 'com.vrchat.base': '3.10.6'}

versions = {}
for version, sha in RELEASES.items():
    url = (
        'https://github.com/LumaKroma/modular-depth-animation/releases/download/'
        f'v{version}/ModularDepthAnimationForSPS-{version}-vpm.zip'
    )
    archive = urllib.request.urlopen(url).read()
    assert hashlib.sha256(archive).hexdigest() == sha
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        assert z.namelist().count('package.json') == 1
        assert all(not n.startswith(('/', '../')) and '..' not in n.split('/') for n in z.namelist())
        package = json.loads(z.read('package.json'))
    assert package['name'] == ID and package['version'] == version
    assert package['vpmDependencies'] == DEPENDENCIES
    assert not any(k in package for k in ('legacyFolders', 'legacyFiles', 'legacyPackages'))
    versions[version] = dict(package, url=url, zipSHA256=sha)

listing = {
    'name': 'LumaKroma Modular Depth Animation',
    'id': 'com.lumakroma.mda-listing',
    'url': BASE + 'index.json',
    'author': 'LumaKroma',
    'packages': {ID: {'versions': versions}},
}
out = ROOT / 'Website'
out.mkdir(exist_ok=True)
(out / 'index.json').write_text(json.dumps(listing, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'package': ID, 'versions': list(versions), 'manifestValidated': True}))
