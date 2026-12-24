"""Small public-domain independent fixtures for the arithmetic and address boundaries."""
import random
import unittest
from land_scan import Book, prepare_table, matches, h, phrase, string


class Checks(unittest.TestCase):
    def setUp(self):
        t = ["بار","کتاب","ما","دریای","و","خاموش","از","شما","بشنو","بر","زمین","نور","صبح"]
        self.book = Book(dict(target="T",code="test"), t,t)

    def test_boundaries(self):
        b = self.book
        self.assertEqual(b.read("letter",[2,5,3,1]),([1,2,4],[1,2,4],3,"repeat"))
        self.assertEqual(b.read("letter",[3,1,5,5,1])[0],[1,2,3,4,5])
        self.assertEqual(b.read("word",[3,1,5,5,1]),([3,4,9],[3,4,9],3,"past"))
        self.assertEqual(b.read("letter",[3,0,5])[-1],"unknown")
        self.assertEqual(b.read("letter",[3,900,1])[-1],"past")

    def test_same_letters_different_spaces(self):
        b = Book(dict(target="X",code="x"),["اگرچه","ما","را"],["اگر","چه","ما","را"])
        self.assertEqual(b.read("letter",[6,2]),([2,3],[3,4],2,"end"))
        self.assertEqual(b.read("word",[2,1]),([2,3],[2,3],0,"end"))
        self.assertEqual(b.read("letter",[1,5,2])[2],0)

    def test_two_rules(self):
        b = self.book
        x = [1,2,4,6,7,8]
        seeds = [dict(seed="1",code="test",positions=string(x),digest=h(phrase(b.w[0],x)))]
        table = prepare_table({"test":b},seeds)
        rng = random.Random(37)
        w = [rng.randint(1,8) for _ in range(5000)]+[1,1,2,2,1,1,2,5,3,6,5,3,2,5,3,6,5,3]
        found = sorted(matches(w,table,"Q"))
        self.assertFalse(list(matches(w,table,"T")))
        expected = []
        for i in range(len(w)-5):
            for method in ("word","letter"):
                if b.read(method,w[i:i+6])[0]==x:
                    expected.append((method,"1","test",i))
        self.assertEqual(found,sorted(expected))
        self.assertEqual({r[0] for r in found},{"letter","word"})
        self.assertEqual(found,sorted(set(found)))


if __name__=="__main__":
    unittest.main()
