# Changelog

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## 2026.12.24

首个发布版本，仿照 `chinesecalendar` 1.12.1 实现，API 与其保持一致。

版本号采用日历化格式 `YYYY.M.D`，与节假日数据快照对应的更新日期一致。

### 兼容

- 支持 Python 2.7 与 Python 3.3+（含 3.3 / 3.4 / 3.5 / 3.6 等已停止维护的版本）。
- 不导入 `enum`：`Holiday`、`SolarTerms` 由内置 `NamedValue` / `NamedValues` 实现，
  因此在没有 `enum` 模块的解释器上也能导入使用。
- 零第三方依赖；不使用 f-string、变量注解、`:=`、`nonlocal`、`yield from`、
  无参 `super()`、`date.fromisoformat` 等较新语法与 API。
- 数据表在首次访问时惰性展开，旧解释器上无需 `enum` 的元类机制。

### 数据

- 覆盖 2004–2027 年中国大陆法定节假日、调休补班日与调休休息日，含 2020 年春节延长。
- 节假日 650 天、补班日 155 天、调休休息日 156 天，按 `(年, 月, 起, 止, 节日)` 区间压缩存储。
- 与 `chinesecalendar` 1.12.1 逐日比对：2004-01-01 至 2027-12-31 共 8766 天，
  `is_holiday` / `is_workday` / `is_in_lieu` / `get_holiday_detail` 结果完全一致；
  1901–2099 年 24 节气日期完全一致。
- 实机验证：Python 3.6.8、3.12.10 全部 61 项测试通过（含与真实参考包的逐日比对）；
  Python 2.7 / 3.3 / 3.4 / 3.5 未实机运行，由 `tests/test_compat.py` 的 AST 扫描
  在机制上保证不出现较新语法与 stdlib 用法。

### 新增

- `get_holiday_name(date)` 直接返回中文节日名。
- `parse_date(value)` 及所有日期参数支持 `"2024-10-01"`、`"2024/10/01"`、`"20241001"` 字符串。
- `supported_years`、`min_date`、`max_date` 暴露数据可用范围。
- 命令行入口 `python -m cn_calendar [日期...]`。

### 与参考实现的差异

- `Holiday` 成员不是 `Enum` 实例，`isinstance(x, Holiday)` 不再成立；请改用 `.value` 比较。
- `holidays` / `workdays` / `in_lieu_days` 是只读的惰性映射对象，支持 `in`、`[]`、
  `get`、`keys`、`values`、`items`、`len`、迭代，但不支持写入与 `dict` 专有的其它方法
  （如 `update`、`pop`）。
