# 城市数据编织演示 · 六源接入说明

本仓库的地理位置、机构、居民、医学事件与传感器数据全部虚构。用于数据治理、模型训练管线和可视化演示，不用于现实决策。

## 接入

管理员登录 → 数据源管理 → 添加数据源 → GitHub 文件。每次只粘贴一条 Raw 地址，测试连接后勾选全部表，分别填写下表的来源名称和编号，确认发布。共执行六次。不要粘贴仓库首页或把六个文件合成一个来源。

|名称|建议来源编号|表数|公开文件地址|
|---|---|---:|---|
|区域公共卫生|sim-public-health|9|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/public_health.json|
|生态环境监测|sim-environment|8|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/environment.json|
|城市交通运行|sim-transportation|8|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/transportation.json|
|工业设备运维|sim-industry|9|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/industry.json|
|能源与电力|sim-energy|7|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/energy.json|
|城市社会经济|sim-economy|7|https://raw.githubusercontent.com/chenjiale0171/data-fabric-synthetic-sources/main/sources/economy.json|

在数据世界刷新星图。拥有全部目录可见权限的账号应新增 6 个来源、48 张表。若预览和发布间文件更新，请重新测试连接。平台按扫描及读取策略获取公开版本，网络缓存可能有延迟，不是秒级推送。

## 更新与核对

GitHub Actions 每天北京时间 01:17 计划执行，实际时间可能延后。需要立即更新时，在 Actions 里选 Refresh synthetic data → Run workflow。也可运行 Python 3.12 的 `python generator/generate.py`。相同日期重复运行结果一致。每日保留含当天在内的 180 天，月度表仅在每月 1 日产生记录。固定维表保持不变。JSON 顶层 as_of 为版本日期。

每周更新部分字段的字典复核周。偶数月在九张事实表附加 batch_month，奇数月移除该演示列，长期查询请使用 stat_date。每次更新前校验主键、外键、列与文件大小。旧快照可在 Git 提交记录中找回。仓库需允许 Actions 写入默认分支。

## 关联与清洗

参阅 [数据字典](docs/数据字典.md) 和 [源内表关联](docs/表关联说明.md)。跨源关系使用以下口径，需在查询中选择关联键，文件不自动创建跨源外键。

- 区域日分析以 economy.districts 的 district_id 为区域主键。按 district_id + stat_date 汇总再关联 health_daily、weather、air、flows、load_daily、spending。人口等月表取当日之前最近生效快照，无前值则留空。city_id 用于城市聚合，可从行政区域表补齐。
- 企业日分析通过 enterprise_id 关联 enterprises、factories、emissions、consumption、telemetry。分时用电先求日合计。设备产量同设备同日两个传感器共用一份，仅计一次。模拟数据中的经纬度为区域参考点。
- 设备预测用 device_id + 观测日期，标签取未来 1 至 7 天是否故障，排除末尾标签窗口不全的日期。按时间切分并留出预测窗口。不得将未来故障或维修记录作为特征。
- 质量演练仅污染部分观测列。按业务键去重，主键末尾 -DUP 表示模拟重复，清洗时勿作为训练特征。-999 为异常哨兵，空值表示缺失。统一斜杠时间，合并科室后缀“门诊”，隔离缺失关联键。血糖 mg/dL 除以 18，PM2.5 mg/m³ 乘 1000，电量 MWh 乘 1000，温度 ℉ 减 32 再除 1.8，振动 cm/s 乘 10。覆盖率和去重数需基于实际记录复核。

## 示例需求

1. 将区域健康统计、气象观测与空气质量监测按区和日期关联，统一颗粒物单位，去重后返回呼吸科就诊量、气温、湿度和 PM2.5，并报告各字段缺失率。
2. 采用设备运行监测、报警与故障记录，按设备构建未来七日故障预测样本，按时间划分训练、验证、测试集，报告各集阳性率和缺失率。
3. 计算各区日均负荷与气温、企业分时用电量之间的关系，输出区日明细及异常值清单。

