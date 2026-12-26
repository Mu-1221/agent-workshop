# 工坊接手入口

从本目录的上一级项目根工作。先读项目自己的现行说明。普通任务可直接做，已有进度页就链接它。以下路径均相对 .agent-workshop。

| 功能 | 位置 | 使用范围 |
|---|---|---|
| 订单台 | orders/orders.json、orders/questions.json | 目标、停法、未决项和下一步 |
| 后院 | playground/ | 可逆试验，勿放唯一原件 |
| 铁匠铺 | tools/cards.json | 只登记工具，不自动执行 |
| 搭台子 | envs/ | 项目级临时环境，目录本身没有安全隔离 |
| 闸门 | gate/boundaries.md | 记录实际操作边界，强制权限由宿主负责 |
| 账房 | ledger/evidence.json | 成果、证据和所支持的结论 |
| 图书馆 | library/index.md | 现行资料、方法与局限的索引 |

接手时留意项目内影响当前目标的新决定，按确认来源和适用范围判断，文件名和修改时间仅供定位。已有结果足够时直接沿用。核对优先只读，需要复跑会覆盖文件的命令时，先在授权范围内用副本验证。

## 命令

Python 3.9+，仅用标准库。Windows 可将 python3 替换为 py -3。路径含空格时保留引号。

    python3 .agent-workshop/workshop.py check --root .
    python3 .agent-workshop/workshop.py find "关键词" --root .
    python3 .agent-workshop/workshop.py resume task-01 --root .
    python3 .agent-workshop/workshop.py digest "相对路径" --root .

find 查订单和工具卡，多个词以空格分隔。check 校验已登记内容，resume 查询单项。返回 0 代表命令完成，1 表示数据或运行错误，2 表示待核对或参数问题。空数组不证明任务通过。目录内脚本可在脱离 Skill 后继续查询，首次安装须使用完整 Skill 包。

## 只在需要时填表

各 JSON 文件均为 UTF-8 对象数组。下列各行是不同文件的单条示例，使用时分别放入对应数组。请按真实任务替换，不录入密码、密钥和未经允许的私密内容。

订单。known 可列别名或当前入口，unknowns 仅列关联问项 ID。status 可用 open、parked、delivering、accepted，最后一种需要 confirmation 记录实际确认依据。

    {"id":"task-01","goal":"整理可读稿","known":["项目别名","docs/current.md"],"acceptance":"章节无缺失","stop":"未经确认不发布","status":"open","unknowns":["q1"],"next":"对照目录核对缺章"}

问项。能独立做的部分先推进。有答复再设 answered 并填 answer。

    {"id":"q1","ask":"哪份稿件作为正式底本？","status":"open"}

工具卡。写清使用条件和无法证明的事。

    {"name":"目录核对","purpose":"定位缺章","usage":"对照目录和章节标题","limits":"不能判断情节是否成立"}

证据。path 使用项目根内普通文件的相对路径，子目录用 / 分隔。可选 sha256 由 digest 生成。没有摘要只核对文件存在。已收单未登记文件或摘要不完整时转为待复核。摘要匹配也不代表结论成立。

    {"order":"task-01","path":"docs/current.md","claim":"本次核对引用的目录"}

当前目标已实现且进一步检查不会改变交付决定时，说明结果与仍有的不确定性，结束工作。真实需求出现后再改架构。
