# 藏修书院活动预告 RSS

[订阅 RSS 2.0](https://raw.githubusercontent.com/Samsondog/college-events-rss/main/college.xml) · [查看刷新记录](https://github.com/Samsondog/college-events-rss/actions/workflows/refresh.yml) · [微信原合集](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=Mzk2NDQzNzUwMg%3D%3D&action=getalbum&album_id=4087656307795394577)

这是「香港科技大学广州藏修书院」公众号的「书院活动集」非官方订阅源。合集原名为「书院一活动集」。只覆盖公众号编辑收录进该合集的推送。首次验证时，合集有 91 篇，公开目录返回最近 20 条。文章和图片版权归原作者所有。

## 订阅内容

- 每条包含原始标题、文章发布时间、微信原文链接和固定 GUID。活动时间、地点和报名规则请以原文为准。
- GUID 由公众号标识、消息编号和同组文章序号组成。同一篇文章多次刷新仍使用同一个 GUID。
- 列表只读取公开目录，不收集微信登录信息、访问凭证或分享链接中的会话参数。定时运行无需个人电脑开机。

## 刷新与排错

GitHub Actions 使用标准 Linux 运行器。计划在北京时间每天 07:37 至 21:37 的每个小时第 37 分刷新。平台排队或缓存会造成延迟。频道的 lastBuildDate 表示最近一次成功生成时间；条目的 pubDate 表示文章发布时间。

目录为空、账号或合集标签标识不符、链接错误或上次最新条目消失时，任务会失败并保留最后一次成功结果。合集改名时，频道标题会跟随微信更新。遇到故障，请先查看刷新记录中的具体错误。若合集整理或一次新增大量文章导致新旧列表不再重合，请先核对原合集和缺失条目，再重新建立基线。

在 Actions 中打开 Refresh college RSS，使用 Run workflow 可手动刷新。也可在 Python 3.9+ 环境运行 `python3 college_rss.py college.xml`。脚本只依赖标准库。
