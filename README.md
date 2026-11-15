# ytmusic-to-netease

个人音乐歌单整理工具：YouTube Music ⇄ 网易云音乐。

| 目录 / 文件 | 内容 |
|---|---|
| 本文件（下文） | YouTube Music 认证（`browser.json`）和 ytmusicapi 日常用法 |
| [`yt2netease/README.md`](yt2netease/README.md) | **YT Music → 网易云搬歌完整流程**、网易云歌单操作速查、官方标签表、最终歌单结构 |
| [`yt2netease/netease_console_ops.js`](yt2netease/netease_console_ops.js) | 网易云操作工具（在 music.163.com 的 DevTools Console 里用：加/删歌、建/删/改名歌单、打标签、取消收藏） |
| `yt2netease/0_…3_*.py` | 导出 YT Liked → 网易云搜索匹配 → 重新打分 → 生成 Console 加歌脚本 |
| `yt2netease/backups/` | 2026-10-30 整理歌单时每次删除/清空前的备份 |

> ⚠️ `browser.json`（YT 登录态）和网易云 `MUSIC_U` 等于账号凭证，已在 `.gitignore` 里排除，永远不要提交。

---

## YouTube Music 歌单自动化

用 `ytmusicapi` 在 Python 里读写自己 YT Music 的歌单 / library / liked songs。

---

## 一次性环境准备

任选一个 Python 3.10+ 环境(**不要用 conda base**),装:

```bash
pip install ytmusicapi
```

确认:

```bash
python -c "import ytmusicapi; print(ytmusicapi.__version__)"
```

---

## 一次性认证(生成 `browser.json`)

YT Music 没有公开 API。`ytmusicapi` 通过模拟你浏览器的请求来工作,所以需要**复制一次你浏览器里登录态的 headers**,存成 `browser.json`。

> ⚠️ **不需要 Google Cloud Console,不需要建项目,不需要 OAuth client,不需要 client_secret**。如果有教程让你去 Google Cloud 创建 OAuth client、走 device flow,那是另一条已经被 Google 封死的路(YT Music 内部 API 对 OAuth token 一律返回 HTTP 400)。直接照下面做就行。

### 步骤

1. 桌面浏览器打开 `https://music.youtube.com`,**确保已登录目标账号**
2. F12 打开 DevTools → **Network** 标签
3. Filter 框输入 `/browse`
4. 在 YT Music 页面**刷新一下**(Cmd+R / Ctrl+R)
5. Network 列表里会出现 `browse?...` 的 POST 请求(状态 200)
6. 右键该请求 → **Copy** → **Copy as cURL (bash)**
7. 回终端:
   ```bash
   pbpaste > /tmp/curl.txt    # macOS
   # Linux: xclip -o > /tmp/curl.txt
   # Windows PowerShell: Get-Clipboard > /tmp/curl.txt
   ```
8. **让 Claude Code 把 cURL 转成纯 header 格式**(`Name: value` 一行一行)存到 `/tmp/headers.txt`。**必须包含**这些字段:
   - `cookie`
   - `authorization`
   - `x-goog-authuser`
   - `x-goog-visitor-id`
   - `user-agent`
   - `x-youtube-client-name`
   - `x-youtube-client-version`
   - `origin`
   - `referer`
   - `content-type`
   - `accept`

   (`x-browser-*` / `sec-ch-ua-*` 这种可省略。`-b 'xxx'` 里的内容要转成 `cookie: xxx`。)

9. 生成 `browser.json`:
   ```bash
   ytmusicapi browser --file ./browser.json < /tmp/headers.txt
   ```
10. 验证(能打印歌单数就 OK):
    ```bash
    python -c "from ytmusicapi import YTMusic; print(len(YTMusic('browser.json').get_library_playlists(limit=100)))"
    ```

---

## 日常用法

```python
from ytmusicapi import YTMusic
yt = YTMusic('browser.json')

# 读
yt.get_library_playlists(limit=100)
yt.get_liked_songs(limit=5000)
yt.get_playlist(playlistId, limit=None)
yt.search('song name', filter='songs')   # filter: songs/albums/artists/playlists/videos

# 写
yt.create_playlist(title, description, privacy_status='PRIVATE')
yt.add_playlist_items(playlistId, [videoId, ...])
yt.remove_playlist_items(playlistId, [{'videoId': ..., 'setVideoId': ...}])  # 从 get_playlist 的 tracks 里取
yt.edit_playlist(playlistId, title=..., description=..., moveItem=(fromSetVideoId, toSetVideoId))
yt.delete_playlist(playlistId)
```

完整 API: https://ytmusicapi.readthedocs.io/

---

## 认证过期(报 401 / 403 / "Unauthorized")

cookie 通常几周到几个月失效。失效时**重做"一次性认证"那节的全部步骤**——同一个流程,覆盖 `browser.json` 即可。

---

## 已知坑

- **不要走 OAuth 路径**:Google 已在 YT Music 内部 API 禁用 OAuth 客户端,所有请求返回 HTTP 400。只用 browser 认证。
- **`ytmusicapi` 1.12.0 的 OAuth CLI 还有个 `refresh_token_expires_in` 字段 bug**,无论如何别用 OAuth。
- **不要用 conda `base` 环境**,容易冲突。
- `browser.json` 含登录态,**永远不要提交到 git / 公开分享**。建议 `.gitignore` 加上 `browser.json` 和 `oauth.json`。
- 桌面浏览器请求才有完整 headers,**手机浏览器抓的不够用**。
