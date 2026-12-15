"""Fixture dates and values below are fabricated test cases, never historical observations."""
import unittest
from datetime import date
from vintages import Vintage, by_month, asof, first_joint, following_15th

class TestVintageIntervals(unittest.TestCase):
    def test_prohibits_future_revision(self):
        m=date(2000,1,1)
        a=by_month([Vintage(m,1,date(2000,2,5),date(2000,2,15)),Vintage(m,2,date(2000,2,16),date.max)])
        self.assertIsNone(asof(a,m,date(2000,2,4)))
        self.assertEqual(asof(a,m,following_15th(m)).value,1)
        self.assertEqual(asof(a,m,date(2000,2,16)).value,2)
    def test_joint_timing_preserves_synchronized_definition(self):
        m=date(2000,12,1)
        a=by_month([Vintage(m,1,date(2001,1,3),date(2001,1,5)),Vintage(m,2,date(2001,1,6),date.max)])
        b=by_month([Vintage(m,9,date(2001,1,20),date.max)])
        self.assertEqual(following_15th(m),date(2001,1,15))
        self.assertIsNone(asof(b,m,following_15th(m)))
        day,vals=first_joint([a,b],m)
        self.assertEqual(day,date(2001,1,20))
        self.assertEqual([r.value for r in vals],[2,9])
    def test_reject_overlapping_archival_intervals(self):
        m=date(2000,1,1)
        with self.assertRaises(ValueError):
            by_month([Vintage(m,1,date(2000,2,5),date(2000,2,16)),Vintage(m,2,date(2000,2,16),date.max)])
if __name__=='__main__': unittest.main()
