# 剧情短片制作工作室

本轮从五个原始命题重新编写。每部的制作手册包含观众、完整人物卡、场地走位、道具状态与该片的排演方法。剧本可直接围读，分镜可在 Director Studio 中打开。默认项目为《滕王阁序 · 一冬》。

| 项目 | 这一集要回答的事 | 排演 | 制作手册 | 完整剧本 |
| --- | --- | ---: | --- | --- |
| 滕王阁序 · **一冬** | 王勃已经解开席带准备住下，什么能让他重新踏上探父的路？ | 75 秒 | [人物与西厢](projects/tengwang_pavilion/README.md) | [《一冬》](projects/tengwang_pavilion/episodes/ep01_one_winter/script.md) |
| 三国 · **门里量的** | 西县一家人迁往汉中，如何带走木柱上弟弟三年的身高？ | 54 秒 | [人物、内门与侧视图](production.md) | [《门里量的》](episodes/ep01_inside_mark/script.md) |
| 程序员重生 · **第二把椅子** | 能回到当年照相馆的儿子，能不能把拍照的那一刻交给母亲？ | 53 秒 | [人物与拍摄位](projects/reborn_coder/README.md) | [《第二把椅子》](projects/reborn_coder/episodes/ep01_second_chair/script.md) |
| 外星小偷 · **影子替谁谢幕** | 小偷偷走了舞台影皮，观众的掌声究竟该给谁？ | 51 秒 | [毛毡双偶与台口](projects/alien_thief/README.md) | [《影子替谁谢幕》](projects/alien_thief/episodes/ep01_shadow_call/script.md) |
| 半份 · **爸那碗什么味** | 同一位父亲煮过两种面，谁尝过他留给自己的那一碗？ | 62 秒 | [姐妹与旧厨房](projects/last_batch_omni12/README.md) | [《爸那碗什么味》](projects/last_batch_omni12/episodes/ep01_two_bowls/script.md) |

[五部定妆与场景总图](docs/cast-and-sets.jpg) · [编剧与现场排演方法](docs/industrial_ai_video_sop.md) · [Flow 库、角色和场景的用法](docs/flow-production-library.md) · [试镜与画面核验](docs/rehearsals.md)

## 在工作台使用

每个项目拥有自己的 `fact_sheet.toml`、`characters/profiles.toml`、`sets/` 和 `episodes/`。三国沿用工作台支持的仓库根项目位置。项目编号保持稳定，当前文学剧本与分镜均为本轮新稿。旧制作资料可在[退役档案](archive/rejected-20261130/README.md)查询。

```sh
python3 run_pipeline.py --list
python3 run_pipeline.py --project tengwang_pavilion --lint-ep 1
python3 run_pipeline.py --project sanguo --preview-ep 1
```

预演可在本地阅读片段时长、动作和参照图。账下的 Flow 项目及时间线由账号工作区保存。可发布的剧本、定妆、场地图和试演记录随仓库版本管理。
