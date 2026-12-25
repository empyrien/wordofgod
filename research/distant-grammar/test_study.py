"""Reference comparisons with small, fully known artificial data."""
import random
import unittest
import study as s
from itertools import combinations

class StudyTest(unittest.TestCase):
    def test_encodings(self):
        heads=[0,1,2,3,5]
        tails=[0,3,4,5,1]
        words=[1,2,3,2,4,1,2,1,2,3,1,1]
        obs,pop,n=s.train({'art':([12],words)},heads,tails)
        self.assertEqual(n,1)
        self.assertEqual(sum(pop.values()),132*3)
        self.assertEqual(sum(obs.values()),66*3)
        codes=list(map(s.make_coder(heads,tails),words))
        mean=[0,0,0]
        # A random placement of the 5 occurrences of token 1 into the
        # twelve slots. Count ordered 1 -> head-of-1 in each distance band.
        trials=0
        for seats in combinations(range(12),words.count(1)):
            trials+=1
            for i,j in combinations(seats,2):
                mean[0 if j==i+1 else (1 if j-i<=3 else 2)]+=1
        key=((2<<s.IDBITS)+1)<<s.IDBITS|heads[1]
        self.assertEqual(pop[key],20)
        for b in range(3):
            self.assertEqual(s.conditional_mean(pop[key],b),mean[b]/trials)
        assoc,_=s.finalize_assoc(obs,pop)
        self.assertEqual(s.score_codes(assoc,codes),s.reference(assoc,codes))

    def test_against_sort(self):
        rng=random.Random(85)
        for _ in range(80):
            codes=[tuple(rng.randrange(6) for k in range(3)) for j in range(12)]
            assoc={(x<<42)|(y<<21)|z:rng.randrange(-300,301)
                   for x in range(9) for y in range(6) for z in range(6)}
            p=s.perm_for('words',_+1)
            shuffled=[codes[i] for i in p]
            self.assertEqual(s.score_codes(assoc,codes),s.reference(assoc,codes))
            self.assertEqual(s.score_words_perm(s.build_A3(assoc,codes),p),
                             s.reference(assoc,shuffled))
            steps=[rng.randrange(1,6) for i in range(12)]
            order=s.fixed_order(steps,p)
            self.assertEqual(sorted(order),list(range(12)))
            for i,v in enumerate(steps):
                if not i or v==1:
                    self.assertEqual(order[i],i)


if __name__=='__main__':
    unittest.main()
