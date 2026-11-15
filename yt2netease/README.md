# YouTube Music → 网易云 歌单搬运（2026-10-30 留档）

把 YT Music 的 Liked（或任意歌单）搬到网易云歌单。2026-10-30 实际跑过一次：699 条 Liked → 网易云 `youtube` 歌单 570 首；又从中拆出 `The Weeknd`（75）和 `伍佰`（12）两个歌手歌单。

> ⚠️ 不要把 `browser.json`、`MUSIC_U`、生成的 `.js` 以外的任何 cookie 提交或分享。

---

## 核心结论（先看这个）

1. **网易云"读"可以在终端做，"写"不行。** 终端里调用加歌接口（`/api/...` 和加密的 `/weapi/...` 都试过）一律返回
   `-462 检测到您的网络环境存在风险`。
   **解法：** 生成一段 JS，在已登录的 **music.163.com 页面的 DevTools Console** 里运行。页面自带的 `window.asrsea` 负责 weapi 加密，请求从浏览器发出，能过风控。
2. **匹配要按"歌名 + 歌手 + 时长"打分**，时长用来区分原版 / remix / sped up / live。
3. **没对上的先分类，再定向补**，不要盲目全部换说法重搜（用户明确要求）。

---

## 目录

| 文件 | 作用 |
|---|---|
| `0_export_liked.py` | 用 ytmusicapi 导出 YT Liked → `liked.json` |
| `1_match.py` | 每首歌去网易云搜索并打分 → `matches.json` |
| `2_rescore.py` | 对没满分的做繁简转换 / 去 feat. 后重新判断 → `ok2.json`、`rest.json` |
| `3_make_add_script.py` | 生成浏览器 Console 加歌脚本并 `pbcopy` 到剪贴板 |

依赖：`pip install ytmusicapi pycryptodome zhconv`

工作目录（下文的 `$W`）随便找个临时文件夹，所有中间 JSON 都放那里。

---

## 步骤

### 0. 两边登录

**YT Music**（`browser.json`，详见上级目录的 README.md）
1. Chrome 打开 music.youtube.com → F12 → **Network**，Filter 填 `browse`
2. 刷新可能抓不到（首页数据是内嵌的）→ **点左侧 Library**，就会出现 `browse?prettyPrint=false`
3. 右键 → Copy → **Copy as cURL**，交给 Claude 转成 headers 再 `ytmusicapi browser --file browser.json`

**网易云**（只用于终端里"读"自己的歌单，"写"不需要）
- music.163.com → F12 → **Application** → Storage → Cookies → `https://music.163.com` → 复制 `MUSIC_U`
- ⚠️ 别点 Application 页里的 "Clear selected"，会登出
- 终端读接口：`Cookie: os=pc; MUSIC_U=...`
- 验证：`curl -s https://music.163.com/api/nuser/account/get -H 'Referer: https://music.163.com/' -H "Cookie: os=pc; MUSIC_U=..."`

### 1. 导出 + 匹配

```bash
python yt2netease/0_export_liked.py $W
python yt2netease/1_match.py $W        # 699 首约 10 分钟，建议后台跑：nohup ... &
python yt2netease/2_rescore.py $W
```

`1_match.py` 打分规则（满分 8）：
- 歌名完全一致 +3（包含关系 +1）
- 歌手有交集 +3
- 时长差 ≤ 5 秒 +2
- 搜索接口：`POST https://music.163.com/api/cloudsearch/pc`，参数 `s, type=1, limit`，不需要登录

> 注：搜索结果里的 `privilege.st` 在海外 IP 下大多是 -100（看起来"不能播"），**不要拿它过滤**，加进歌单不受影响。

`2_rescore.py` 对非满分的再判断：繁→简（zhconv）、去掉 `(feat. …)`，然后
- 歌名一致 + 歌手对上 + 时长差 ≤ 3 秒 → 通过
- 歌名一致 + 时长差 ≤ 1 秒但**歌手没对上** → 仍需人工过一眼，**中文歌常是翻唱**（例：半島鐵盒 → 沈小宇、我的心下起了雪 → 林月）

### 2. 生成加歌脚本 → 浏览器运行

```bash
# 加进已有歌单（会跳过已有的需自己先过滤，见下）
python yt2netease/3_make_add_script.py add <歌单id> $W/ids.json
# 新建歌单（可一次建多个，如按歌手拆）
python yt2netease/3_make_add_script.py new $W/groups.json
```

然后：music.163.com → F12 → **Console** → `Cmd+V` → 回车。
- Chrome 不让粘贴时先手打 `allow pasting` 回车
- 每 50 首一批，间隔 1.5 秒，最后打印 `完成: … 成功 X 首`
- **生成脚本后不要再复制别的东西**，否则剪贴板被覆盖

ids 的顺序：传 `reversed(liked)` 的顺序，最新点赞的会在歌单最上面。

加之前先查歌单已有的歌，避免重复：
```bash
curl -s 'https://music.163.com/api/v6/playlist/detail?id=<歌单id>&n=0' \
  -H 'Referer: https://music.163.com/' -H "Cookie: os=pc; MUSIC_U=..."   # → playlist.trackIds[].id
```
查歌名/歌手：`POST https://music.163.com/api/song/detail`，参数 `ids=[...]`（每次 ≤200）。

### 3. 没对上的：先分类，再处理

2026-10-30 那次剩下 ~120 首，分类和处理方式：

| 类别 | 例子 | 处理 |
|---|---|---|
| ① 写法不同，第一轮其实已搜到 | 陶喆「普通朋友 - Regular friends」、G.E.M.「句号 - Full Stop」、Miserable Faith「Xi-Hu」→ 痛仰「西湖」 | 直接加 |
| ② 写法不同，需用中文名定向搜 | Elva Hsiao「Missing Heartbeat」→ 萧亚轩「遗失的心跳」 | 定向搜「中文歌名 中文歌手」，核对时长 |
| ③ 版权 | 周杰倫、吴亦凡、BTS | 跳过 |
| ④ 特殊版本 | DJ 版、sped up、emo 版、乐队版、Live | 跳过（用户规则：**不要其他 version**） |
| ⑤ 同名同歌手，时长差大 | Top Off、WILDFLOWER、Love Songs | 问用户（这次选择加） |
| ⑥ YT 上是视频/歌词视频/MV | 「Drake - One Dance (Lyrics)」、「Dawn of us [MV]」 | 按网易云正式版加 |
| ⑦ 第一轮搜偏了 | 英文 feat. 歌：Knife Talk、Fair Trade、Open Arms… | 定向搜「歌名 主歌手」，取歌手+时长都对的 |

常用歌手别名（YT 英文名 → 网易云）：David Tao→陶喆、Miserable Faith→痛仰乐队、Elva Hsiao→萧亚轩、Janice Vidal→卫兰、Cyndi Wang→王心凌、Khalil Fong→方大同、waa wei→魏如萱、Jackson Wang→王嘉尔、Jay Park→朴宰范、Masiwei→马思唯、Sunset Rollercoaster→落日飞车、Chuckleberry Fan→回春丹、G.E.M.→G.E.M.邓紫棋、Heize→헤이즈/Heize。

### 4. 按歌手拆歌单

从目标歌单取全部歌曲详情，按 `artists[].name` 包含歌手名筛选（含合作曲），组成
`{"The Weeknd": [...], "伍佰": [...]}` 存成 groups.json，用 `3_make_add_script.py new` 生成脚本。

---

## 账号信息（非敏感）

- 网易云账号：Cherry_laa（uid 611297360）
- YT Liked 镜像歌单：`Daily Mix`（原名 youtube），id `18540570310`（570 首）
- 歌手歌单：`The Weeknd` id `18542778220`（75 首）、`伍佰` id `18542893554`（12 首）
- 风格歌单（从 Daily Mix 按歌手复制，见 backups/style_playlists_preview.md）：`Night Drive` Phonk/抖音向 18542932519（38）、`收敛水` 华语说唱 18542865771（36）、`Late At Night` 欧美说唱 18542746351（89）、`Snooze` R&B 18542781210（58）；华语乐队 39 首并入 `Somewhere Only We Know` 7044730793（66）
- `旧日` 3145911901（616）：原「喜欢的音乐」全部歌曲，之后喜欢的音乐已清空
- 2026-10-30 还做了：取消收藏全部 32 个他人歌单、删除 5 个歌单、清空 02–05，备份见 `backups/`

## 最终歌单结构（2026-10-30 收尾）

| 歌单 | id | 首数 | 标签 | 内容 |
|---|---|---|---|---|
| Daily Mix | 18540570310 | 569 | 欧美/华语/流行 | YT Liked 总表 |
| 旧日 | 3145911901 | 584 | 华语/怀旧/流行 | 原「喜欢的音乐」，已删 32 首灰色 |
| Somewhere Only We Know | 7044730793 | 72 | 华语/摇滚/民谣 | 华语乐队/独立 + 原 Dear Mary |
| Vanilla | 6776785879 | 30 | 华语/流行/清新 | 原 BGMMM |
| 沉溺 | 18542924623 | 51 | 华语/网络歌曲/伤感 | 抖音小歌、DJ 版、伤感口水歌 |
| Night Drive | 18542932519 | 38 | 电子/夜晚/驾车 | Phonk / sped up |
| 收敛水 | 18542865771 | 36 | 华语/说唱 | 华语说唱 |
| Late At Night | 18542746351 | 89 | 欧美/说唱/夜晚 | 欧美说唱 |
| Snooze | 18542781210 | 58 | 欧美/R&B/Soul/放松 | R&B（不含 The Weeknd） |
| The Weeknd | 18542778220 | 75 | 欧美/R&B/Soul/流行 | |
| 伍佰 | 18542893554 | 12 | 华语/摇滚/怀旧 | |

所有歌单目前为公开。已删除：02–05、Dear Mary、2021/2022 年度歌单、for Jackson、Jackson、bgm；已取消收藏全部他人歌单和 5 张专辑。

## 网易云日常操作速查（整理歌单用）

所有"写"操作都要在 music.163.com 的 Console 里跑。先把 `netease_console_ops.js` 整段粘进去，然后：

| 想做什么 | Console 里输入 |
|---|---|
| 看我所有歌单 | `(await ne.playlists()).forEach(p=>console.log(p.id,p.trackCount,p.name,p.tags))` |
| 往歌单加歌 | `await ne.add("歌单id", [歌曲id, ...])` |
| 从歌单删歌 | `await ne.del("歌单id", [歌曲id, ...])` |
| 清空歌单（保留歌单） | `await ne.del("歌单id", await ne.trackIds("歌单id"))` |
| 把 A 的歌全移到 B | `await ne.move("A的id", "B的id")` |
| 新建歌单 | `await ne.create("名字")`（默认公开） |
| 删除歌单 | `await ne.remove("歌单id")` |
| 改名 | `await ne.rename("歌单id", "新名字")` |
| 打标签 | `await ne.tags("歌单id", "华语;说唱;夜晚")` |
| 取消收藏别人的歌单 | `await ne.unsubPlaylist("歌单id")` |
| 取消收藏专辑 | `await ne.unsubAlbum("专辑id")` |

- "喜欢的音乐"也是一个普通歌单（id 947153390），从里面 `del` 就等于取消喜欢。
- 歌单"隐私/公开"没做脚本，在 App 里：歌单 → `…` → 编辑歌单信息。封面同理。
- **官方标签**（只能从这里选，每个歌单最多 3 个）：
  - 语种：华语 欧美 日语 韩语 粤语
  - 风格：流行 摇滚 民谣 电子 舞曲 说唱 轻音乐 爵士 乡村 R&B/Soul 古典 民族 英伦 金属 朋克 蓝调 雷鬼 世界音乐 拉丁 New Age 古风 后摇 Bossa Nova
  - 情感：怀旧 清新 浪漫 伤感 治愈 放松 孤独 感动 兴奋 快乐 安静 思念
  - 场景：清晨 夜晚 学习 工作 午休 下午茶 地铁 驾车 运动 旅行 散步 酒吧
  - 主题：综艺 影视原声 ACG 儿童 校园 游戏 70后 80后 90后 00后 网络歌曲 KTV 经典 翻唱 吉他 钢琴 器乐 榜单
  - 官方列表接口：`GET https://music.163.com/api/playlist/catalogue`

### 终端里只读的查询（需要 MUSIC_U）

- 收藏的专辑：`POST /api/album/sublist`，`limit=1000&offset=0&total=true`
- 查灰色歌：`/api/v6/playlist/detail?id=<id>&n=1000` 的 `privileges[]`：`st < 0` = 下架/无版权（手机上灰色）；`st == 0 且 pl == 0` = 需单独购买专辑
- 登录状态下所有 VIP 歌都显示可播；不登录时海外 IP 会把大量歌显示为 `st=-100`，别被骗

### 习惯 / 规矩

- 任何删除、清空、取消收藏前先把清单备份成 json（`backups/` 里的 json 都是这么来的）。
- "移动"一律先复制、核对、再删源。
- 生成给 Console 的脚本先 `node --check` 一遍再给用户，避免语法错误整段不执行。
