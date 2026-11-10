# Trích từ BugsInPy youtube-dl #20: test/test_utils.py tại G=609ff8ca19
# Test: TestUtil.test_get_element_by_attribute
from __future__ import unicode_literals
import unittest
from youtube_dl.utils import get_element_by_attribute


class TestUtil(unittest.TestCase):
    def test_get_element_by_attribute(self):
        html = '''
            <span class="foo bar">nice</span>
        '''

        self.assertEqual(get_element_by_attribute('class', 'foo bar', html), 'nice')
        self.assertEqual(get_element_by_attribute('class', 'foo', html), None)
        self.assertEqual(get_element_by_attribute('class', 'no-such-foo', html), None)

        html = '''
            <div itemprop="author" itemscope>foo</div>
        '''

        self.assertEqual(get_element_by_attribute('itemprop', 'author', html), 'foo')
