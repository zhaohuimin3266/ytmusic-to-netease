# 导出 YT Music Liked 到 <工作目录>/liked.json
# 用法: python 0_export_liked.py <工作目录>     (需要项目根目录下有效的 browser.json)
import json, os, sys
from ytmusicapi import YTMusic

S = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
yt = YTMusic(os.path.join(ROOT, 'browser.json'))
tracks = yt.get_liked_songs(limit=None)['tracks']
json.dump(tracks, open(f'{S}/liked.json', 'w'), ensure_ascii=False)
print('liked:', len(tracks))
