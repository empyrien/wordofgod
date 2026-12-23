"""Staged readings of the pronoun lists in Princeton 3 and eight comparable passages.

No response or extracted text is used to generate the windows. No image
file is added to the repository. See waw-images.md for scoring.
"""
import argparse
import csv
from pathlib import Path
from random import Random

from details import make,digest

HERE=Path(__file__).resolve().parent
SOURCES={
    "pr3c21.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/06%2Fa4%2F81%2F06a481344f2949eda723b209701853ac%2Fintermediate_file/full/full/0/default.jpg","8cac5df9aeebeaf532f8e21b08a42033c9bfed46fa7c9cf7dc225a3b8fc6366f"),
    "pr3c22.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/7c%2Fa5%2Fae%2F7ca5aea1a1df42fb9802e0bb9772af4d%2Fintermediate_file/full/full/0/default.jpg","c97e70aea7e8e00b9d375da1c296d5f132d179e9e50d24760abc742b7497f288"),
    "pr3c23.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/b4%2F37%2F73%2Fb43773b004ef49d0bb17b31cf7dffb49%2Fintermediate_file/full/full/0/default.jpg","133ce9d21fe4c8c02365288e053809c4f5ffdbdd845d2902edf4318dab053345"),
    "pr3c24.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/8d%2F0d%2Fa3%2F8d0da3f714bb4af6a37edc4f3c561ba9%2Fintermediate_file/full/full/0/default.jpg","b3c55c0514efd8fd64f4075776b404a515720c2bdd9ecbf5dce17a7872496127"),
    "pr3c25.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/46%2F0d%2F66%2F460d6632c1cd43dcba6d99fcb0f45a4c%2Fintermediate_file/full/full/0/default.jpg","a8b07f1ff765dd032edfa55d43e81bed26dc34191fabab366a5b2bd106fa9e54"),
    "pr3c26.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/d3%2Fae%2F19%2Fd3ae1936d9ad4b5485c14cb9d1b1032a%2Fintermediate_file/full/full/0/default.jpg","5d791f4f8b6d00ff6a11a0dada180f7f5d2a39ee4c7c76a1aa79d3a3f6c6463a"),
    "pr3c27.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/a4%2Fe3%2Fe2%2Fa4e3e2077b394bed893cf913559cc548%2Fintermediate_file/full/full/0/default.jpg","40acc6d37c84d5872220370e9b1934747648907cdc91cdf30f452637a3496a30"),
    "pr3c30.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/23%2Fc4%2F8b%2F23c48bb00ac54d38a1e34205b167db3e%2Fintermediate_file/full/full/0/default.jpg","8fbb8c57064f469b8049b4d2bedb4b03817e1d6c36069cacbfe36c812abb1751"),
    "pr3c37.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/4d%2Fad%2Fa1%2F4dada1133b824625b5dcb93a23b13d7e%2Fintermediate_file/full/full/0/default.jpg","b95b09d4d087fbe79a5f74e982cb3b2a98ea1e5c6ced543ad2e7b1e2d852500f"),
    "pr3c38.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/dc%2F59%2Fbf%2Fdc59bfa762724476ac64706d22d97a41%2Fintermediate_file/full/full/0/default.jpg","db306fdf14157e69c278291acc56fce8834c2a8087074cd1472268f3185e7516"),
    "pr3c39.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/ba%2F11%2F34%2Fba1134e5738d4b0c97060a825c23cf20%2Fintermediate_file/full/full/0/default.jpg","c57284957f9b46998c33f2b974929d6e944de1c0a17bddec09b0d0dbba368d2c"),
    "pr3c40.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/39%2F8d%2F50%2F398d50fb9b404d22af2af181604c00b7%2Fintermediate_file/full/full/0/default.jpg","808e67e747e65ee28fd21a999bbcbb72bb6452229e8b93b2b584c89e7b5bc812"),
    "pr3c41.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/f1%2Fe7%2F3f%2Ff1e73fbeec7b4dd9af4850eb7a0ba084%2Fintermediate_file/full/full/0/default.jpg","36b4abe15f37d3ee5a98b72b5386fe7194216b0bf84bc44e7da052e41f8e1f03"),
    "pr3c42.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/d4%2F3b%2F52%2Fd43b52b5c2be414d8926dc4bbc07ae27%2Fintermediate_file/full/full/0/default.jpg","c9f23fab93e897d70592f959df3ea57f8f0db381d2e9b3b99e2e82b5b75f5b57"),
    "pr3c78.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/ee%2F64%2Fe6%2Fee64e6b0b515451c88012af7488b659e%2Fintermediate_file/full/full/0/default.jpg","cadff728f558cebfe80940e3f1640fa4ff46b67c543c290aec7fac39b8460ecf"),
    "pr30c239.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/40%2F99%2F73%2F409973d103574e4c96e0cbeb2b5b7ec0%2Fintermediate_file/full/full/0/default.jpg","b5f0fa02ee254c78713f47059248d1e780647825854a0a0f4c66e007beed4645"),
}
# label, original image coordinates from top left, no deskew or changes in contrast
WINDOWS=[
 ("P","pr3c26.jpg",0,(1310,910,2084,1139),2,0,"192 beginning"),
 ("Q","pr3c26.jpg",0,(1310,1113,2084,1368),2,0,"192 middle"),
 ("R","pr3c26.jpg",0,(1310,1353,2084,1609),2,0,"192 bridge"),
 ("S","pr3c26.jpg",0,(470,189,1250,408),2,0,"192 end"),
 ("T","pr3c27.jpg",0,(1280,567,2016,929),2,0,"197 letters"),
 ("U","pr3c78.jpg",0,(501,1242,1268,1500),2,0,"404 list"),
 ("V","pr3c39.jpg",0,(540,914,1290,1170),2,0,"302 attributes"),
 ("W","pr3c24.jpg",0,(450,935,1225,1163),2,0,"176 extra term"),
 ("X","pr3c38.jpg",0,(551,767,1290,1053),2,0,"296 pairs"),
 ("P","pr30c239.jpg",0,(1588,1560,2620,1938),1,0,"1866 Book of Names"),
 ("S","pr3c41.jpg",0,(557,585,1270,856),2,0,"317 before and after"),
]
# Short ordinary controls. The band on the left-hand page was chosen
# by geometry, not vocabulary. The other band always uses a different image.
for j,(n,k) in enumerate(zip((21,22,23,25,30,37,40,42,21),(23,25,30,37,40,42,21,22,23))):
    sid="PQRSTUVWX"[j]
    left=510 if n<37 else 545
    top=375 if j<8 else 1090
    WINDOWS.append((sid,f"pr3c{n}.jpg",0,(left,top,left+702,top+144),2,0,"control L"+str(n)+"-"+str(top)))
    if sid not in ("P","S"):
        left=1304 if k<37 else 1333
        WINDOWS.append((sid,f"pr3c{k}.jpg",0,(left,750,left+737,890),2,0,"control R"+str(k)))


def main(scans,out):
    for name,(url,expected) in SOURCES.items():
        assert digest(scans/name)==expected
    rng=Random(62317179)
    out.mkdir(parents=True,exist_ok=False)
    results=[]
    for code in "PQRSTUVWX":
        items=[r for r in WINDOWS if r[0]==code]
        assert len(items)==3
        rng.shuffle(items)
        directory=out/code
        directory.mkdir()
        request=[(HERE/"line-instructions.txt").read_text(encoding="utf8").strip()]
        for i,(c,src,n,rect,scale,angle,label) in enumerate(items,1):
            key=f"{rng.getrandbits(36):09x}"
            path=directory/(key+".png")
            request.append(path.name)
            make(scans/src,rect,n,scale,angle,path)
            results.append((c,i,key,src,label,digest(path)))
        (out/(code+".txt")).write_text("\n".join(request)+"\n",encoding="utf8")
    assert len({x[2] for x in results})==len(WINDOWS)
    with (out/"waw-views.csv").open("w",encoding="utf8",newline="") as fp:
        writer=csv.writer(fp,lineterminator="\n")
        writer.writerow("session order id source passage sha256".split())
        writer.writerows(results)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.work,args.out)
