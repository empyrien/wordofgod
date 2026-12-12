"""Produce the per-case comparison sheet and the selected passages page from the locked inputs."""
from collections import Counter
import csv
import io
import sys
sys.dont_write_bytecode=True
from fit import HERE,read


def words(xs):
    return " ".join(xs)


def sheet():
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator="\n")
    w.writerow("study id pin paragraph source primary_or_status images topics raw_image_tokens abjad_values baseline_words image_words abjad_words order_without_topic ordinary_ties order_with_topic topic_ties complete_prediction actual image_hits new_image_hits ordinary_correct topic_correct joint_correct".split())
    for number,inputs,answers in [(1,"frozen.json","outcomes.json"),(2,"second.json","second-results.json")]:
        fc=read(inputs)["forecasts"]
        for key,y in sorted(read(answers)["truth"].items()):
            f=fc[key]
            x=f["guesses"]
            if number==1:
                pin=y["pin"]
                label="first" if len(key)>2 else "selected"
                status="automatic" if label=="first" else ("previously cited" if key=="B2" else "fresh")
                a,b,j=f["neutral"],f["conditioned"],f["combined"]
                topic,vals=f["theology"],f["abjad_values"]
                neutral=x["plain"]
            else:
                pin=key
                label="second"
                status="distinct" if y["kept"] else "repeat"
                a,b,j=f["ordinary"],f["themed"],x["joint"]
                topic,vals=f["topics"],x["values"]
                neutral=x["neutral"]
            ans=y["answer"]
            common=Counter(ans)&Counter(x["image"])
            w.writerow([label,key,pin,y["paragraph"],y["source"],status,words(f["images"]),words(topic),
                        words(y["image_tokens"]),words(map(str,vals)),words(neutral),words(x["image"]),
                        words(x["abjad"]),words(a["words"]),a["ties"],words(b["words"]),b["ties"],
                        words(j["words"]),words(ans),sum(common.values()),
                        sum((common-Counter(y["previous_matches"])).values()),
                        int(a["words"]==ans),int(b["words"]==ans),int(j["words"]==ans)])
    return buf.getvalue()


def tables():
    fc=read("frozen.json")["forecasts"]
    truth=read("outcomes.json")["truth"]
    out=["# The selected passages", "",
         "Two readers found six cases per author. The order forecasts below had access to the true words in a scrambled set. "
         "The vocabulary forecast used only the image classes, word count and broad grammatical form. "
         "For each Arabic series, read from the right. The reference gives the paragraph number and one-based normalized positions.",
         "", "[Report](README.md) · [All cases, CSV](comparisons.csv) · [Frozen prompts](cues.json) · [Method](protocol.md)"]
    for c in read("cues.json"):
        k=c["id"]
        f,y=fc[k],truth[k]
        flag=" · previously cited work" if k=="B2" else ""
        out.extend(["",f"## {k} · {c['pin']}{flag}", "",c["image"]+" "+c["subject"],"",
                    f"[Original ¶{y['paragraph']}]({y['source']}) · Words "+", ".join(map(str,y["positions"])),"",
                    "| Reading | Arabic words |","| --- | --- |",
                    "| Image forecast, ranked | "+words(f["guesses"]["image"])+" |",
                    "| Ordinary order | "+words(f["neutral"]["words"])+" |",
                    "| With subject | "+words(f["conditioned"]["words"])+" |",
                    "| **Actual** | **"+words(y["answer"])+"** |","",
                    "The ordinary rule had "+str(f["neutral"]["ties"])+" highest-scoring order(s). "
                    "The rule using the subject had "+str(f["conditioned"]["ties"])+"."])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    for name,body in [("comparisons.csv",sheet()),("selected.md",tables())]:
        if "--save" in sys.argv:
            (HERE/name).write_bytes(body.encode())
        else:
            assert (HERE/name).read_bytes()==body.encode()
