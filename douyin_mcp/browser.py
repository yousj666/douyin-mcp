"""浏览器补充模块：官方 CLI 没有的能力（本人身份点赞/评论/关注/收藏、推荐流）。

实现路线（按 ~/workspace/douyin-scroll-build/PHASE2.md 的结论）：
- Playwright + 系统 Chrome，持久 profile 只存在
  ~/.config/douyin-mcp/profile/（700），与官方 CLI 的授权、与用户其他
  抖音会话完全隔离，绝不复用。
- 登录只走抖音网页自己的扫码登录（douyin-mcp browser-login），不碰
  手机号/短信/密码。
- 写操作在已登录的 douyin.com 标签页内用页内 fetch 发出，让页面自身的
  JS 算 a_bogus 签名；本模块只传参、收原始回包，不伪造成功。
- 浏览器短命运行：每次操作用完即关（2GB 小机器也跑得动）。

诚实说明：写操作与推荐流的登录后链路在本沙箱无法实测（需要用户本人
扫码登录），工具返回抖音服务器的原始回包；未登录时一律返回
not_logged_in，绝不编造结果。
"""
import os
import re
import shutil
import time
import urllib.parse
import urllib.request

from . import errors

CONFIG_DIR = os.path.expanduser("~/.config/douyin-mcp")
PROFILE_DIR = os.path.join(CONFIG_DIR, "profile")
QR_PATH = os.path.join(CONFIG_DIR, "qr.png")
VIEWPORT = {"width": 1280, "height": 757}  # 实测视口（PROGRESS.md）
DOUYIN_HOME = "https://www.douyin.com/"


def _ensure_config_dir():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    try:
        os.chmod(CONFIG_DIR, 0o700)
    except OSError:
        pass


def find_chrome():
    """找系统 Chrome/Chromium：PATH、常见位置、CHROME_PATH 环境变量。"""
    env = os.environ.get("CHROME_PATH")
    if env and os.path.isfile(env):
        return env
    for name in ("chromium", "chromium-browser", "google-chrome",
                 "google-chrome-stable", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    for cand in ("/opt/meta-chromium/chrome",
                 "/usr/bin/chromium", "/usr/bin/google-chrome"):
        if os.path.isfile(cand):
            return cand
    return None


def chrome_available():
    return find_chrome() is not None


def parse_video_id(ref):
    """从视频链接或裸 ID 解析 aweme_id；短链会跟随跳转解析。"""
    ref = (ref or "").strip()
    if re.fullmatch(r"\d{5,}", ref):
        return ref
    m = re.search(r"/video/(\d{5,})", ref)
    if m:
        return m.group(1)
    m = re.search(r"aweme_id=(\d{5,})", ref)
    if m:
        return m.group(1)
    if "v.douyin.com" in ref or "douyin.com" in ref:
        try:
            req = urllib.request.Request(
                ref if ref.startswith("http") else "https://" + ref,
                headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                final = r.geturl()
            m = re.search(r"/video/(\d{5,})", final)
            if m:
                return m.group(1)
        except Exception:
            pass
    return None


def parse_sec_uid(ref):
    ref = (ref or "").strip()
    m = re.search(r"/user/([A-Za-z0-9_\-]+)", ref)
    if m:
        return m.group(1)
    return ref or None


class Browser:
    """短命浏览器会话：with 语句进出，退出时关闭并释放内存。"""

    def __init__(self, headed=False):
        self.headed = headed
        self._pw = None
        self._ctx = None
        self._page = None

    def __enter__(self):
        err = self.start()
        if err is not None:
            raise RuntimeError(err["error"]["message"])
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def start(self):
        """启动。失败返回错误信封，成功返回 None。"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return errors.err(
                "playwright_missing",
                "未安装 Playwright。请执行：pip install playwright，"
                "并用系统 Chrome（本机已备好，无需 playwright install chromium）。")
        exe = find_chrome()
        if not exe:
            return errors.err(
                "chrome_missing",
                "未找到系统 Chrome/Chromium。请安装 Chromium 或设置 CHROME_PATH。")
        _ensure_config_dir()
        os.makedirs(PROFILE_DIR, exist_ok=True)
        try:
            os.chmod(PROFILE_DIR, 0o700)
        except OSError:
            pass
        try:
            self._pw = sync_playwright().start()
            self._ctx = self._pw.chromium.launch_persistent_context(
                PROFILE_DIR,
                executable_path=exe,
                headless=not self.headed,
                viewport=VIEWPORT,
                args=["--no-sandbox", "--disable-dev-shm-usage",
                      "--disable-gpu", "--mute-audio", "--no-first-run"],
            )
            pages = self._ctx.pages
            self._page = pages[0] if pages else self._ctx.new_page()
        except Exception as e:
            self.close()
            return errors.err(
                "browser_start_failed",
                f"浏览器启动失败：{e}"[:300] + "。在普通机器上安装 Chrome/Chromium"
                "或设置 CHROME_PATH 指向浏览器可执行文件即可；"
                "本沙箱自带的浏览器不能被 Playwright 直接驱动。")
        return None

    def close(self):
        try:
            if self._ctx is not None:
                self._ctx.close()
        except Exception:
            pass
        try:
            if self._pw is not None:
                self._pw.stop()
        except Exception:
            pass
        self._ctx = None
        self._page = None
        self._pw = None

    # ---- 登录态 ----

    def cookies(self):
        try:
            return {c["name"]: c["value"] for c in self._ctx.cookies()}
        except Exception:
            return {}

    def is_logged_in(self):
        """登录态 = 有 sessionid Cookie（PROGRESS.md 的判定口径）。"""
        return bool(self.cookies().get("sessionid"))

    def clear_session(self):
        """退出浏览器会话：删掉整个 profile 目录内容。"""
        self.close()
        shutil.rmtree(PROFILE_DIR, ignore_errors=True)
        try:
            if os.path.exists(QR_PATH):
                os.remove(QR_PATH)
        except OSError:
            pass

    # ---- 页面操作 ----

    def goto_home(self):
        self._page.goto(DOUYIN_HOME, timeout=30000, wait_until="domcontentloaded")
        self._page.wait_for_timeout(2500)

    _CLICK_LOGIN_JS = """
    (() => {
      const els = [...document.querySelectorAll('button, a, div, span')];
      const btn = els.find(e => e.childElementCount <= 2 &&
        e.textContent.trim() === '登录' && e.offsetParent !== null);
      if (!btn) return 'no-login-button';
      btn.click();
      return 'clicked';
    })()
    """

    def qr_login(self, timeout=180, headed=False):
        """扫码登录：打开抖音首页 → 点“登录” → 截二维码 → 轮询登录态。

        返回 {ok, data:{status, qr_image_path, logged_in}}；
        status: success | pending | captcha | error。
        本函数不替用户扫码；扫码是用户的步骤。
        """
        self.headed = headed
        err = self.start()
        if err is not None:
            return err
        try:
            self.goto_home()
            if self.is_logged_in():
                return errors.ok({"status": "success", "logged_in": True,
                                  "qr_image_path": None,
                                  "note": "已有浏览器登录态，无需扫码"})
            try:
                self._page.evaluate(self._CLICK_LOGIN_JS)
            except Exception:
                pass
            self._page.wait_for_timeout(3000)
            qr = self._screenshot_qr()
            deadline = time.time() + timeout
            while time.time() < deadline:
                if self.is_logged_in():
                    return errors.ok({"status": "success", "logged_in": True,
                                      "qr_image_path": qr})
                self._page.wait_for_timeout(3000)
            return errors.ok({"status": "pending", "logged_in": False,
                              "qr_image_path": qr,
                              "note": "二维码已出，请用抖音 App 扫码；超时未扫到，"
                                      "请重新执行 browser-login 刷新二维码"})
        except Exception as e:
            return errors.err("browser_login_failed", f"扫码登录失败：{e}"[:300])
        finally:
            self.close()

    def _screenshot_qr(self):
        """截登录二维码（尽量只截二维码元素，失败则截全屏）。"""
        _ensure_config_dir()
        try:
            el = self._page.query_selector(
                "canvas, img[src*='qrcode'], img[src*='qr']")
            if el is not None:
                el.screenshot(path=QR_PATH)
            else:
                self._page.screenshot(path=QR_PATH)
        except Exception:
            try:
                self._page.screenshot(path=QR_PATH)
            except Exception:
                return None
        try:
            os.chmod(QR_PATH, 0o600)
        except OSError:
            pass
        return QR_PATH

    # ---- 页内 fetch（页面自身 JS 算签名） ----

    _FETCH_JS = """
    async (req) => {
      const r = await fetch(req.url, {method: req.method, credentials: 'include'});
      const t = await r.text();
      let j = null; try { j = JSON.parse(t); } catch(e) {}
      return {status: r.status, json: j, text: j === null ? t.slice(0, 500) : null};
    }
    """

    def page_fetch(self, method, url):
        """在已登录页面内发请求，返回 (http_status, parsed_json_or_None, raw_text)。"""
        res = self._page.evaluate(self._FETCH_JS,
                                  {"method": method, "url": url})
        return res["status"], res.get("json"), res.get("text")

    @staticmethod
    def _wrap_fetch_result(status, payload, raw_text):
        """把抖音回包包进统一信封：status_code==0 才算成功，其余原样返回。"""
        if isinstance(payload, dict) and payload.get("status_code") == 0:
            return errors.ok(payload)
        if isinstance(payload, dict) and payload.get("status_code") is not None:
            return errors.err("douyin_api_error",
                              f"抖音返回错误 status_code={payload.get('status_code')}",
                              {"raw": payload})
        if status == 401:
            return errors.not_logged_in("浏览器登录态已失效，请重新扫码：douyin-mcp browser-login")
        return errors.err("douyin_api_error",
                          f"抖音返回 HTTP {status}",
                          {"raw": payload if payload is not None else raw_text})

    # ---- 业务操作（登录后链路未实测，返回服务器原始回包） ----

    def feed(self, count=10):
        if not self.is_logged_in():
            return errors.not_logged_in("推荐流需要浏览器登录：douyin-mcp browser-login")
        url = ("https://www.douyin.com/aweme/v1/web/channel/feed/"
               "?device_platform=webapp&aid=6383&count=" + str(count))
        try:
            status, payload, raw = self.page_fetch("GET", url)
        except Exception as e:
            return errors.err("browser_fetch_failed", f"请求推荐流失败：{e}"[:300])
        return self._wrap_fetch_result(status, payload, raw)

    def digg(self, aweme_id):
        if not self.is_logged_in():
            return errors.not_logged_in("点赞需要浏览器登录：douyin-mcp browser-login")
        q = urllib.parse.urlencode({"device_platform": "webapp", "aid": 6383,
                                    "aweme_id": aweme_id, "type": 1})
        try:
            status, payload, raw = self.page_fetch(
                "POST", "https://www.douyin.com/aweme/v1/web/aweme/digg/?" + q)
        except Exception as e:
            return errors.err("browser_fetch_failed", f"点赞请求失败：{e}"[:300])
        return self._wrap_fetch_result(status, payload, raw)

    def comment_publish(self, aweme_id, text, reply_id=None):
        if not self.is_logged_in():
            return errors.not_logged_in("发评论需要浏览器登录：douyin-mcp browser-login")
        params = {"device_platform": "webapp", "aid": 6383,
                  "aweme_id": aweme_id, "text": text}
        if reply_id:
            params["reply_id"] = str(reply_id)
        q = urllib.parse.urlencode(params)
        try:
            status, payload, raw = self.page_fetch(
                "POST", "https://www.douyin.com/aweme/v1/web/comment/publish/?" + q)
        except Exception as e:
            return errors.err("browser_fetch_failed", f"发评论请求失败：{e}"[:300])
        return self._wrap_fetch_result(status, payload, raw)

    def collect(self, aweme_id):
        if not self.is_logged_in():
            return errors.not_logged_in("收藏需要浏览器登录：douyin-mcp browser-login")
        q = urllib.parse.urlencode({"device_platform": "webapp", "aid": 6383,
                                    "aweme_id": aweme_id, "type": 1})
        try:
            status, payload, raw = self.page_fetch(
                "POST", "https://www.douyin.com/aweme/v1/web/aweme/collect/?" + q)
        except Exception as e:
            return errors.err("browser_fetch_failed", f"收藏请求失败：{e}"[:300])
        return self._wrap_fetch_result(status, payload, raw)

    def follow(self, user_id):
        if not self.is_logged_in():
            return errors.not_logged_in("关注需要浏览器登录：douyin-mcp browser-login")
        q = urllib.parse.urlencode({"device_platform": "webapp", "aid": 6383,
                                    "user_id": user_id, "type": 1})
        try:
            status, payload, raw = self.page_fetch(
                "POST", "https://www.douyin.com/aweme/v1/web/user/follow/?" + q)
        except Exception as e:
            return errors.err("browser_fetch_failed", f"关注请求失败：{e}"[:300])
        return self._wrap_fetch_result(status, payload, raw)


def with_browser(fn, headed=False):
    """短命浏览器：启动 → 执行 fn(browser) → 关闭；启动失败直接返回错误信封。"""
    b = Browser(headed=headed)
    err = b.start()
    if err is not None:
        return err
    try:
        b.goto_home()
        return fn(b)
    except Exception as e:
        return errors.err("browser_op_failed", f"浏览器操作失败：{e}"[:300])
    finally:
        b.close()
