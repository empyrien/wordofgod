"""Arithmetic and sampling checks with made-up lists and the frozen masked labels."""
import unittest
from itertools import accumulate
from lists import marked, next_six
from tail import endings


class Runs(unittest.TestCase):
    def setUp(self):
        self.items="البيت و النهر و الطريق و التراب و الضوء".split()
        self.begin="الله انه لا".split()

    def test_maximal(self):
        self.assertEqual(list(marked(self.items)),[("zero",0,0,8)])
        self.assertEqual(list(marked(self.begin+self.items)),
                         [("prefix",0,3,11),("zero",3,3,11)])
        self.assertEqual(list(marked(self.begin+self.items[:-2])),[("prefix",0,3,9)])
        self.assertEqual(list(marked(self.items[:-2])),[])
        self.assertEqual(list(marked(self.items[:3]+["والطريق"]+self.items[5:])),[])

    def test_starts(self):
        far=self.begin+["من"]*61
        self.assertEqual(list(marked(far+self.items))[0],("prefix",0,64,72))
        self.assertEqual(list(marked(far+["من"]+self.items)),[("zero",65,65,73)])
        self.assertEqual(list(marked(far+self.begin+self.items))[0],("prefix",64,67,75))
        self.assertEqual(list(marked(self.items+["ثم"]+self.items)),[("zero",0,0,8),("zero",10,10,18)])

    def test_boundary(self):
        dx=[1046,6,265,6,113,6,340,6,64]
        p=list(accumulate(dx,initial=267))[1:]
        self.assertEqual(p,[1313,1319,1584,1590,1703,1709,2049,2055,2119])
        self.assertEqual(list(accumulate(dx[::-1],initial=267))[-1],p[-1])
        self.assertEqual(next_six([4,7,9],80,100),([84,91,100],"end"))
        self.assertEqual(next_six([4,-1,9],80,100),([84],"unknown"))
        self.assertEqual(next_six([4,7,9],81,100),([85,92],"past"))
        self.assertEqual(next_six([1]*6,94,100),([95,96,97,98,99,100],"ok"))

    def test_context_count(self):
        data=list(endings("whole"))
        self.assertEqual(len(data),1103)
        self.assertEqual(sum(r["eligible"]for r in data),16)
        self.assertEqual(sum(r["prior"]for r in data),10)
        self.assertEqual(sum(r["actual"]==r["rival"]==r["mix"]=="YY"for r in data),3)
        self.assertEqual(sum(r["eligible"]for r in endings("opus")),1)


if __name__=="__main__":
    unittest.main()
