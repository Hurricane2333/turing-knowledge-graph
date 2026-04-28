# 图灵知识图谱

本项目构建了关于 **艾伦·图灵 (Alan Turing)** 的知识图谱，包含其生平、学术成就、机构关联、战争贡献、荣誉等。数据来源于权威资料：普林斯顿大学档案、剑桥大学记录、英国皇家学会论文、GCHQ 官方记录、英国议会文件等。

## 图谱规模

| 指标 | 数量 |
|------|------|
| 实体总数 | 49 |
| 实体类型 | 8 |
| 关系类型 | 28 |
| 三元组总数 | 53 |

## 本地运行
1. 克隆仓库
2. 直接打开 `visualization/index.html` 即可查看图谱
3. （可选）安装 Python 依赖后运行 `python src/validate_kg.py` 验证数据

## 项目结构

```
turing-knowledge-graph/
├── data/                 # 知识图谱数据
│   ├── entities.json     # 49 个实体定义
│   ├── relationships.json # 53 条关系三元组
│   ├── triplets.json     # 简化的三元组列表
│   └── kg.ttl           # RDF/Turtle 格式
├── visualization/        # D3.js 交互式可视化
├── src/                 # 辅助脚本
│   ├── validate_kg.py    # 数据验证
│   ├── build_graph.py   # 图结构构建
│   └── export_neo4j.py  # Neo4j 导出
└── docs/                # 详细文档
```

## 数据模式定义

### 实体类型（8 类）

| 类型 | 必填字段 | 可选字段示例 |
|------|----------|--------------|
| Person | id, name, type | fullName, birth_date, death_date, nationality, field |
| Concept | id, name, type | definition, year_proposed, field |
| Institution | id, name, type | location, role |
| Publication | id, name, type | year, journal |
| Award | id, name, type | year_awarded, awarding_body |
| Event | id, name, type | year, description |
| Location | id, name, type | country, significance |
| Technology | id, name, type | type, year, purpose |

### 关系谓词（28 种）

| 谓词 | 定义域 | 值域 |
|------|--------|------|
| authored | Person | Publication |
| studied_at | Person | Institution |
| worked_at | Person | Institution |
| designed | Person | Concept/Technology |
| proposed | Person | Concept |
| collaborated_with | Person | Person |
| awarded | Person | Award |
| elected | Person | Award |
| pardoned | Person | Award/Event |
| born_at | Person | Location |
| died_at | Person | Location |
| solved | Person | Concept |
| studied_under | Person | Person |
| influenced | Person/Concept | Person/Concept |
| cracked | Technology | Technology |
| featured_on | Person | Award |
| issued_for | Event | Person |
| named_after | Award | Person |
| used_at | Technology | Institution |
| implemented_as | Technology | Technology |
| posed | Person | Concept |
| influenced_by | Person | Person |
| developed_at | Technology | Institution |
| designed_by | Technology | Person |
| located_in | Institution | Location |
| contains | Location | Institution |
| commemorates | Award | Person |
| corresponded_with | Person | Person |

## 知识图谱构建方法

### 一、构建流程

1. **数据收集**：仅采用大学档案、学术期刊、政府官方记录等一手来源。
2. **实体与关系抽取**：人工整理并结构化。
3. **本体设计**：定义 8 类实体及 28 种关系谓词。
4. **数据编码与验证**：提供 JSON、RDF/Turtle 格式，并使用验证脚本确保一致性。

### 二、本体定义

| 类 | 数据属性示例 |
|----|--------------|
| Person | fullName, birthDate, deathDate, nationality, field |
| Concept | definition, yearProposed, field |
| Institution | location, role |
| Publication | year, journal |
| Award | yearAwarded, awardingBody |
| Event | year, description |
| Location | country |
| Technology | type, year, purpose |

**关系谓词**（28 种）：authored, studied_at, worked_at, designed, proposed, collaborated_with, awarded, elected, pardoned, born_at, died_at, solved, studied_under, influenced, cracked, featured_on, issued_for, named_after, used_at, implemented_as, posed, influenced_by, developed_at, designed_by, located_in, contains, commemorates, corresponded_with.

## 可视化说明

采用 **D3.js v7** 力导向图实现交互式知识图谱。

### 功能

| 操作 | 效果 |
|------|------|
| 鼠标拖拽节点 | 重新布局 |
| 鼠标滚轮 | 缩放视图 |
| 悬停节点 | 显示详情 |
| 点击"导出为 PNG" | 保存截图 |

### 视觉编码

- **颜色**：按实体类型区分（见侧边栏图例）
- **大小**：人物 > 机构 > 概念 > 奖项 > 技术 > 出版物 > 地点

## 参考文献

### 一、原始资料

| 来源 | 链接 |
|------|------|
| 普林斯顿大学研究生院 | [gradschool.princeton.edu](https://gradschool.princeton.edu/about/history/notable-alumni) |
| 剑桥大学国王学院 | [kings.cam.ac.uk/turing](https://www.kings.cam.ac.uk/about-us/kingss-people/famous-people-alumni/alan-turing) |
| 英国皇家学会（院士记录） | [makingscience.royalsociety.org](https://makingscience.royalsociety.org/people/alan-mathison-turing) |
| 英国政府通信总部 | [gchq.gov.uk](https://www.gchq.gov.uk/history/alan-turing) |
| 英国议会赦免法案 | [bills.parliament.uk](https://bills.parliament.uk/bills/1305) |

### 二、学术论文

- Turing, A.M. (1936). *On Computable Numbers...* Proc. London Math. Soc. [DOI](https://doi.org/10.1112/plms/s2-42.1.230)
- Turing, A.M. (1950). *Computing Machinery and Intelligence*. Mind. [DOI](https://doi.org/10.1093/mind/LIX.236.433)
- Turing, A.M. (1952). *The Chemical Basis of Morphogenesis*. Phil. Trans. R. Soc. B. [DOI](https://doi.org/10.1098/rstb.1952.0012)

### 三、传记

- Copeland, B.J. (2004). *The Essential Turing*. Oxford University Press.
- Hodges, A. (1983). *Alan Turing: The Enigma*. Burnett Books.

### 四、官方纪念

- ACM 图灵奖 [amturing.acm.org](https://amturing.acm.org)
- 英格兰银行 50 英镑纸币 [bankofengland.co.uk/turing](https://www.bankofengland.co.uk/banknotes/alan-turing-50-note)

### 五、学术参考数据库

- MacTutor 数学史档案 [mathshistory.st-andrews.ac.uk](https://mathshistory.st-andrews.ac.uk/Biographies/Turing/)
- 大英百科全书（交叉验证）[britannica.com](https://www.britannica.com/biography/Alan-Turing)
