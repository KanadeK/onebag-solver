# OneBag Solver

**输入你真实拥有的衣物，输出可行且最轻的旅行胶囊衣橱。**

[English](README.md)

OneBag Solver 是一个离线精确求解器。你提供衣物的实际重量和体积、每天的
角色/标签需求、洗衣节点、固定行李和背包上限；它返回满足全部天数的最轻
方案，并给出逐日穿着安排作为可行性证明。

它不需要账号、API Key、照片或网络，也不依赖生成式 AI；运行时只有
Python 3.11+。

## 真实示例

仓库里的东京 7 天样例包含 15 件候选衣物、6 件固定物品、26 个每日穿着需求，
并在第 4 天结束后洗衣：

```console
onebag-solver check examples/tokyo-spring-week.json
onebag-solver solve examples/tokyo-spring-week.json --output plan.md
```

精确结果从 15 件候选衣物中选择 6 件，总重量 `5,680 g / 6,000 g`，总体积
`11,950 ml / 12,500 ml`。可以直接查看已提交的
[Markdown 计划](examples/tokyo-spring-week.plan.md)和
[JSON 计划](examples/tokyo-spring-week.plan.json)。

## 安装与运行

从 [GitHub Release](https://github.com/KanadeK/onebag-solver/releases/latest)
下载单文件包：

```console
python onebag-solver-0.1.0.pyz check your-trip.json
python onebag-solver-0.1.0.pyz solve your-trip.json --format json
```

也可以下载 wheel：

```console
python -m pip install onebag_solver-0.1.0-py3-none-any.whl
onebag-solver --version
```

v0.1.0 暂不发布到 PyPI，请使用 GitHub Release 及其中的 `SHA256SUMS`。

| 退出码 | 含义 |
| ---: | --- |
| `0` | 输入有效，或已生成完整方案。 |
| `2` | 命令、文件、JSON、Schema 或输出路径错误。 |
| `3` | 输入有效，但不存在满足全部约束的方案。 |

## 求解规则

- 每个每日需求有一个 `role` 和若干 `requires` 标签。
- 衣物的角色必须相同，且 `provides` 必须包含全部所需标签。
- `wears_per_wash` 表示一次洗衣前可穿次数。
- 在 `laundry_after_days` 指定日期结束后，可洗衣物的次数会在次日重置；
  不可洗衣物不会重置。
- 优化顺序依次为总重量、总体积、衣物件数、物品 ID，因此同一输入输出确定。
- v0.1 每个角色最多 16 件候选衣物、行程最多 31 天；超限会明确报错，不会
  偷偷切换成近似算法。

完整字段见[输入格式](docs/INPUT_FORMAT.md)，算法边界见
[架构文档](docs/ARCHITECTURE.md)。

## 验收

```console
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
onebag-solver check examples/tokyo-spring-week.json
python scripts/build_release.py
python scripts/release_check.py
```

最后应显示 `RELEASE_CHECK_OK`。失败时按[修复流程](docs/REPAIR.md)定位，修复后
从失败的门禁继续运行。产品范围、调研证据和成功标准分别见
[产品规格](docs/PRODUCT_SPEC.md)与[机会调研](docs/RESEARCH.md)。

项目采用 [MIT License](LICENSE)，贡献方式见 [CONTRIBUTING.md](CONTRIBUTING.md)。
