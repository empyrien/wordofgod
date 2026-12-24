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


    def test_multiple_marks(self):
        from land_mark import walk
        p,q,steps,pieces,stop=walk(self.book,2,[2,1,4,3,1,4,3],limit=3)
        self.assertEqual(p,[1,2,4,5,6])
        self.assertEqual(q,p)
        self.assertEqual(steps,[2,1,4,3,1,4,3])
        self.assertEqual(pieces,[(2,),(1,4),(3,),(1,4),(3,)])
        self.assertEqual(stop,"limit")

    def test_markers(self):
        from return_scan import span_tests,exact17,classify
        from return_select import WORD
        b=Book(dict(target="A",code="c"),[WORD]+["و"]*19+[WORD,"نور"],[WORD]+["و"]*19+[WORD,"نور"])
        books={"c":b}
        info={"c":dict(next=21,final_letter=29)}
        allowed=span_tests(info,books)
        self.assertEqual(sorted(allowed),[25,26,27,28,29])
        dx=[5]+[1]*15+[5]
        self.assertEqual(classify(b,21,dx),("primary",17))
        self.assertEqual(classify(b,21,[5]+[1]*14+[6]),("secondary",16))
        self.assertEqual(classify(b,21,[5]+[1]*8+[12]),("early",10))
        self.assertEqual(classify(b,21,[5]+[1]*8+[17]),("past_marker",10))
        self.assertEqual(classify(b,21,[5]+[1]*8+[0]),("unknown",9))
        values=[2,1,0,3,1,4]+dx+[0]+dx+[1]*17+[5]*7
        expected=[]
        for i in range(len(values)-16):
            p=b.read("letter",values[i:i+17])[0]
            if len(p)==17 and p[0]==1 and p[-1]==21:expected.append((i,"c",p))
        self.assertEqual(len(expected),2)
        self.assertEqual(list(exact17(values,"B",allowed,books,info)),expected)
        self.assertEqual(list(exact17(values,"A",allowed,books,info)),[])

    def test_reorder_partial_block(self):
        from return_read import arrange
        from land_read import near
        b=Book(dict(target="T",code="t"),["نور"]*29,["نور"]*29)
        dx=(3,)*5+(3,6,3,3,6,3,9,3,3)
        p=tuple(b.read("letter",dx)[0])
        alt,t,counts=arrange(b,dx)
        self.assertEqual(len(counts),2)
        self.assertNotEqual(p,t)
        self.assertEqual(p[:5],t[:5])
        for j in (5,11):
            self.assertEqual(sorted(alt[j:j+6]),sorted(dx[j:j+6]))
            self.assertEqual(near(p[j-1],p[j:j+6]),near(t[j-1],t[j:j+6]))
            self.assertEqual(p[j:j+6][-1],t[j:j+6][-1])


if __name__=="__main__":
    unittest.main()
