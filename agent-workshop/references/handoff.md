# 接手与复用

## 先定位

以当前项目的现行入口为主。遇到跨目录迁移，核实目标文件确实存在，抽看内容是否对应当前作品。历史会话用来解释旧选择，不能自动取代现行底本。只在用户指定的范围取资料，凭据与私密会话不入包。

## 原生工坊

从项目根检查工具帮助。确认现有命令可信后按需使用。以下为原生实现，便携版不依赖它们。

    node tools/workshop-resume.js --help
    node tools/workshop-resume.js --find "关键词"
    node tools/workshop-resume.js 单号
    node tools/workshop-resume.js --env basic
    node tools/workshop-resume.js --skill 名称
    node tools/workshop-resume.js --compare-skills 原名称 新名称
    node tools/workshop-check.js

订单在 work/orders，环境在 work/envs，试验在 .scratch/playground。查 tools/cards、.agents/skills、notes。宿主原有闸门及账本保持原状。检查 DSH_ORDERS_DIR 是否指向预期目录。综合复核可能执行已登记命令，只在相关且已确认作用时运行。

已登记的使用记录用于判断适用范围。相同输入多次引用不增加样本种类。相同报告内容不单独证明独立复核。files 仅说明文件摘要吻合，linked 还检查所支持的报告关联。替代前另看失败样本、未覆盖用途及恢复路径。没有必要时保留两者。

## 便携工坊

入口和数据结构见 [项目入口模板](../assets/START.md)。部署后脚本在项目中独立运行。它不读取原生订单，不自动安装项目运行时、第三方 Skill 或插件。取用已有项目工具时，优先采用仓库文档、锁文件和项目原来的测试方式。

## 变更与恢复

在新目录中做实验，先确定原版的可用行为。新旧比较以当前任务最重要的结果为准，兼看返工和维护代价。某个工具发现新疑点时，先查它会挤掉的原任务及其价值。证据不足就保留选项，不自动切换。把通用原则留给工坊，把人物、产品和项目特例留在本项目。

便携部署不修改仓库根配置。撤销前核对本次新增文件，备份后续写入的订单、证据及试验成果。只在已获授权时移走本次创建且不再使用的文件。移除 Skill 与移除项目记录分别处理。
