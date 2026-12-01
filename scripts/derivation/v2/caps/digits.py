import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capslib import *
def build(W=520, ZW=480, SB=52):
    G = {}
    ym = H * 0.5; x0, x1 = SB, SB + W; adv = W + 2 * SB
    hb = H - (ym - HZ / 2)
    cu = 162.5 * fit(SH, hb, W)[1]                          # height of the rounded corner, where terminals end
    iw = 66.8 * fit(IN, hb - 2 * HZ, W - 2 * STEM)[1] + 2  # width of the inner corner, so cuts leave no fleck
    up = lambda **k: ring(x0, ym - HZ / 2, x1, H, **k)
    lo = lambda **k: ring(x0, 0, x1, ym + HZ / 2, **k)
    G["0"] = (ZW + 2 * SB, ring(SB, 0, SB + ZW, H))
    G["8"] = (adv, uni(up(), lo()))
    # 3: the 8 opened on the left, ending like the C
    u3 = sub(up(), box(x0 - 10, ym - HZ / 2 - 10, x0 + STEM + iw, H - cu))
    l3 = sub(lo(), box(x0 - 10, cu, x0 + STEM + iw, ym + HZ / 2 + 10))
    G["3"] = (adv, uni(u3, l3, box(x0 + STEM + iw, ym - HZ / 2, x1 - STEM, ym + HZ / 2)))
    # 2: top bowl ending on the left, middle bar, left stem down, flat base
    u2 = sub(up(), box(x0 - 10, ym - HZ / 2 - 10, x0 + STEM + iw, H - cu))
    l2 = sub(lo(tl=SH, tr=NO, br=NO, bl=NO, itl=IN, itr=NI, ibr=NI, ibl=NI), box(x0 + STEM + iw, HZ, x1 + 10, ym + HZ / 2 + 10))
    two = uni(u2, l2)
    G["2"] = (adv, two)
    G["5"] = (adv, flip_v(two))
    # 6: closed lower bowl, left stem rising into a top that ends like the C
    u6 = sub(up(), box(x1 - STEM - iw, ym - HZ / 2 - 10, x1 + 10, H - cu))
    six = uni(lo(), u6)
    G["6"] = (adv, six)
    G["9"] = (adv, flip_v(flip_h(six, adv)))
    # 4: left stem down to the bar, bar across to the right stem
    rs = x1 - STEM
    G["4"] = (adv, uni(box(x0, 230, x0 + STEM, H), box(x0, 230, x1, 230 + HZ), box(rs, 0, x1, H)))
    # 7: top bar and a straight diagonal
    t = STEM * 1.08
    G["7"] = (adv, uni(box(x0, H - HZ, x1, H), poly((x1 - t, H - HZ + 1), (x1, H - HZ + 1), (x0 + 130 + t, 0), (x0 + 130, 0))))
    # 1: stem with a short flag
    s0 = SB + 140
    G["1"] = (STEM + 290, uni(box(s0, 0, s0 + STEM, H), poly((s0 + 1, H), (s0 + 1, H - 150), (SB + 10, H - 250), (SB + 10, H - 140))))
    return G
