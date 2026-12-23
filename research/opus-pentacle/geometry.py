"""A five-tip construction measured on the 1655 by 2475 image of Or 6887."""
from math import hypot

# Native pixels. Point 4 is clipped. No fitting to the chamber counts.
TIPS = [(832, 25), (7, 854), (1636, 861), (0, 2433), (1635, 2444)]
ORDER = ("head", "center", "right", "left", "lower right", "lower left")


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def delta(a, b):
    return a[0] - b[0], a[1] - b[1]


def intersection(a, b, c, d):
    r, s = delta(b, a), delta(d, c)
    fraction = cross(delta(c, a), s) / cross(r, s)
    if not 0 < fraction < 1:
        raise ValueError("Intersection outside the first segment")
    return a[0] + r[0] * fraction, a[1] + r[1] * fraction


def polygons(tips=TIPS):
    top, left, right, foot_l, foot_r = tips
    ul = intersection(top, foot_l, left, right)
    ur = intersection(top, foot_r, left, right)
    ll = intersection(top, foot_l, left, foot_r)
    lr = intersection(top, foot_r, right, foot_l)
    bottom = intersection(left, foot_r, right, foot_l)
    return dict(zip(ORDER, (
        (top, ur, ul),
        (ul, ur, lr, bottom, ll),
        (right, lr, ur),
        (left, ul, ll),
        (foot_r, bottom, lr),
        (foot_l, ll, bottom),
    )))


def edges(polygon):
    return zip(polygon, polygon[1:] + polygon[:1])


def area(polygon):
    return abs(sum(cross(a, b) for a, b in edges(polygon))) / 2


def margin(point, polygon):
    """Signed distance to the closest supporting line, positive within."""
    orientation = 1 if sum(cross(a, b) for a, b in edges(polygon)) > 0 else -1
    return min(orientation * cross(delta(b, a), delta(point, a)) / hypot(*delta(b, a))
               for a, b in edges(polygon))


def region(point):
    possible = [key for key, poly in polygons().items() if margin(point, poly) >= 0]
    return possible[0] if len(possible) == 1 else "boundary" if possible else "outside"


if __name__ == "__main__":
    for key, p in polygons().items():
        print(key, round(area(p)), "pixels squared", [(round(x, 1), round(y, 1)) for x, y in p])
