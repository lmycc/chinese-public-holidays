# chinese-public-holidays (cn_calendar)

判断某天在中国是不是法定节假日 / 法定工作日，支持调休。**兼容 Python 2.7 与全部 Python 3 版本**，零第三方依赖。

- PyPI 包名：`chinese-public-holidays`
- 导入名：`import cn_calendar`（与参考包的 `chinese_calendar` 区分，便于共存与迁移）

仿照 [chinesecalendar](https://pypi.org/project/chinesecalendar/)（`chinese_calendar` 包）实现，对外 API 与之保持一致，可直接替换。数据覆盖 **2004–2027 年**（含 2020 年春节延长）。

## 为什么需要它

`chinesecalendar` 1.12.x 起声明 `Requires-Python: >=3.10`，并且 `chinese_calendar.constants` / `solar_terms` 都 `from enum import Enum`。这带来两道坎：

| | chinesecalendar 1.12.1 | cn_calendar |
| --- | --- | --- |
| Python 版本下限 | 3.10 | 2.7 / 3.3 |
| 依赖 `enum`（3.4+ 才有） | 是 | 否 |
| 第三方依赖 | 无 | 无 |
| 节假日数据 | 2004–2027 | 2004–2027（逐日比对一致） |
| 数据体积 | 74.6 KB | 19.8 KB（按年区间压缩） |

存量项目里 Python 2.7、3.4/3.5/3.6 仍大量在跑，`pip install chinesecalendar` 在这些解释器上会直接被版本约束拒掉；即便绕过去，`import enum` 也会失败（需要额外装 `enum34`）。本包把这两处去掉，其余行为对齐参考实现。

## 安装

```bash
pip install chinese-public-holidays
```

或本地安装：

```bash
python setup.py install
```

## 快速上手

```python
import datetime
from cn_calendar import is_holiday, is_workday, get_holiday_detail

# 判断某天是否节假日 / 工作日
april_last = datetime.date(2018, 4, 30)
assert is_workday(april_last) is False
assert is_holiday(april_last) is True

# 判断的同时拿到节日名
on_holiday, holiday_name = get_holiday_detail(april_last)
assert on_holiday is True
assert holiday_name == Holiday.labour_day.value

# 法定节假日调休（周末被调成休息日）
from cn_calendar import is_in_lieu
assert is_in_lieu(datetime.date(2006, 2, 1)) is False
assert is_in_lieu(datetime.date(2006, 2, 2)) is True
```

所有日期参数除 `datetime.date` / `datetime.datetime` 外，**还接受字符串**：

```python
from cn_calendar import is_holiday, get_holidays

is_holiday("2024-10-01")            # True
is_holiday("2024/10/01")            # True
is_holiday("20241001")              # True
get_holidays("2024-10-01", "2024-10-08")
```

## API

与参考包同名同签名，可无缝替换：

| 函数 | 说明 |
| --- | --- |
| `is_holiday(date)` | 是否休息（含周末、法定假、调休） |
| `is_workday(date)` | 是否上班（含调休补班的周末） |
| `is_in_lieu(date)` | 周末休息是否由法定假调休造成 |
| `get_holiday_detail(date, in_english=True)` | 返回 `(是否节假日, 节日名)`；补班日返回 `(False, 节日名)` |
| `get_dates(start, end)` | 区间内全部日期（含首尾） |
| `get_holidays(start, end, include_weekends=True)` | 区间内休息日 |
| `get_workdays(start, end, include_weekends=True)` | 区间内工作日 |
| `find_workday(delta_days=0, date=None)` | 顺延 / 回溯若干个工作日 |
| `get_solar_terms(start, end)` | 区间内 24 节气，返回 `[(date, 中文名)]` |
| `Holiday` | 节日枚举，`.value` 英文名、`.chinese` 中文名、`.days` 法定天数 |
| `holidays` / `workdays` / `in_lieu_days` | 日期到节日的只读映射 |

本包额外提供：

| 新增 | 说明 |
| --- | --- |
| `get_holiday_name(date)` | 直接拿中文节日名，非节日返回 `None` |
| `parse_date(value)` | 把 `date` / `datetime` / 字符串统一转成 `datetime.date` |
| `supported_years` / `min_date` / `max_date` | 数据可用范围，便于调用方提前拦截 |
| `SolarTerm` / `SolarTerms` | 节气对象与命名空间 |

### 异常行为

与参考包一致：类型不支持或年份越界时抛 **`NotImplementedError`**（而不是 `ValueError`），这样替换参考包时上层 `except` 不用改：

```python
from cn_calendar import is_workday
is_workday(20241001)                 # NotImplementedError: unsupported type <type 'int'>
is_workday("2003-01-01")             # NotImplementedError: no available data for year 2003, ...
```

## 命令行

```bash
python -m cn_calendar                 # 今天
python -m cn_calendar 2024-10-01      # 指定日期，可多个
python -m cn_calendar 2025-01-28 2025-01-29 2025-01-30
```

输出：

```
2024-10-01	周四	节假日（国庆节）	workday=False
2025-01-26	周日	工作日（春节）	workday=True
```

## 与参考实现的两处改写

### 1. 不用 `enum`

`constants.py` 里的 `Holiday` 原本是 `Enum` 子类。本包用 `cn_calendar/_named.py` 的 `NamedValue` / `NamedValues` 替代：

```python
class Holiday(Enum):                      # 参考实现（需要 Python 3.4+）
    national_day = "National Day", "国庆节", 3

Holiday = NamedValues("Holiday", HolidayValue, _HOLIDAY_DEFS)   # 本包
```

调用侧写法完全不变，`Holiday.national_day.value`、`Holiday("National Day")`、`for h in Holiday` 都照旧可用。差异只在底层类型不是 Enum 实例，若你的代码里写了 `isinstance(x, Holiday)` 这类判断需要改成比较 `.value`。

### 2. 数据按年区间压缩

参考包把 650 个节假日逐行写成 `datetime.date(...)` 字面量。本包把连续同假期的日期压成一行区间：

```python
# 参考实现：7 行
datetime.date(year=2020, month=1, day=24): Holiday.spring_festival.value,
... 共 7 行

# 本包：2 行
(2020, 1, 24, 31, 'spring_festival'),
```

首次访问时由 `_LazyDateMap` 展开成普通 dict 并缓存，`date in holidays`、`holidays[date]` 行为与原来一致，体积从 74.6 KB 降到 19.8 KB。

数据由 `_tools/gen_constants.py` 从参考包源码 AST 解析生成，并在生成时逐日回expand比对，保证与上游完全一致；`tests/test_parity.py` 再拿真实安装的 `chinesecalendar` 跑一遍 2004–2027 共 8766 天的全量校验。

## 测试

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

- `tests/test_api.py` — 行为用例
- `tests/test_compat.py` — 用 AST 扫描包内是否混入 Python 3 独有语法（f-string、变量注解、`:=`、`nonlocal`、`yield from`、无参 `super()` 等）与 `enum`/`typing`/`fromisoformat` 等新 stdlib 用法，从机制上防止"兼容"被后续改动悄悄破坏
- `tests/test_parity.py` — 与真实 `chinesecalendar` 逐日比对（含 1901–2099 年节气）；参考包不可导入时自动跳过

比对测试的运行方式：

```bash
python _tools/fetch_vendor.py          # 把参考包装进 _tools/vendor
py -3.12 -m unittest tests.test_parity -v
```

## 数据维护

国务院一般在每年 11 月前后发布次年放假安排，届时需要更新数据。两种做法：

1. 等 `chinesecalendar` 发新版，然后重跑 `python _tools/fetch_ref.py; python _tools/gen_constants.py` 重新生成 `constants.py`；
2. 直接编辑 `cn_calendar/constants.py` 里对应年度的区间行（`(年, 月, 起, 止, 节日key)`），补班日改 `_WORKDAYS`，调休休息日改 `_IN_LIEU_DAYS`，然后跑测试。

## 已知限制

- 数据为静态快照，2027 年以后需要人工或脚本更新；越界年份抛 `NotImplementedError`。
- 只覆盖中国大陆法定节假日安排，不含地方性假期与少数民族节日。
- 节气按通式寿星公式推算并附经验偏移表，覆盖 1900–2100 年；个别年份可能与天文台发布的精确时刻存在跨日差异（公式固有精度，与参考包一致）。
- 若代码依赖 `isinstance(x, Holiday)` 这类 Enum 专属判断，需要按上文说明调整。

## 验证情况

如实区分"实测通过"与"按语法约束保证"：

| 项目 | 状态 |
| --- | --- |
| Python 3.6.8 跑通 61 项测试 | 已实测通过 |
| Python 3.12.10 跑通同一批测试 | 已实测通过 |
| 与 `chinesecalendar` 1.12.1 逐日比对（2004-01-01~2027-12-31 共 8766 天，四类判断 + 中英文名） | 已实测一致 |
| 1901–2099 年 24 节气与参考包比对 | 已实测一致 |
| `sdist` 在 Python 3.6 的 setuptools 上构建 | 已实测通过 |
| Python 2.7 / 3.3 / 3.4 / 3.5 实际运行 | **本机无对应解释器，未实机运行** |

针对未实机运行的旧版本，靠两道机制兜底而不是靠声明：

1. `tests/test_compat.py` 用 AST 扫描包内全部源码，出现 f-string、变量注解、`:=`、
   `nonlocal`、`yield from`、无参 `super()`、`enum`/`typing`/`fromisoformat` 等即测试失败；
   该扫描器已反向验证——指向参考包 `chinese_calendar` 运行时，它准确报出
   `constants.py:6` 与 `solar_terms.py:2` 的 `from enum import ...`。
2. 数据由 `_tools/gen_constants.py` 从参考包源码解析生成，生成时即逐日回expand比对。

如需自行确认 2.7，可在装有 Python 2.7 的机器上执行：

```bash
python2.7 -m unittest discover -s tests -p "test_*.py"
```

`tests/` 下三个文件同样只使用 2.7 可用语法。

## 上游致谢

本包的节假日判断逻辑与 2004–2027 年数据表，仿照并派生自开源项目
[chinesecalendar](https://github.com/LKI/chinese-calendar)（`pypi.org/project/chinesecalendar/`，MIT 许可）。
数据即由其常量表转换而来，故在此致谢；上游许可条款一并保留，详见下方 License 说明。

## License

MIT

本包代码以 MIT 许可发布（见 `LICENSE`）。节假日数据表派生自上游 chinesecalendar，
同样以 MIT 许可提供，使用本包即同时接受上游 MIT 条款。
