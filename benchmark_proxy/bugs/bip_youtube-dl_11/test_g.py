# Trích từ BugsInPy youtube-dl #11: test/test_utils.py tại G=348c6bf1c1
# Test: TestUtil.test_str_to_int
from __future__ import unicode_literals
import unittest
from youtube_dl.utils import str_to_int


class TestUtil(unittest.TestCase):
    def test_str_to_int(self):
        self.assertEqual(str_to_int('123,456'), 123456)
        self.assertEqual(str_to_int('123.456'), 123456)
        self.assertEqual(str_to_int(523), 523)
