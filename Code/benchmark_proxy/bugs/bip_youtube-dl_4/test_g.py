# Trích từ BugsInPy youtube-dl #4: test/test_jsinterp.py tại G=189935f159
# Test: TestJSInterpreter.test_call
from __future__ import unicode_literals
import unittest
from youtube_dl.jsinterp import JSInterpreter


class TestJSInterpreter(unittest.TestCase):
    def test_call(self):
        jsi = JSInterpreter('''
        function x() { return 2; }
        function y(a) { return x() + a; }
        function z() { return y(3); }
        ''')
        self.assertEqual(jsi.call_function('z'), 5)
