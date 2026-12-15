import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sync_site_release import SITE_ASSETS, sync
import check_published


class PublishedSiteTests(unittest.TestCase):
    def test_fresh_download_passes_complete_manifest_to_signature_verifier(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'release').mkdir()
            version={'tag':'fixture','tooling_version':'fixture'}
            (root/'release/version.json').write_text(json.dumps(version))
            payload=b'published page'
            digest=hashlib.sha256(payload).hexdigest()
            manifest=(digest+'  page.html\n').encode('ascii')
            def fetch(url,expected=None):
                if url.endswith('/SHA256SUMS'):return manifest
                if 'page.html' in url:
                    self.assertEqual(expected,digest)
                    return payload
                return 'fixture; замена не обязательна'.encode('utf8')
            def verify(directory):
                self.assertEqual((directory/'SHA256SUMS').read_bytes(),manifest)
                self.assertEqual((directory/'page.html').read_bytes(),payload)
                return {'status':'fixture verifier'}
            output=root/'fresh-download'
            with patch.object(check_published,'ROOT',root), \
                 patch.object(check_published,'SITE_ASSETS',{'page.html':'page.html'}), \
                 patch.object(check_published,'fetch',side_effect=fetch), \
                 patch('provenance.verify',side_effect=verify) as verifier, \
                 patch.object(sys,'argv',['check_published.py','--output',str(output)]):
                check_published.main()
            verifier.assert_called_once_with(output)
            self.assertEqual(json.loads((output/'check.json').read_text())['status'],'PASS')

    def fixture(self, root):
        assets, site = root / 'assets', root / 'site'
        assets.mkdir()
        site.mkdir()
        for page, asset in SITE_ASSETS.items():
            (assets / asset).write_bytes(('published: ' + asset).encode())
            target = site / page
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b'new build with different timestamps')
        (site / 'index.html').write_bytes(b'homepage')
        (assets / 'SHA256SUMS').write_text(''.join(
            hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n'
            for p in sorted(assets.iterdir())
        ), encoding='ascii')
        return assets, site

    def test_retry_uses_published_bytes_and_retains_homepage(self):
        with tempfile.TemporaryDirectory() as directory:
            assets, site = self.fixture(Path(directory))
            sync(assets, site)
            for page, asset in SITE_ASSETS.items():
                self.assertEqual((site / page).read_bytes(), (assets / asset).read_bytes())
            self.assertEqual((site / 'index.html').read_bytes(), b'homepage')

    def test_corrupt_download_leaves_all_site_files_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            assets, site = self.fixture(Path(directory))
            (assets / 'worksheet.pdf').write_bytes(b'extra unlisted file')
            before = {p: p.read_bytes() for p in site.rglob('*') if p.is_file()}
            with self.assertRaisesRegex(ValueError, 'differ from SHA256SUMS'):
                sync(assets, site)
            (assets / 'worksheet.pdf').unlink()
            (assets / 'kit-library.zip').write_bytes(b'corrupt download')
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                sync(assets, site)
            self.assertEqual(before, {p: p.read_bytes() for p in before})


if __name__ == '__main__':
    unittest.main()
