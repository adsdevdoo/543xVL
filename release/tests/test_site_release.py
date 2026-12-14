import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sync_site_release import SITE_ASSETS, sync


class PublishedSiteTests(unittest.TestCase):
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
