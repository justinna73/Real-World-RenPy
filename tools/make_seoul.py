"""Rebuild the Seoul play map from KOSTAT district boundaries (see map credits)."""
import json
import random
import sys
from pathlib import Path

# Geographical points and offset labels. Displace crowded labels, not pins.
# id, longitude, latitude, label centre x, label icon centre y
PINS = (
    ("beach",126.801,37.563,140,419),       # Airport railway, coast-bound
    ("botanical",126.834,37.573,334,338),   # Seoul Botanic Park
    ("hill",126.87472,37.57383,499,408),
    ("pool",126.875,37.505,415,689),        # Anyangcheon
    ("market",126.929,37.570,680,367),      # Yeonhui
    ("library",126.97799,37.57102,930,382),
    ("park",127.049556,37.628437,1225,220),
    ("aquarium",126.940,37.519,714,584),    # Yeouido
    ("arcade",126.929,37.484,635,784),
    ("school",126.981569,37.492016,893,795),
    ("museum",126.999,37.538,992,539),
    ("river",126.995,37.512,1062,669),     # Banpo
    ("station",127.04469,37.54365,1198,462),
    ("playground",127.080,37.549,1398,430),
    ("cinema",127.05916,37.51182,1207,769),
    ("stadium",127.071,37.512,1374,599),
    ("fun",127.098,37.511,1559,698),
)

def xy(lon, lat):
    return round(940+(lon-126.98)*4100), round(514-(lat-37.56)*3450)

def build(source, output):
    features=json.loads(Path(source).read_text(encoding="utf-8"))["features"]
    assert len(features)==25
    data=['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
          '<rect width="1920" height="1080" fill="#e7f1e8"/>']
    def path(d, fill, stroke="none", w=1):
        data.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    rings=['M'+' '.join('%d,%d'%xy(*pt) for pt in f["geometry"]["coordinates"][0])+'Z' for f in features]
    for d in rings:
        path(d,"#f8e4df","#f8e4df",9)
    data.append('<defs><clipPath id="city">'+''.join(f'<path d="{d}"/>' for d in rings)+'</clipPath></defs>')
    data.append('<g clip-path="url(#city)">')
    for n,d in enumerate(rings):
        path(d,("#f7e4df","#f5dedc","#f9e8df","#f6e5dd")[n%4])
    rng=random.Random(33)
    # Small blocks and white alleys echo the original neighbourhood map.
    for a,b,ang in [(250,480,-24),(680,345,-11),(1210,355,18),(1610,550,29),(650,838,17),(1144,820,-18)]:
        data.append(f'<g transform="translate({a} {b}) rotate({ang})" opacity=".62">')
        for i in range(-5,5):
            for j in range(-5,5):
                if rng.random()<.24: continue
                data.append(f'<rect x="{i*58}" y="{j*51}" width="56" height="48" rx="7" fill="none" stroke="#fff8ed" stroke-width="3"/>')
        data.append('</g>')
    for d in [
        "M345 152Q803 53 1029 75L1000 239 920 289 895 408 833 348 753 396 733 295Z",
        "M1101 8L1485 115 1378 262 1322 256 1311 150 1220 225 1110 190Z",
        "M1451 230L1516 510 1622 468 1742 410 1836 623 1924 517 1930 156Z",
        "M664 1050L680 882 799 831 870 888 983 816 1117 859 1186 965 1221 804 1492 908 1556 1080Z",
        "M176 752L349 638 353 693 455 715 424 758 543 811 388 890Z",
        "M825 560Q909 455 994 527L963 553 885 568Z",
        "M1186 561Q1201 495 1253 534L1265 572Z",
        "M1296 513Q1377 455 1422 535L1362 548Z"]:
        path(d,"#cde5d8")
    for d in rings:
        path(d,"none","#fff9f2",4)
    for d in ["M-50 490L545 619 643 697 806 677 931 672 1251 743 1600 685 1990 460",
              "M212 812L557 580 731 515 952 513 1118 466 1412 398 1700 259",
              "M628 849L687 707 821 629 928 525 927 369 1009 96",
              "M979 1032L1022 771 913 538 1071 468 1155 273 1163 97",
              "M1477 901L1315 710 986 634 797 559 704 388 842 20",
              "M757 988L783 712 991 579 1343 561 1631 506 1838 350"]:
        path(d,"none","#fffafa",9)
        path(d,"none","#efb0b4",3)
    data.append("</g>")
    for d in ["M1241 -12Q1184 133 1285 375Q1325 500 1182 596","M201 967Q492 805 529 572","M872 475Q1100 538 1276 469","M1126 1018Q1074 806 1436 774Q1532 748 1535 628"]:
        path(d,"none","#a9dce7",9)
    han="M-20 164 C181 284 299 438 471 500 S671 626 775 615 Q851 585 903 647 T1118 622 Q1212 561 1275 601 T1439 647 Q1555 659 1603 567 T1940 315"
    for w,c in [(77,"#c0e1d5"),(57,"#fff9f1"),(50,"#8ed0e5"),(39,"#a2daed")]:
        path(han,"none",c,w)
    path("M572 595Q668 564 772 650Q670 679 572 595Z","#f9e3d9","#fffbf0",4)
    for x,y,ang in [(205,344,-40),(360,450,-25),(495,514,-22),(606,566,-29),(776,613,9),(866,625,-30),(985,670,10),(1082,641,18),(1193,595,19),(1304,617,-22),(1430,645,-9),(1547,628,35),(1676,484,43)]:
        data.append(f'<g transform="translate({x} {y}) rotate({ang})"><rect x="-6" y="-43" width="12" height="86" rx="5" fill="#fff9ef" stroke="#dcc8be" stroke-width="2"/></g>')
    for k,lon,lat,x,y in PINS:
        ax,ay=xy(lon,lat)
        path(f"M{ax} {ay} L{x} {y}","none","#fff9ef",8)
        path(f"M{ax} {ay} L{x} {y}","none","#b87384",3)
        data.append(f'<circle cx="{ax}" cy="{ay}" r="7" fill="#c7506d" stroke="white" stroke-width="3"/>')
    data.append("</svg>")
    Path(output).write_text(chr(10).join(data)+chr(10),encoding="utf-8")

if __name__=="__main__":
    build(sys.argv[1],"game/gui/rw/seoul.svg")
