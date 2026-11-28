# rsi-data-spring-boot

第四周任务 4.2 的独立后端项目，提交者 156281529-bit。
本项目包含原 RSI-Flow 0.4.14 引擎、两个原生业务节点、流程定义、Spring HTTP 适配器及公开程序复现执行器。

## 配套项目

- 前端项目 https://github.com/156281529-bit/rsi-data-platform
- 完整实验成果及十四道正式修复证据 https://github.com/156281529-bit/evoagentbench-qwen35plus/tree/main/week4-2
- 前端编排框架沿用原 visual-core 0.3.12，实现未修改。
- 后端编排框架沿用原 RSI-Flow 0.4.14，实现未修改。新增业务节点与适配器位于本项目。

## 环境与启动

需要 JDK 8、Maven 3.8+、Python 3.10+、Git，以及访问 Maven Central 的网络。
Python 执行器只依赖标准库。公开重放和节点调度无需数据库、Docker 或模型密钥。

```sh
git clone https://github.com/156281529-bit/rsi-data-spring-boot.git
cd rsi-data-spring-boot
mvn -s maven-settings.xml -DskipTests package
python start.py
```

start.py 从本项目 target 加载新构建的 JAR，启动 39914 原生服务。
确认节点装配成功后启动 39915 公开重放执行器，Ctrl+C 可关闭两个进程。
端口被占用时先关闭上一次启动的本项目进程，启动异常会在终端显示。
target、运行输出和 Python 缓存均不入库。

然后按前端仓库 README 启动页面，访问 http://127.0.0.1:3000/context-repair/batch?native=1 。

## 调用契约和验收

- GET http://127.0.0.1:39914/week4/registration 返回 assembled=true 和两个节点注册状态。
- POST /api/engine/flow 接收 flowId 与 params。流程标识为 @week4.evoagentbench/FAILURE_DIAGNOSIS。
- WEEK4_DIAGNOSE 读取公开观测并生成诊断，WEEK4_ROUTE 返回 eligible 或 handoff。
- GET http://127.0.0.1:39915/workflow 返回十题画布，POST /run 验证画布后实际执行公开代码并调用原生节点。
- 运行回执默认保存在 runner/reproduction-output/latest.json。每题包含独立 invocation、前后程序输出及历史正式判分的哈希绑定。

在本项目根目录运行以下命令重放公开程序。

```sh
python runner/replay.py --output runner/reproduction-output/public.json
python runner/new-four/audit.py
python runner/new-four/replay.py
```

原十题示范批正式修复 8/10，道数口径与历史冻结批相同。
四道新增修复均有实际新跑 Qwen3.5-Plus 最终错解、修订代码、同一 Linux 测试集的正式回执。
累计十四道还包含此前两道历史中间错解修复，完整材料通过上方成果仓库核对。
本项目公开重放重新执行公开输入，隐藏组判分读取保存的历史正式回执。
重新取得隐藏组 Linux 判分需要原冻结数据及判题镜像，见成果仓库的复现说明。

## 来源与设计

原框架源码 https://github.com/ymxiong/rsi-flow ，提交 93cc223de5bc8f0510801796a46a8ae391725be9。
vendor/maven 收录原工程运行所需且未发布到 Maven Central 的依赖，文件摘要见 vendor/manifest.json。
其余依赖从 HTTPS Maven Central 解析。本项目没有改动框架实现。
本次新增 NativeFlowController 适配器，保留请求和响应契约，并在 finally 中释放引擎。
历史实验使用上游后端 Controller/Service，当前独立启动适配器用于解除完整平台的鉴权与数据库构建依赖。

后端 SDD 的节点职责、入出参名称、类型与流程 JSON 一致性作为参考。
当前验证为本地原生引擎注册与调度，未调用远程低代码平台 API 同步流程 JSON。

