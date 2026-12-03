#!/usr/bin/env python3
"""Build the mongosh ingest payload for the Cisco IOS XR hardening series."""
import json
import re
import os

import markdown

SRC = "/mnt/d/k/internetworking/owlman/Cisco-IOSXR"
PRODUCT = "cisco-iosxr"
TOPIC_ID = "6b05f6dcdb3012c767d50e6d"   # network-hardware
USER_ID = "20662f7bd5163d58b8a8cc15"

FIG1 = ('<figure class="article-fig" style="margin-top:1rem">'
        '<img src="https://owlman.info/assets/img/%s/%s" alt=""></figure>')
FIG2 = ('<figure class="article-fig">'
        '<img src="/assets/img/%s/v1/%s" alt="" loading="lazy"></figure>')

HERO = {
    1: "part1-hero.jpg", 2: "part2-userbase.jpg", 3: "part3-uses.jpg",
    4: "part4-alternatives.jpg", 5: "part5-engine.jpg", 6: "part6-failures.jpg",
    7: "part7-hardening.jpg", 8: "part8-versions.jpg", 9: "part9-chain.jpg",
    10: "part10-fix.jpg",
}

HOMETEXT = {
    1: "Cisco IOS XR carries transit traffic for carriers. This series is about its September 2026 security hardening release — three CWE families, a set of field defects, and a patch state you have to look up per version.",
    2: "Cisco counts 39 million networking devices and a billion monthly clients. IOS XR is the slice of that estate that carries other networks' traffic — and position, not device count, is the risk.",
    3: "A core router is a BGP speaker, a policy engine, an MPLS label swapper and a traffic accountant at once. Every role is a place where a software defect becomes a network event.",
    4: "Junos, Arista EOS, Nokia SR OS and FRR each beat IOS XR somewhere. The honest comparison is what each one makes easy, and what each one makes you responsible for.",
    5: "IOS XR is a distributed operating system disguised as a router: route processors, line cards, a committed database. A CSC defect number tells you less than you think.",
    6: "Before the CVE set there is the ordinary defect backlog: a watchdog that reloads a card, a kernel that panics, and a leak that ends in an OOM ninety days later.",
    7: "Three CWE families in one hardening release: access control, resource lifetime, arithmetic. None is a remote-code-execution headline; all live in the control plane of a carrier router.",
    8: "The advisory is one document. The fix is a matrix: every release train, every platform, every SMU combination. There is no single version to upgrade to.",
    9: "Two chains, one device: an access-control path that ends in policy change, and an availability path that ends in reconvergence. Neither needs a payload on the wire.",
    10: "There is no OwlMan patch for a closed image. The remediation is an operating model: know your versions, shrink the management plane, and watch the boxes that cannot tell you they are sick.",
}


def build_story(part_no: int) -> dict:
    path = os.path.join(SRC, f"part-{part_no:02d}.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', fm.group(1), re.M))
    body = text[fm.end():]

    body = re.sub(r"^# .*$\n", "", body, count=1, flags=re.M)
    body = re.sub(r"!\[[^\]]*\]\(images/[^)]+\)\n?", "", body, count=1)

    html = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])

    fig1 = FIG1 % (PRODUCT, HERO[part_no])
    fig2 = FIG2 % (PRODUCT, f"part{part_no}.jpg")
    mnext = re.search(r"<p><strong>Next:", html)
    if mnext:
        html = html[:mnext.start()] + fig2 + "\n" + html[mnext.start():]
    else:
        html = html + "\n" + fig2

    bodytext = (fig1 + "\n" + html).strip()
    hometext = " ".join(HOMETEXT[part_no].split())

    print(f"part-{part_no:02d}: slug={meta['slug']} bodychars={len(bodytext)}")

    return {
        "title": meta["title"],
        "slug": meta["slug"],
        "hometext": hometext,
        "bodytext": bodytext,
        "status": "published",
        "comments_enabled": 1,
        "counter": 0,
        "rating_sum": 0,
        "rating_count": 0,
        "language": "en",
        "category_id": 413,
        "legacy_id": None,
        "author_name": "Site Admin",
    }


stories = [build_story(n) for n in range(1, 11)]

js = """const now = new Date();
const topic = ObjectId("%s");
const user = ObjectId("%s");
const stories = %s;
let inserted = 0, updated = 0;
for (const s of stories) {
  s.topic_id = topic; s.user_id = user; delete s._id;
  s.published_at = new Date(now); s.created_at = new Date(); s.updated_at = new Date();
  const r = db.stories.updateOne({slug: s.slug}, {$set: s}, {upsert: true});
  if (r.upsertedCount) inserted++; else if (r.modifiedCount) updated++;
}
print("inserted=" + inserted + " modified=" + updated);
""" % (TOPIC_ID, USER_ID, json.dumps(stories, indent=1))

out = "/home/sardius/.hermes/cache/scratch/cisco-iosxr-ingest.js"
with open(out, "w", encoding="utf-8") as fh:
    fh.write(js)
print("Wrote", out, "(", len(js), "bytes )")