"""Read-only, fixed-host API adapters for Shotloop. Standard library only."""
import json
import os
import re
import time
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError

YT = "https://youtube.googleapis.com/youtube/v3/"
TT = "https://open.tiktokapis.com/v2/video/query/"
IG = "https://graph.instagram.com/"
GH = "https://api.github.com/repos/"
LIMIT = 5 * 1024 * 1024
FIELDS = {
    "youtube": {"viewCount":"views", "likeCount":"likes", "commentCount":"comments"},
    "tiktok": {"view_count":"views", "like_count":"likes", "share_count":"shares", "comment_count":"comments"},
    "instagram": {"views":"views","reach":"reach","saved":"saves","shares":"shares","likes":"likes","comments":"comments"},
    "github": {"stargazers_count":"stars", "forks_count":"forks", "subscribers_count":"subscribers"}
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def strict_json(raw, **kwargs):
    """Reject ambiguous JSON object keys and non-standard numeric constants."""
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "Duplicate JSON object key")
            result[key] = value
        return result

    def constant(_):
        raise ValueError("Non-finite JSON number")

    return json.loads(raw, object_pairs_hook=object_pairs, parse_constant=constant, **kwargs)


def env(key):
    value = os.getenv(key, "").strip()
    need(value and value.isascii() and all(32 < ord(c) < 127 for c in value), f"Set {key} in the local environment")
    return value


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(url, params, headers, body=None):
    target = url + ("?" + urlencode(params) if params else "")
    base = {"User-Agent":"Shotloop/3.0.1", "Accept":"application/json"}
    if body is not None:
        base["Content-Type"] = "application/json"
    req = Request(target, data=json.dumps(body).encode() if body is not None else None, headers={**base, **headers})
    for step in range(3):
        try:
            with build_opener(NoRedirect()).open(req, timeout=20) as fp:
                raw = fp.read(LIMIT+1)
            need(len(raw) <= LIMIT, "API response too large")
            data = strict_json(raw)
            need(isinstance(data, dict), "Unexpected API response")
            return data
        except HTTPError as exc:
            code = exc.code
            if code in {502, 503, 504} and step < 2:
                time.sleep(2**step)
                continue
            hint = {400:"check fields, scope and API version",401:"check authorization",403:"check access and quota",
                    404:"check object access",429:"rate limited, defer this request"}
            raise ValueError(f"HTTP {code}. " + hint.get(code, "Request stopped")) from None
        except (URLError, OSError, UnicodeError, json.JSONDecodeError):
            raise ValueError("No readable API response. Check connectivity and provider status.") from None


def valid_id(platform, value):
    masks = {"youtube":r"[A-Za-z0-9_-]{11}", "tiktok":r"[0-9]{1,25}", "instagram":r"[0-9]{1,32}",
             "github":r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9_.-]{1,100}"}
    need(isinstance(value, str) and re.fullmatch(masks[platform], value) and value.split("/")[-1] not in {".",".."},
         "Use provider object IDs, or owner/repository for GitHub")
    return value


def extract(provider, doc, media_id=None):
    """Return one observation per API object. Keep cumulative counters distinct."""
    fields = FIELDS[provider]
    if provider == "youtube":
        need(not doc.get("error"), "YouTube reported an error")
        for item in doc["items"]:
            key = valid_id(provider, item["id"])
            snippet = item.get("snippet", {})
            yield key, {new:item["statistics"][old] for old,new in fields.items() if old in item.get("statistics", {})}, {
                "url":"https://www.youtube.com/watch?v="+key, "published_at":snippet.get("publishedAt"),
                "creator":snippet.get("channelId"), "title":snippet.get("title")}
    elif provider == "tiktok":
        need(doc.get("error", {}).get("code") in (None,"ok"), "TikTok declined this query")
        for item in doc["data"]["videos"]:
            yield valid_id(provider,item["id"]), {new:item[k] for k,new in fields.items() if k in item}, {}
    elif provider == "instagram":
        key = valid_id(provider, media_id)
        need(not doc.get("error") and not doc.get("paging",{}).get("next"), "Check Instagram response or paging")
        row = {}
        for item in doc["data"]:
            name = item["name"]
            if name not in fields:
                continue
            need(item.get("period") == "lifetime", "Only lifetime media insights fit this adapter")
            need(fields[name] not in row, "Duplicate insight")
            if item.get("id"):
                need(str(item["id"]).split("/")[0] == key, "Different Instagram media ID")
            values = item.get("values", [])
            need(len(values) == 1 and "value" in values[0], "Expected one lifetime value per media metric")
            row[fields[name]] = values[0]["value"]
        yield key, row, {}
    elif provider == "github":
        need(doc.get("private") is False, "Public repositories only")
        key = valid_id(provider, doc["full_name"])
        yield key, {new:doc[k] for k,new in fields.items() if k in doc}, {"url":"https://github.com/"+key}


def pull(provider, ids, metrics=None):
    limit = {"youtube":50, "tiktok":20, "instagram":1, "github":1}[provider]
    need(0 < len(ids) <= limit and len(set(ids)) == len(ids), f"Provide 1 to {limit} distinct IDs")
    for item in ids:
        valid_id(provider,item)
    if metrics and provider != "instagram":
        raise ValueError("Only Instagram accepts --metrics")
    if provider == "youtube":
        doc = request(YT+"videos", {"part":"snippet,statistics","id":",".join(ids),
                       "fields":"items(id,snippet(publishedAt,channelId,title),statistics(viewCount,likeCount,commentCount))"},
                      {"x-goog-api-key":env("YOUTUBE_API_KEY")})
    elif provider == "tiktok":
        doc = request(TT, {"fields":"id,"+",".join(FIELDS[provider])},
                      {"Authorization":"Bearer "+env("TIKTOK_ACCESS_TOKEN")}, {"filters":{"video_ids":ids}})
    elif provider == "instagram":
        version = env("INSTAGRAM_API_VERSION")
        need(re.fullmatch(r"v[0-9]{1,3}\.[0-9]+",version),"Use the Instagram Login API version enabled in your app")
        names = metrics.split(",") if metrics else ["reach","saved","shares"]
        need(set(names) <= set(FIELDS[provider]),"Use supported media-level Instagram metrics")
        doc = request(IG+version+"/"+ids[0]+"/insights", {"metric":",".join(names)},
                      {"Authorization":"Bearer "+env("INSTAGRAM_ACCESS_TOKEN")})
    else:
        doc = request(GH+ids[0], {}, {"Accept":"application/vnd.github+json"})
    items = list(extract(provider, doc, ids[0]))
    found = {i[0].lower() if provider == "github" else i[0] for i in items}
    need(found <= {i.lower() if provider == "github" else i for i in ids}, "Unexpected object in response")
    return items


def discover(query, region, limit, since=None):
    need(1 <= limit <= 50 and re.fullmatch("[A-Z]{2}", region) and query.strip(), "Check query, region and limit")
    params = {"q":query, "part":"snippet", "type":"video", "maxResults":limit,
              "regionCode":region, "order":"relevance", "fields":"items(id(videoId))"}
    if since:
        params["publishedAfter"] = since
    res = request(YT+"search",params,{"x-goog-api-key":env("YOUTUBE_API_KEY")})
    ids = list(dict.fromkeys(x["id"]["videoId"] for x in res["items"]))
    need(ids,"No videos found")
    return ids, pull("youtube", ids)
