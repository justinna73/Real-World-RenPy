"""Offline checks for inventory IDs, shop gates and NPC interactions."""
import json
from itertools import product
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"game/python-packages"))
import rw_life as life


class GiftChecks(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(life.GIFTS[:3],(('딸기 우유',1800,2),('게임 키링',4800,4),('필름 카메라',12500,7)))
        titles = ('딸기 우유|게임 키링|필름 카메라|소금빵|레몬 소다|샤프|별빛 노트|운동용 손목 밴드|'
                  '팀 유니폼|단편 소설집|꽃차 세트|야구 모자|입체 퍼즐|농구공|무선 게임패드|'
                  '러닝 워치|만년필|헤드폰|천체 망원경|자전거|스X벅스 기프티콘|닌X도 스위치 2|'
                  '엑X박스|명품 백|게이밍 PC|디저트 케이터링|다꾸 스티커|일렉 기타|학습용 태블릿|노트북').split('|')
        icons = ('milk key camera bread soda pencil notebook band jersey book tea cap puzzle ball pad watch pen headphones telescope bike '
                 'coupon switch2 xbox luxury pc dessert sticker guitar tablet laptop')
        self.assertEqual(titles,[title for title,_,_ in life.GIFTS])
        self.assertEqual(tuple(icons.split()),life.GIFT_ICONS)
        self.assertEqual(len(life.GIFT_INFO),30)
        self.assertEqual(len(set(life.GIFT_INFO)),30)
        self.assertEqual(len(set(life.gift_reply(i) for i in range(30))),30)
        self.assertEqual([g[1] for g in life.GIFTS], [
            1800,4800,12500,50000,120000,3500,12000,6200,59000,54000,
            320000,19000,19600,128000,59000,349000,145000,89000,189000,1250000,
            5000,300000,500000,10000000,2200000,1200000,1500,490000,450000,1590000])
        self.assertIn('C사와 H사의 합작품.',life.GIFT_INFO[23])
        self.assertIn('인기',life.GIFT_INFO[23])
        for i,(title,price,value) in enumerate(life.GIFTS):
            self.assertGreater(price,0)
            self.assertGreater(value,0)
            for text in (life.GIFT_INFO[i],life.gift_reply(i)):
                self.assertRegex(text,'[가-힣]')
                self.assertLessEqual(len(text),50)
            self.assertIn(title,life.favorite_line({'favorite':i}))

    def test_six_tiers(self):
        self.assertEqual(life.GIFT_CATEGORIES, ('음식','게임','운동','문구·팬시','패션·취미'))
        for category in life.GIFT_CATEGORIES:
            ids = [i for i in range(30) if life.gift_category(i)==category]
            ids.sort(key=life.gift_tier)
            self.assertEqual([life.gift_tier(i) for i in ids], list(range(1,7)))
            prices = [life.GIFTS[i][1] for i in ids]
            self.assertEqual(prices,sorted(set(prices)))
            self.assertTrue(1000 <= prices[0] < 10000)
            self.assertGreaterEqual(prices[-1],1000000)
            powers = [life.GIFTS[i][2] for i in ids]
            self.assertEqual(powers,sorted(powers))
            gates = [life.GIFT_REQUIREMENTS[i] for i in ids]
            self.assertEqual(gates[0], (0, 0, prices[0]))
            for component in zip(*gates):
                self.assertEqual(tuple(sorted(component)),component)
            for earlier,later in zip(gates[1:],gates[2:]):
                self.assertGreater(sum(later[:2]),sum(earlier[:2]))

    def test_shop_boundaries(self):
        stats = [(0,0),(0,0),(0,0),(0,10),(0,20),(0,0),(10,0),(0,0),(0,20),(15,0),
                 (10,30),(0,10),(10,0),(0,25),(15,0),(0,30),(20,0),(10,0),(30,0),(0,50),
                 (0,0),(20,5),(30,10),(50,50),(50,20),(20,50),(0,0),(35,20),(30,0),(50,0)]
        minimum = {14:100000,17:100000,18:250000}
        def amounts(s,f,c):
            parts=[]
            if c:
                parts.append(f"소지금 {c:,}원")
            if s:
                parts.append(f"공부 {s}")
            if f:
                parts.append(f"체력 {f}")
            return " · ".join(parts)
        for i,(s,f) in enumerate(stats):
            with self.subTest(item=life.GIFTS[i][0]):
                price=life.GIFTS[i][1]
                m=minimum.get(i,price)
                self.assertEqual(life.GIFT_REQUIREMENTS[i],(s,f,m))
                self.assertEqual(life.gift_condition(i),amounts(s,f,m))
                # Cover each boundary separately and in combination.
                for cash,books,sport in product((0,m-1,m,m+1),(max(0,s-1),s,100),(max(0,f-1),f,100)):
                    args=(i,cash,books,sport)
                    need=(max(0,s-books),max(0,f-sport),max(0,m-cash))
                    can_buy=cash>=m and books>=s and sport>=f
                    self.assertEqual(life.gift_deficits(*args),need)
                    self.assertIs(life.gift_can_buy(*args),can_buy)
                    enabled,label,detail,button=life.gift_offer(*args)
                    self.assertIs(enabled,can_buy)
                    if can_buy:
                        self.assertEqual((label,detail,button),("구매 후",f"소지금 {cash-price:,}원","한 개 구매"))
                    else:
                        self.assertEqual((label,detail),("부족",amounts(*need)))
                        self.assertEqual("소지금" in button,bool(need[2]))
                        self.assertEqual("능력치" in button,any(need[:2]))
        for i in (-1,30,None,True,'0',1.2):
            self.assertFalse(life.gift_can_buy(i,10000000,100,100))

    def test_prices_and_deficits_in_the_detail_panel(self):
        self.assertEqual(life.gift_condition(0),"소지금 1,800원")
        self.assertEqual(life.gift_offer(1,10000,0,0),(True,"구매 후","소지금 5,200원","한 개 구매"))
        self.assertEqual(life.gift_offer(14,100000,15,0)[2],"소지금 41,000원")
        self.assertEqual(life.gift_condition(23),"소지금 10,000,000원 · 공부 50 · 체력 50")
        self.assertEqual(life.gift_offer(23,10000,0,0),
                         (False,"부족","소지금 9,990,000원 · 공부 50 · 체력 50","소지금과 능력치 부족"))
        self.assertEqual(life.gift_offer(23,10000000,49,50),(False,"부족","공부 1","능력치 부족"))
        self.assertEqual(life.gift_offer(23,9999999,50,50),(False,"부족","소지금 1원","소지금 부족"))
        self.assertEqual(life.gift_offer(23,10000000,50,50),(True,"구매 후","소지금 0원","한 개 구매"))

    def test_gifts_and_migration(self):
        self.assertEqual(life.jiwoo()['favorite'],1)
        self.assertIn('수요일',life.greeting(life.jiwoo(),2))
        self.assertNotIn('수요일',life.greeting(life.jiwoo(),3))
        for i in range(30):
            legacy=dict(name='다온',favorite=i,bond=2)
            p=life.migrate(legacy)
            self.assertEqual(p['favorite'],i)
            self.assertEqual(life.migrate(p),p)
            for item,(_,_,value) in enumerate(life.GIFTS):
                base = 1+int(value>=7)+int(value>=12)
                self.assertEqual(life.gift_bond(p,item),base+int(item==i))
        for bad in (-1,30,None,True,"1"):
            p=dict(life.jiwoo(),favorite=bad,favorite_known=True)
            fixed=life.migrate(p)
            self.assertFalse(fixed['favorite_known'])
            self.assertEqual(fixed['favorite'],1)
            self.assertIn('게임 키링',life.favorite_line(p))
            self.assertEqual(life.migrate(dict(name='민주',favorite=bad))['favorite'],0)

    def test_generated_favorites(self):
        rng=random.Random(3615)
        people=[life.newcomer(rng,[life.jiwoo()],1) for _ in range(500)]
        self.assertEqual({p['favorite'] for p in people},set(range(30)))
        for p in people:
            self.assertEqual(life.gift_category(p['favorite']),life.interest_category(p))

    def test_hobby_and_ai_profiles(self):
        seed = life.newcomer(random.Random(0),[life.jiwoo()],1)
        for hobby,category,item in [('오X워치','게임',21),('러닝','운동',8),('독서','문구·팬시',16),
                                    ('사진','패션·취미',2),('홈 베이킹','음식',20)]:
            data = dict(name="김수연",age=16,hobby=hobby,trait="다정함",bio="서울 거주",detail="느긋한 말투",favorite=23)
            person = life.apply_profile(seed,[life.jiwoo()],json.dumps(data))
            self.assertEqual(life.interest_category(person),category)
            self.assertEqual(life.gift_category(person['favorite']),category)
            self.assertEqual(life.gift_tier(person['favorite']),life.gift_tier(seed['favorite']))
            neutral = dict(person,hobby='')
            self.assertEqual(life.gift_bond(person,item),life.gift_bond(neutral,item)+1)


if __name__=='__main__':
    unittest.main()
