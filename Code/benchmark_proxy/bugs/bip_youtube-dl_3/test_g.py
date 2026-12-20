# Trích từ BugsInPy youtube-dl #3: test/test_utils.py tại G=95f3f7c20a
# Test: TestUtil.test_unescape_html
from __future__ import unicode_literals
import unittest
from youtube_dl.utils import unescapeHTML


class TestUtil(unittest.TestCase):
    def test_unescape_html(self):
        self.assertEqual(unescapeHTML('%20;'), '%20;')
        self.assertEqual(unescapeHTML('&#x2F;'), '/')
        self.assertEqual(unescapeHTML('&#47;'), '/')
        self.assertEqual(unescapeHTML('&eacute;'), 'é')
        self.assertEqual(unescapeHTML('&#2013266066;'), '&#2013266066;')
        self.assertEqual(unescapeHTML('&a&quot;'), '&a"')
        # HTML5 entities
        self.assertEqual(unescapeHTML('&period;&apos;'), '.\'')
