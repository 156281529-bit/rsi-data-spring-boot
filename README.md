# 我的后端项目 · rsi-data-spring-boot

在提供的 ymxiong/rsi-flow-spring-boot 原模块结构中接入十条典型案例。
保留 core-flow、core-web、core-starter 等原工程模块，案例通过原 FlowEngineController 和 FlowEngineService 执行。
前端项目 https://github.com/156281529-bit/rsi-data-platform 。

## 十条验收材料

| 材料 | 位置 |
|---|---|
| 调整后的后端 case1.json—case10.json | core-flow/src/main/resources/flow/week4-case/ |
| 调整后的前端 case1.json—case10.json | 前端仓库 public/cases/ |
| 实际原前后端运行结果 result1.json—result10.json | case-workbench/results/ |
| 为什么会这样，逐条说明 | analysis/why1.md—why10.md |
| 前后程序源码 | case-workbench/solutions/before 与 after |

只收录这十条的公开样例或独立手算反例，历史隐藏测试仅保留通过数量及代码摘要。

## 构建和启动

需要 JDK 8、Maven 3.8+、Python 3.10+，以及提供项目原有的 SDK Maven 依赖。

```sh
git clone https://github.com/156281529-bit/rsi-data-spring-boot.git
cd rsi-data-spring-boot
mvn -s maven-settings.xml -DskipTests install
python start-cases.py
```

公开 Spring 等依赖从 HTTPS Maven Central 下载。
原项目依赖 com.horsecoder:auth/common:0.1.15、cc.eamon.open:flow-*:0.4.14 等提供方 SDK。
这些依赖需要已安装在本机 Maven 仓库或使用提供方授权的 Maven 仓库。
本仓库不公开上传内部 JAR。未具备原项目 SDK 的机器会在 Maven 依赖解析时报错。

默认监听 39915。case 模式入口 Week4CasesStarter 位于原 core-starter 模块，
加载原 core-web Controller、原 core-flow Service 和新增 FlowCodeCases，避免访问本次案例无关的数据库及服务发现配置。
原 AppStarter 和完整项目源码保留，环境配置中的凭据改为环境变量占位。

## 实际执行契约

POST /api/engine/flow 接收 {"flowId":"@week4.cases/CASE_1","params":{}}，
原引擎按 case1.json 执行 WEEK4_RUN_CASE_1，调用同输入的原程序与修订程序，校验代码哈希并返回结果。
其余九条依次为 CASE_2—CASE_10。
GET /api/cases/1 返回后端 case1.json 完整配置，编号只允许 1—10。
前端先通过提供的 @horsecoder/flow 加载前端 case JSON，再调用原后端流程入口。

算法实现由 AI 辅助准备，负责人确认编排结构。每个案例明确记录调整动作、原因及限制。
案例 1、2 包含固定判题精确比较下的精度差异，不能将其全部描述为违反题面容差。
框架实现未修改，因此不额外申报 rsi-flow 框架改动仓库。

## 启动兼容与验收

旧版引擎的资源扫描不兼容 Spring Boot 嵌套 JAR。start-cases.py 将本次构建 JAR 解包到忽略目录 .runtime，再启动原 core-starter 的 Week4CasesStarter。原 Controller、Service、FlowCode 和引擎均来自本项目，直接 java -jar 会出现流程未找到。

2026 年 11 月 28 日，原多模块 Maven install 和原前端生产构建均通过。页面实际点击“运行全部 10 条”显示 10/10，前端 @horsecoder/flow 与原后端原生流程均已执行。十份 result 文件来自本轮后端真实返回。使用了已获提供的本机 SDK 依赖缓存，未验证完全空白 SDK 环境的 Maven 构建。

case1.json—case10.json 含完整案例定义。flow-case1.json—flow-case10.json 是原引擎要求 flow- 前缀的可加载流程文件，必须一起保留。当前流程在本地引擎注册运行，尚未同步远程低代码平台 JSON。
