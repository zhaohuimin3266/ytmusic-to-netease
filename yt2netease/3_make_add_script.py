# 生成在浏览器 Console 里运行的网易云加歌脚本，并复制到剪贴板 (macOS)
# 用法:
#   加进已有歌单:   python 3_make_add_script.py add  <歌单id> <ids.json>
#   新建歌单再加:   python 3_make_add_script.py new  <groups.json>     # {"歌单名": [id, ...], ...}
# ids.json 是网易云歌曲 id 的 JSON 数组
import json, subprocess, sys

MOD = ("00e0b509f6259df8642dbc35662901477df22677ec152b5ff68ace615bb7b725152b3ab17a876aea8a5aa76d2e417629ec4ee341f56135fccf"
       "695280104e0312ecbda92557c93870114af6c9d05c4f7f0c3685b7a46bee255932575cce10b424d813cfe4875d3e82047b97ddef52741d546b8e28"
       "9dc6935b3ece0462db0a22b8e7")

TEMPLATE = '''(async()=>{
const jobs=%s;  // [{name, pid, ids}]  pid 为空则新建歌单
const MOD="%s";
if(!window.asrsea){console.log("请在 music.163.com 首页运行");return;}
const csrf=(document.cookie.match(/__csrf=([^;]+)/)||[])[1]||"";
const call=async(path,d)=>{d.csrf_token=csrf;const e=window.asrsea(JSON.stringify(d),"010001",MOD,"0CoJUm6Qyw8W8jud");
 return fetch("/weapi/"+path+"?csrf_token="+csrf,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},
  body:"params="+encodeURIComponent(e.encText)+"&encSecKey="+e.encSecKey,credentials:"include"}).then(r=>r.json());};
for(const job of jobs){
 let pid=job.pid;
 if(!pid){const c=await call("playlist/create",{name:job.name,privacy:"0",type:"NORMAL"});
  if(c.code!==200){console.log("建歌单失败",job.name,c.code,c.message);continue;}
  pid=String(c.id||c.playlist.id);console.log("已建歌单",job.name,pid);}
 let ok=0;
 for(let i=0;i<job.ids.length;i+=50){
  const chunk=job.ids.slice(i,i+50);
  const r=await call("playlist/manipulate/tracks",{op:"add",pid,trackIds:JSON.stringify(chunk),imme:"true"});
  console.log(job.name||pid,(i+chunk.length)+"/"+job.ids.length,r.code,r.message||"");
  if(r.code===200) ok+=chunk.length;
  await new Promise(s=>setTimeout(s,1500));
 }
 console.log("完成: "+(job.name||pid)+" 成功 "+ok+" 首");
}
})();'''

mode = sys.argv[1]
if mode == 'add':
    jobs = [{'name': '', 'pid': sys.argv[2], 'ids': json.load(open(sys.argv[3]))}]
else:
    jobs = [{'name': k, 'pid': '', 'ids': v} for k, v in json.load(open(sys.argv[2])).items()]
js = TEMPLATE % (json.dumps(jobs, ensure_ascii=False), MOD)
subprocess.run('pbcopy', input=js.encode())
print('已复制到剪贴板:', ', '.join(f"{j['name'] or j['pid']}={len(j['ids'])}首" for j in jobs))
