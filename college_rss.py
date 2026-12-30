"""Generate an RSS 2.0 feed for 书院一活动集. Python 3.9+, standard library.

Run python college_rss.py in the cloud workspace on each check. A nonzero
exit means the feed did not refresh. Never use the previous file as new data.
"""
import html
import json
import os
import sys
import tempfile
import urllib.parse as url
import urllib.request as http
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path

BIZ = "Mzk2NDQzNzUwMg=="
ALBUM = "4087656307795394577"
SOURCE = "香港科技大学广州藏修书院"
SOURCE_USERNAME = "gh_d2eee04da5a7"
TAG_ID = "10996050806809034753"
TITLE = "书院活动集"
HOME = "https://mp.weixin.qq.com/mp/appmsgalbum?" + url.urlencode(
    {"__biz": BIZ, "action": "getalbum", "album_id": ALBUM})
API = HOME + "&count=100&is_reverse=1&f=json"
CN = timezone(timedelta(hours=8))


class NoRedirect(http.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Redirected. Check source availability.")


def fetch():
    with http.build_opener(NoRedirect).open(API, timeout=25) as response:
        body = response.read(4_000_001)
        if response.status != 200 or len(body) > 4_000_000:
            raise ValueError("Unexpected response")
        return json.loads(body)


def entries(data):
    if str(data["base_resp"]["ret"]) != "0":
        raise ValueError("Source returned an error")
    album = data["getalbum_resp"]
    info = album["base_info"]
    if (info["nickname"], info["username"]) != (SOURCE, SOURCE_USERNAME):
        raise ValueError("Unexpected source account")
    tag = url.urlsplit(info["public_tag_link"])
    tag_query = url.parse_qs(tag.query)
    if (tag.scheme != "https" or tag.hostname != "mp.weixin.qq.com"
            or tag.path != "/mp/publictag" or tag_query.get("action") != ["get"]
            or tag_query.get("tag_id") != [TAG_ID]):
        raise ValueError("Unexpected album tag")
    if not info["title"].strip():
        raise ValueError("Missing album title")
    seen = set()
    rows = []
    for item in album["article_list"]:
        parsed = url.urlsplit(html.unescape(item["url"]))
        query = url.parse_qs(parsed.query)
        clean = {k: query[k][0] for k in ("__biz", "mid", "idx", "sn")}
        if (parsed.hostname != "mp.weixin.qq.com" or parsed.path != "/s"
                or clean["__biz"] != BIZ or clean["mid"] != str(item["msgid"])
                or clean["idx"] != str(item["itemidx"]) or not clean["mid"].isdigit()
                or not clean["idx"].isdigit() or not clean["sn"].isalnum()):
            raise ValueError("Unexpected article identity")
        guid = "wx:" + BIZ.rstrip("=") + ":" + clean["mid"] + ":" + clean["idx"]
        if guid in seen:
            continue
        seen.add(guid)
        title = html.unescape(item["title"]).strip()
        stamp = int(item["create_time"])
        if not title or stamp <= 0:
            raise ValueError("Missing article metadata")
        link = "https://mp.weixin.qq.com/s?" + url.urlencode(clean)
        rows.append((stamp, guid, title, link))
    if not rows:
        raise ValueError("No articles returned")
    return sorted(rows, reverse=True)


def render(rows, album_title=TITLE):
    root = ET.Element("rss", version="2.0")
    channel = ET.SubElement(root, "channel")
    ET.SubElement(channel, "title").text = SOURCE + " · " + album_title
    ET.SubElement(channel, "link").text = HOME
    ET.SubElement(channel, "description").text = "书院活动合集，文章时间为发布时间。活动详情请看原文。"
    ET.SubElement(channel, "language").text = "zh-CN"
    ET.SubElement(channel, "lastBuildDate").text = format_datetime(datetime.now(CN))
    for stamp, guid, title, link in rows:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = title
        ET.SubElement(item, "link").text = link
        ET.SubElement(item, "guid", isPermaLink="false").text = guid
        ET.SubElement(item, "pubDate").text = format_datetime(datetime.fromtimestamp(stamp, CN))
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def update(target):
    data = fetch()
    rows = entries(data)
    album_title = data["getalbum_resp"]["base_info"]["title"].strip()
    xml = render(rows, album_title)
    articles = ET.fromstring(xml).findall("./channel/item")
    if [i.findtext("guid") for i in articles] != [r[1] for r in rows]:
        raise ValueError("RSS verification failed")
    if target.exists():
        prev = ET.parse(target).findall("./channel/item")
        if prev and prev[0].findtext("guid") not in {r[1] for r in rows}:
            raise ValueError("No overlap with latest known article. Check missing or reordered posts.")
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(xml)
    try:
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    print(len(articles), "articles")
    for i in articles[:2]:
        print(i.findtext("pubDate"), i.findtext("guid"), i.findtext("title"))


if __name__ == "__main__":
    try:
        update(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("college.xml"))
    except Exception as error:
        detail = str(error).replace("\r", " ").replace("\n", " ")
        sys.exit(f"RSS refresh failed ({type(error).__name__}): {detail}")
