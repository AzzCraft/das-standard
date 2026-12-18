# DAS 采用、合并与资料依据

## 1. 项目采用

本目录已纳入 DAS 1.5.0-beta.4 内容候选，通过项目 Master Doc 明确采用为条件性补充。Beta1 与原补充历史原件保持原身份；文件入包不会自动生成工具可执行规则，也不改变既有核心模块。内容身份和文件效力见 [README](README.md)。

依据 DAS §2.1，项目可以增加更严格的要求，但不得放宽核心 MUST/MUST NOT；主正文优先于附录。有实质冲突时，保留核心要求并修订补充内容。新增文件不能自行改变原标准的优先级。

以下模板填写真实引用并完成项目既有采用流程后生效；已有信息直接引用，不建立重复文档：

~~~text
基础标准：DAS 1.5.0-beta.4；<实际 Standard 内容包来源与快照摘要>
补充文件：supplements/game/README.md；<项目实际镜像位置>
补充身份：Standard 版本 + 包内路径 + release_snapshot_manifest 的四文件摘要
适用对象：<工厂界面、游戏预览、玩家产物等实际对象>
采用范围：GS-01 至 GS-24，逐条按其适用条件判断
适用性记录：<各对象的已支持能力、不适用依据和未决事项位置>
项目参数：<PRD、GameSpec、VIS 中的平台、预算与行为目标位置>
验收依据：<采用副本>/GAME_ACCEPTANCE.md
工具与产品版本：<实际 DASOps、Cadence、产品版本或不可变提交>
执行入口：<已存在的检查入口或明确人工步骤；未实现的标为待实现>
支持边界：<已验证环境、输入路径及未支持范围>
结果引用：<实际检查记录的位置；未执行的标为未执行>
~~~

模板不要求新增 manifest、schema 或配置文件。补充规则正文以 [GAME_REQUIREMENTS.md](GAME_REQUIREMENTS.md) 为唯一来源；[GAME_ACCEPTANCE.md](GAME_ACCEPTANCE.md) 在不改变条款条件和强度的前提下规定验收方法。游戏名称不决定 interaction profile；文字、普通 DOM 与高保真交互按实际表面采用既有规则。

## 2. 固定基线映射

以下路径及章节相对于 Standard 根目录；历史解释与当前正文分别注明。表中引用不复制或改写原条款。

| 主题 | 现有依据 | 补充边界 |
|---|---|---|
| 交互与适用性 | §2.4、§6.8、§13.2、Appendix K | 复用 profile、实际表面、坐标、输入、时间、seed 和回放；细化运行边界 |
| 生命周期与真实状态 | §13.16 | 复用有效操作、对象和代次规则；应用于场景切换及异步任务 |
| 无障碍与证据 | Appendix D/H、§13.16 | 复用适用要求及人工判断；补游戏输入、提示和运动设置实例 |
| 音频与音乐 | §13.16 的真实状态原则 | 音频启用、排程、资源和自适应转换为条件性补充 |
| 输入与交付物 | §13.6、§13.11 | 复用有界输入、隔离和最终字节绑定；细化单文件、离线及优化后验证 |
| 性能和规则 | Appendix K K.3/K.4/K.8、§7.3 | 补测量与证明对象；项目的关键玩法语义 MUST 属额外承诺，不改变 K.8 原 SHOULD |

以下记录区分历史文字和当前版本，不改写冻结历史：

- Beta1 的 Appendix H Accessibility 旧表写 Yes，§13.16 明确 Partial；Beta2 已按 ST02 将当前 Appendix H 对齐为 Partial，冻结 Beta1 保持旧字节。
- §7.3 的 Tier2 描述结果确定性；Appendix J J.4 允许在线调用，不表示可变响应符合逐位确定性。执行通道和确定性分别判断。

项目另作以下细化，不改变冻结正文：

- 采用 K.3 帧预算建议时，在对应 HFVI 场景的 VIS 中记录帧预算及测量方法。其他性能或资源目标按 GS-17、GS-18 记录相应指标；仅有包体、加载或音频等目标不触发 VIS 或帧预算要求。未采纳的 SHOULD 依基线和本包规则说明理由。
- Canvas 实体可由 Scene/VC ID、输入轨迹和状态不变量定位；DOM 界面沿用稳定选择器。调试能力不要求在普通玩家界面展示。

## 3. 检查接入

优先复用项目已有检查和报告。同一场景可以同时提供功能、输入、音频和资源证据，不按条款数量拆分命令或服务。

需要登记项目检查时，沿用 verify_registry 的既有 kind，如 integration、ui_e2e、replay 或 other，指向真实存在的命令。详细结果通过 verify_report.gates[].artifactRefs 引用。执行参数和补充结果保留在项目文件中，不向固定 schema 添加字段。

普通项目 gate 使用已有 kind 登记，不因此要求 local extension manifest。只有确实定义命名空间化的 gate pack 或扩展受治理条目时，才按 §2.5 登记本地扩展。当前可用 gate_pack / gatePacks；登记不负责执行。values 中的自定义内容由项目工具消费，不能当作 DAS 已支持的规则语言。

不添加新的核心 profile、模块或 Addendum kind: game；不在本地扩展顶层加入当前不支持的 activation、requirements、schemaRef 或 gateRefs。原标准的自检命令不自动验收外置游戏补充。

适用性与执行结果分别记录：

| 情形 | 记录方式 |
|---|---|
| 某条要求有依据确认不适用 | 在条款适用性记录中说明原因；不据此直接修改其所在 gate 的执行状态 |
| 适用条件未知 | 保留未决事实；不得按不适用跳过或据此签发完整通过 |
| 本次报告预期执行但未执行 | expected=true、executed=false；outcome 使用 not_run，执行错误时使用 error |
| 检查已执行 | 按实际结果使用 pass、fail 或 error，并保留证据引用 |

gate 的 expected 依据本次模式、cadence 和批准执行安排确定；同一 gate 内其他仍适用且本轮应执行的检查不得因某条要求不适用而跳过。只有整个 gate 本轮不预期执行、实际未执行且既有规则允许跳过时，才记录 expected=false、executed=false、outcome=skipped；已执行的保留真实结果。动作资格仍按 DAS §13.12 已批准的 required-for-action 判断，不得用 expected=false 缩减必验范围。

N/A、unknown 是适用性或准备状态，不写入 DAS 核心 outcome 枚举。整组验收按本包验收文件判断，不能用未执行、跳过或登记成功代替行为通过。

## 4. 正式纳入 DAS

本次四文件已随 Standard beta2 内容候选入包；GS/GA 保留为本补充局部标识，不冒称新增核心 clause ID、核心叶目录或已实现的检查器。核心已有义务按原核心编号计数，以下映射只列本补充的场景细化与新增范围；同一证据可以多处引用，不重复计算同一义务。

| 原编号 | 核心归属或引用 | 关系与实际补充 | 验收 |
|---|---|---|---|
| GS-01 | §13.16；Appendix K | 核心状态原则的游戏细化：实际时间源、场景与资源归属 | GA-03 |
| GS-02 | Appendix K K.3/K.4 | 条件补充：长帧与积压策略及有界追赶；参数由项目定 | GA-03 |
| GS-03 | §13.16 | 复用失效操作隔离；细化场景代次和资源转移，不重复计核心义务 | GA-03 |
| GS-04 | §13.11、Appendix K | SHOULD 验证；项目承诺或上下文丢失条件成立时的 MUST 保持原条件 | GA-03 |
| GS-05 | §2.4、§6.8、Appendix K | 复用实际表面；细化设备动作与存在的坐标变换 | GA-02 |
| GS-06 | §13.16 | 条件补充：持续输入的取消、捕获及失焦行为 | GA-02 |
| GS-07 | Appendix D/H、§13.16 | 引用既有无障碍义务；补范围、证据与游戏提示记录，不重复计数 | GA-10 |
| GS-08 | Appendix D/H | SHOULD 替代操作；已有强制准则或批准目标优先 | GA-10 |
| GS-09 | §13.16 | 真实状态原则的音频细化；平台状态不等同物理可闻 | GA-04 |
| GS-10 | Appendix K K.3/K.4 | 条件补充：定时音频的时钟、过期与恢复策略 | GA-05 |
| GS-11 | §7.3、§13.16 | 条件补充：实际自适应或生成能力的映射与身份 | GA-05 |
| GS-12 | §13.11、§13.16 | 条件补充：受控音频输出、有界应用资源和证据范围 | GA-04、GA-05 |
| GS-13 | §13.6、§13.11 | 交付合同细化：单文件、离线、独立、零外联分别声明 | GA-06 |
| GS-14 | §13.11 | 引用最终字节绑定；补承诺成立时的真实首次离线 file:// 验证 | GA-06 |
| GS-15 | §13.6、§13.11 | 条件补充：依赖闭包与实际联网分支，结论不超出范围 | GA-06 |
| GS-16 | §13.6、§13.16 | 引用输入、保存、兼容与真实状态义务；补 file:// 目标环境 | GA-07 |
| GS-17 | Appendix K K.3/K.4 | 条件补充：实际性能目标的方法与环境；无统一数值 | GA-08 |
| GS-18 | Appendix K K.3/K.4 | 证据细化：包体、内存、帧间隔与延迟不互相替代 | GA-08 |
| GS-19 | §13.11 | 条件补充：声称优化效果才做同口径前后比较 | GA-09 |
| GS-20 | §13.11 | 引用候选与最终产物原则；补变换允许差异和恢复边界 | GA-09 |
| GS-21 | Appendix K K.8、§13.16 | 游戏验收合同细化；只定义实际存在的玩法与终止方式 | GA-01 |
| GS-22 | Appendix K K.8 | **新增条件性增强**：明确采用后语义断言/独立判定为 MUST；核心 K.8 仍为 SHOULD | GA-01 |
| GS-23 | §7.3、Appendix K K.8、§13.11 | 复用确定性及真实证据原则；明确回放证明对象，不以 setter 替代输入 | GA-11 |
| GS-24 | Appendix D/H；项目批准品质目标 | **条件补充**：仅采用依赖人工判断的品质目标才触发对应试玩/试听；既有人工义务仍有效 | GA-12 |

每条的完整条件和强度仍以 GAME_REQUIREMENTS 为准；GA 不提升 SHOULD，不把同组中的不适用扩展到其他条款。项目的数值、引擎、经济规则、具体品质门槛留在产品合同。后续修订先审查实际语义及消费者影响，再形成新的内容身份；历史副本和结果不随当前生成器重写。

### 接入例子与证据边界

示例合同：批准规则为“玩家按一次计分键后，分数增加 1，画面显示同一分数；松开前的重复 keydown 不重复计分”。从真实键盘事件入口触发，独立预期根据批准规则计算，再分别读取玩法状态和界面分数；出现状态 +2 而页面显示成功时 GA-01 仍失败。直接设置 score=1 只能构造初态，不能替代该输入路径。此例用于说明接线，未附产品执行记录，**不是已验收游戏**。

产品接入时把真实存在的检查命令登记到现有 verify_registry（integration 或 ui_e2e 等已有 kind），通过 verify_report 的 artifactRefs 引用原始结果，记录上文实际 Standard/工具/产品版本和环境。命令不存在、尚未执行或必要人工结论缺失时，保留 not_run/error 或未确认，不写 pass。受影响 checks 的真实执行支持由 EF02/EF03/EF08 的相应实现单独验收；本次文件入包不代替这些实现。

Suite 仍锁定 Standard、DASOps、Cadence 三组件；Game 随被锁定的 Standard 内容包取得。取得文件、项目采用和产品行为验收分别记录。

## 5. 资料依据

规范用于约束相应平台语义；官方指南、仓库和文章用于选择实现与验收方法。它们不会因被引用而整套升级为本包的强制要求。实际引用的版次和范围进入项目验收记录；引用可变仓库代码时固定实际使用的提交或发布版本。

| 资料 | 类别 | 借鉴范围 |
|---|---|---|
| [Pointer Events 3][R1] | W3C Recommendation | 指针取消与捕获生命周期；不要求全部输入设备 |
| [WCAG 2.2][R2] | W3C Recommendation | 按适用准则判断键盘、焦点和信息可感知性；局部样本不证明完整符合 |
| [XAG 103][R3] | 微软游戏无障碍指南 | 关键提示的多种感知渠道 |
| [XAG 107][R4] | 微软游戏无障碍指南 | 重映射、输入速度、长按和连按障碍 |
| [XAG 117][R5] | 微软游戏无障碍指南 | 非必要镜头与自动运动控制 |
| [Web Audio API][R6] | W3C Recommendation | 上下文状态、启动许可和播放时钟；running 不证明扬声器实际可闻 |
| [Page Visibility API][R7] | Mozilla Web API 文档 | 隐藏页面与计时器策略；不保证所有子系统自动暂停 |
| [A tale of two clocks][R8] | 原作者工程文章 | 控制定时器和音频时钟分工；示例间隔不是标准值 |
| [ZzFXM][R9] | 作者仓库 | 乐器与乐句复用；小源码不保证低运行内存或剧情创作 |
| [cwilso/metronome][R10] | 作者演示仓库 | 提前排程示例；后台行为和积压处理仍须验证 |
| [localStorage][R11] | Mozilla Web API 文档 | file: 存储的可移植性边界 |
| [esbuild minify][R12] | 工具官方文档 | 压缩的动态语义与兼容目标边界 |
| [HTML 浏览器状态][R13] | WHATWG HTML 标准 | 在线状态和状态变化可触发不同分支；断网路径不能单独证明零外联 |
| [Playwright 网络观察][R14]、[离线模拟][R15] | 工具官方文档 | 观察通信尝试、发送前拦截及实际通道覆盖边界；不要求采用该工具 |

单 HTML 的空目录、干净浏览器配置、断网及真实 file:// 验收，以及零外联的联网分支检查，是本包针对交付承诺制定的方法，不冒称平台规范直接规定了这套测试。采用 Playwright 等工具时，按实际使用的通信通道核对覆盖：普通 HTTP 路由有 Service Worker 覆盖边界，离线模拟不阻断已建立的 WebRTC 媒体通信。

[R1]: https://www.w3.org/TR/2026/REC-pointerevents3-20260630/
[R2]: https://www.w3.org/TR/2024/REC-WCAG22-20241212/
[R3]: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/103
[R4]: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/107
[R5]: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/117
[R6]: https://www.w3.org/TR/2021/REC-webaudio-20210617/
[R7]: https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API
[R8]: https://web.dev/articles/audio-scheduling
[R9]: https://github.com/keithclark/ZzFXM
[R10]: https://github.com/cwilso/metronome
[R11]: https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage
[R12]: https://esbuild.github.io/api/#minify
[R13]: https://html.spec.whatwg.org/dev/system-state.html#browser-state
[R14]: https://playwright.dev/docs/network
[R15]: https://playwright.dev/docs/api/class-browsercontext#browser-context-set-offline


### 可执行的有限采用例

在同批 DASOps 源码根目录安装其测试依赖后运行
`python -m pytest -q tests/test_product_check_reports.py::test_finite_game_rule_through_real_product_command`。
该例选择本版 GS-21、GS-22 和 GA-01 的终端玩法范围。两人每次取一枚或两枚，取完最后一枚者获胜。四枚开局，依次输入 0、2、1、2、1、1。独立预期是两次非法输入都不换手，第一人仅获胜一次，终局后的输入不能再次结算。

检查通过现有产品计划调用 `scripts/verify-game`，向独立进程的标准输入发送动作并观察终端逐行输出。错误赢家、缺命令和缺少计划中的额外评审记录分别验证拒绝路径。产品临时工作区的 `.cadence/out/product-checks` 保存每次命令日志、原始 JUnit 和结果。功能结果没有签发资格，不能代替 GS-24 的实际人工判断，亦未覆盖图形、声音或其他游戏。
