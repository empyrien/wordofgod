"""Load a small external comparison set. No source volumes in this repository."""
from hashlib import sha256
from pathlib import Path
import html,json,re
from prayers import normalize

URLS = [
    "https://raw.githubusercontent.com/OpenITI/1300AH/56531a03bedb2603f5fec0eae1651a112d051620/data/1281MurtadaAnsari/1281MurtadaAnsari.RasailFiqhiyya/1281MurtadaAnsari.RasailFiqhiyya.Shia000365-ara1",
    "https://raw.githubusercontent.com/OpenITI/1300AH/56531a03bedb2603f5fec0eae1651a112d051620/data/1285IbnHasanAlShaykh/1285IbnHasanAlShaykh.BayanKalimatTawhid/1285IbnHasanAlShaykh.BayanKalimatTawhid.Shamela0011074-ara1",
    "https://ar.wikisource.org/w/index.php?oldid=591900"
]
HASHES = ["e88f6ac7960a9ec6f38ea53639afb40bc1cc64b27eacac602cfab0bdb45519eb",
          "e28f0128a20fc44cc17d91efec8c938e0a4153c1d3d06d87c207fcdc038f91d1"]


def comparison_files(folder):
    for i,(a,b) in enumerate(((43,1200),(43,1114))):
        raw=(folder/URLS[i].split("/")[-1]).read_bytes()
        assert sha256(raw).hexdigest()==HASHES[i]
        s="\n".join(l for l in raw.decode().splitlines()[a-1:b] if not l.startswith("###"))
        yield ("ansari","tawhid")[i],[normalize(re.sub(r'PageV\d+P\d+|ms\d+|\(\d+\)|[#~]','',s))]
    page=(folder/"sahifa.html").read_text()
    ps=[]
    for section in page.split('<h2 id="')[1:]:
        body,=re.findall(r'<p>(.*?)</p>',section,re.S)
        ps.append(normalize(html.unescape(re.sub('<[^>]+>','',body))))
    assert len(ps)==54
    yield "sahifa",ps


if __name__=="__main__":
    import sys
    for name,ps in comparison_files(Path(sys.argv[1])):
        print(name,len(ps),sha256("\n".join(ps).encode()).hexdigest())
