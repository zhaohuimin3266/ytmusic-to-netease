// 网易云歌单操作 —— 在已登录的 music.163.com 页面 DevTools Console 里运行
// （终端直接调写接口会被风控 -462，必须从浏览器发）
// 用法：整段粘贴进 Console 定义好 ne，然后按需调用下面的函数，例如：
//   await ne.add("18540570310", [123, 456])
// Chrome 不让粘贴时先手打 allow pasting 回车。

var ne = (() => {
  const MOD = "00e0b509f6259df8642dbc35662901477df22677ec152b5ff68ace615bb7b725152b3ab17a876aea8a5aa76d2e417629ec4ee341f56135fccf695280104e0312ecbda92557c93870114af6c9d05c4f7f0c3685b7a46bee255932575cce10b424d813cfe4875d3e82047b97ddef52741d546b8e289dc6935b3ece0462db0a22b8e7";
  const csrf = (document.cookie.match(/__csrf=([^;]+)/) || [])[1] || "";
  const sleep = t => new Promise(s => setTimeout(s, t));
  // 加密请求 weapi（页面自带 window.asrsea）
  const call = async (path, d) => {
    d.csrf_token = csrf;
    const e = window.asrsea(JSON.stringify(d), "010001", MOD, "0CoJUm6Qyw8W8jud");
    return fetch("/weapi/" + path + "?csrf_token=" + csrf, {
      method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: "params=" + encodeURIComponent(e.encText) + "&encSecKey=" + e.encSecKey, credentials: "include",
    }).then(r => r.json());
  };
  const get = url => fetch(url, { credentials: "include" }).then(r => r.json());
  // 往歌单加/删歌，每 50 首一批
  const tracks = async (op, pid, ids) => {
    for (let i = 0; i < ids.length; i += 50) {
      const r = await call("playlist/manipulate/tracks", { op, pid: String(pid), trackIds: JSON.stringify(ids.slice(i, i + 50)), imme: "true" });
      console.log(op, pid, Math.min(i + 50, ids.length) + "/" + ids.length, r.code, r.message || "");
      await sleep(1500);
    }
  };
  return {
    call, get,
    me: async () => (await get("/api/nuser/account/get")).account.id,
    playlists: async () => { const uid = await ne.me(); return (await get("/api/user/playlist/?uid=" + uid + "&limit=1000&offset=0")).playlist; },
    trackIds: async pid => (await get("/api/v6/playlist/detail?id=" + pid + "&n=0")).playlist.trackIds.map(t => t.id),
    add: (pid, ids) => tracks("add", pid, ids),
    del: (pid, ids) => tracks("del", pid, ids),
    create: async name => { const r = await call("playlist/create", { name, privacy: "0", type: "NORMAL" }); console.log("create", name, r.code); return String(r.id || r.playlist.id); },
    remove: pid => call("playlist/remove", { ids: "[" + pid + "]" }),                 // 删除自己的歌单
    rename: (pid, name) => call("playlist/update/name", { id: String(pid), name }),
    tags: (pid, tags) => call("playlist/tags/update", { id: String(pid), tags }),     // tags 用 ; 分隔，必须是官方标签
    unsubPlaylist: pid => call("playlist/unsubscribe", { id: String(pid) }),         // 取消收藏别人的歌单
    unsubAlbum: id => call("album/unsub", { id: String(id) }),                        // 取消收藏专辑
    // 复制 src 全部歌曲到 dst，核对无误后再从 src 删除（用于"移动"）
    move: async (src, dst) => {
      const all = await ne.trackIds(src); await ne.add(dst, [...all].reverse());
      const have = new Set(await ne.trackIds(dst)); const ok = all.filter(i => have.has(i));
      console.log("已复制", ok.length, "/", all.length); await ne.del(src, ok);
    },
  };
})();
console.log("ne 已就绪");
