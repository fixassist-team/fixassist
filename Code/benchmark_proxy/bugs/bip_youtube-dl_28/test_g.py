# Trích từ BugsInPy youtube-dl #28: test/test_utils.py tại G=7aefc49c40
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
