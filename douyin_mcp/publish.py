"""发视频（抖音开放平台 video.create 接口）。

官方 CLI 1.0.10 没有发视频命令，本模块直接调开放平台接口：
  1. POST https://open.douyin.com/video/upload/（multipart，字段 video）
     -> video_id
  2. POST https://open.douyin.com/video/create/（JSON：video_id、text）
     -> item_id，视频发布成功

前提：开发者平台（open.douyin.com）自建应用并申请到 video.create 权限，
把 access_token 填进配置。没有 Key 时工具直接返回 publish_key_missing，
并告诉用户去哪里申请、填哪里——绝不拿官方 CLI 的扫码令牌去试，
实测那张令牌调 video/create 会被回 2190002 access_token无效。
"""
import json
import mimetypes
import os
import urllib.error
import urllib.request
import uuid

from . import errors

PUBLISH_CONFIG = os.path.expanduser("~/.config/douyin-mcp/publish.json")
UPLOAD_URL = "https://open.douyin.com/video/upload/"
CREATE_URL = "https://open.douyin.com/video/create/"

KEY_MISSING_MESSAGE = (
    "未配置发视频的 Key。请先去抖音开放平台 open.douyin.com 自建应用，"
    "申请 video.create（视频发布）权限，拿到 access_token 后填进 "
    f"{PUBLISH_CONFIG}（JSON，字段 access_token；文件权限建议 600），"
    "或设置环境变量 DOUYIN_PUBLISH_ACCESS_TOKEN，再重新调用。"
    "没有这个 Key 发不了视频，官方 CLI 的扫码登录也代替不了它。"
)


def load_access_token():
    """环境变量优先，其次配置文件。返回 (token, None) 或 (None, 错误信封)。"""
    tok = (os.environ.get("DOUYIN_PUBLISH_ACCESS_TOKEN") or "").strip()
    if tok:
        return tok, None
    if os.path.isfile(PUBLISH_CONFIG):
        try:
            data = json.load(open(PUBLISH_CONFIG))
        except Exception as e:
            return None, errors.err("publish_config_bad",
                                    f"发视频配置文件损坏：{PUBLISH_CONFIG}：{e}")
        tok = (data.get("access_token") or "").strip()
        if tok:
            return tok, None
    return None, errors.err("publish_key_missing", KEY_MISSING_MESSAGE,
                            {"config_path": PUBLISH_CONFIG})


def _parse_openapi(payload):
    """解析开放平台回包：extra.error_code 或 data.error_code 非 0 即失败。"""
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        return None, errors.err("publish_bad_response",
                                f"开放平台返回了非 JSON：{payload[:300]}")
    if not isinstance(data, dict):
        return None, errors.err("publish_bad_response",
                                f"开放平台返回异常：{payload[:300]}")
    extra = data.get("extra") or {}
    inner = data.get("data") or {}
    code = extra.get("error_code", 0)
    if code in (None, 0):
        code = inner.get("error_code", 0) if isinstance(inner, dict) else 0
    if code not in (None, 0):
        desc = (extra.get("description") or inner.get("description")
                or "开放平台返回错误")
        return None, errors.err("publish_api_error", str(desc),
                                {"error_code": code, "raw": data})
    return data.get("data") or {}, None


def _post(url, token, body, headers, timeout):
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode(errors="replace"), None
    except urllib.error.HTTPError as e:
        return e.read().decode(errors="replace"), None
    except Exception as e:
        return None, errors.err("publish_network_error",
                                f"请求开放平台失败：{type(e).__name__}：{e}")


def _upload(path, token):
    """上传视频文件，返回 video_id。"""
    boundary = uuid.uuid4().hex
    filename = os.path.basename(path)
    ctype = mimetypes.guess_type(path)[0] or "video/mp4"
    with open(path, "rb") as f:
        blob = f.read()
    parts = [
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="video"; filename="{filename}"\r\n'.encode(),
        f"Content-Type: {ctype}\r\n\r\n".encode(),
        blob,
        f"\r\n--{boundary}--\r\n".encode(),
    ]
    body = b"".join(parts)
    raw, err = _post(UPLOAD_URL, token, body, {
        "access-token": token,
        "Content-Type": f"multipart/form-data; boundary={boundary}",
    }, timeout=300)
    if err:
        return None, err
    data, err = _parse_openapi(raw)
    if err:
        return None, err
    vid = data.get("video_id")
    if not vid:
        return None, errors.err("publish_upload_failed",
                                "上传未返回 video_id", {"raw": data})
    return vid, None


def publish_video(path, text=""):
    """发视频：先上传拿 video_id，再调 create 发布。无 Key 时直接报缺 Key。"""
    if not path or not os.path.isfile(path):
        return errors.err("bad_argument", f"视频文件不存在：{path}")
    if os.path.getsize(path) == 0:
        return errors.err("bad_argument", f"视频文件为空：{path}")
    token, err = load_access_token()
    if err:
        return err
    video_id, err = _upload(path, token)
    if err:
        return err
    raw, err = _post(CREATE_URL, token,
                     json.dumps({"video_id": video_id,
                                 "text": text or ""}).encode(),
                     {"access-token": token,
                      "Content-Type": "application/json"},
                     timeout=120)
    if err:
        return err
    data, err = _parse_openapi(raw)
    if err:
        return err
    return errors.ok({"video_id": video_id,
                      "item_id": data.get("item_id"),
                      "text": text or ""})
