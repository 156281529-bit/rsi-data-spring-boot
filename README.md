# rsi-data-spring-boot

本项目基于课程后端 `ymxiong/rsi-data-spring-boot` 的 `master` 提交 `58051d9b7e679e9730e0a431fc5229cc01f972dd`。十条案例由原 `AppStarter`、`FlowEngineController` 和 `FlowEngineService` 调度。`FlowCodeRun` 补全了课程生成的 `FLOW_CODE_RUN` 节点，接收 `structure` 中的案例号，依据对应案例定义调用原程序与修订程序。

## 构建与启动

需要 JDK 8、Maven 3.9+、Python 3.10+，以及课程提供的 Maven SDK。可沿用课程原有的 Maven 权限和本机缓存。本次后端使用 Maven 3.9.16 构建。

```sh
mvn -DskipTests install
python start-cases.py
```

`start-cases.py` 解包构建产物以适配旧版引擎的资源扫描，并启动原 `AppStarter` 的 `cases` 配置。案例只涉及本地输入和 Python 程序，因此该配置在回环地址运行，并跳过无关的数据库、Redis 和服务发现。默认端口为 39915，可用 `CASE_BACKEND_PORT` 设置。

## 十条案例

| 材料 | 位置 |
|---|---|
| 后端配置 | `core-flow/src/main/resources/flow/week4-case/case1.json` 至 `case10.json` |
| 引擎加载的同编号流程 | 同目录的 `flow-case1.json` 至 `flow-case10.json` |
| 实际回执 | `case-workbench/results/result1.json` 至 `result10.json` |
| 逐条分析 | `analysis/why1.md` 至 `why10.md` |

前端通过原流程控制器运行每条案例。引擎调用真实注册的 `FLOW_CODE_RUN`，以同样的公开输入运行修订前后的程序，并返回两种输出、期望值、核对结果和独立调用 ID。两个仓库只发布这十条案例所需的公开输入及配套材料。

三轮独立重启后，Edge 的 `/cases` 页面均通过 10/10。三轮的 30 个独立调用号、实际输出与上游提交号见 [复测回执](case-workbench/verification.json)。

## 补充研究

[经验分层选例与数独漏检追查](analysis/transfer-study/README.md)提供实验说明、选例协议、逐种子回执与汇总脚本。该研究目录可独立查阅和复核。

前端项目见 [rsi-data-platform](https://github.com/156281529-bit/rsi-data-platform)。课程源仓库见 [ymxiong/rsi-data-spring-boot](https://github.com/ymxiong/rsi-data-spring-boot/tree/58051d9b7e679e9730e0a431fc5229cc01f972dd)。
